"""Parser de expresiones regulares a NFA con Thompson.

No usa re/regex. Soporta literales, clases, cuantificadores y alternancia.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Sequence, Tuple

from .automata import Estado, NFA


class RegexError(ValueError):
    """Error de parsing o construccion del regex."""


TOKEN_LIT = "LIT"
TOKEN_ANY = "ANY"
TOKEN_CLASS = "CLASS"
TOKEN_LPAREN = "LPAREN"
TOKEN_RPAREN = "RPAREN"
TOKEN_ALT = "ALT"
TOKEN_CONCAT = "CONCAT"
TOKEN_STAR = "STAR"
TOKEN_PLUS = "PLUS"
TOKEN_QUESTION = "QUESTION"
TOKEN_QUANT = "QUANT"
TOKEN_BOUNDARY = "BOUNDARY"


DIGITOS = set("0123456789")
LETRAS = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ")
PALABRA = LETRAS | DIGITOS | set("_")
ESPACIOS = set(" \t\r\n")


@dataclass(frozen=True)
class Token:
    tipo: str
    valor: object | None = None


def extraer_anclas(patron: str) -> Tuple[str, bool, bool]:
    """Extrae anclas ^ y $ solo si estan al inicio o fin fuera de clases."""
    ancla_inicio = False
    ancla_fin = False
    if patron.startswith("^"):
        ancla_inicio = True
        patron = patron[1:]
    if patron:
        in_class = False
        escape = False
        for i, ch in enumerate(patron):
            if escape:
                escape = False
                continue
            if ch == "\\":
                escape = True
                continue
            if ch == "[":
                in_class = True
            elif ch == "]":
                in_class = False
        if patron.endswith("$") and not in_class:
            # verifica escape simple al final
            if len(patron) == 1 or patron[-2] != "\\":
                ancla_fin = True
                patron = patron[:-1]
    return patron, ancla_inicio, ancla_fin


def tokenizar(patron: str) -> List[Token]:
    """Convierte un patron en lista de tokens."""
    tokens: List[Token] = []
    i = 0
    while i < len(patron):
        ch = patron[i]
        if ch == "\\":
            if i + 1 >= len(patron):
                raise RegexError("Escape incompleto al final")
            esc = patron[i + 1]
            if esc == "d":
                tokens.append(Token(TOKEN_CLASS, (set(DIGITOS), False)))
            elif esc == "w":
                tokens.append(Token(TOKEN_CLASS, (set(PALABRA), False)))
            elif esc == "s":
                tokens.append(Token(TOKEN_CLASS, (set(ESPACIOS), False)))
            elif esc == "b":
                tokens.append(Token(TOKEN_BOUNDARY))
            elif esc == "n":
                tokens.append(Token(TOKEN_LIT, "\n"))
            elif esc == "t":
                tokens.append(Token(TOKEN_LIT, "\t"))
            elif esc == "r":
                tokens.append(Token(TOKEN_LIT, "\r"))
            else:
                tokens.append(Token(TOKEN_LIT, esc))
            i += 2
            continue
        if ch == ".":
            tokens.append(Token(TOKEN_ANY))
        elif ch == "(":
            tokens.append(Token(TOKEN_LPAREN))
        elif ch == ")":
            tokens.append(Token(TOKEN_RPAREN))
        elif ch == "|":
            tokens.append(Token(TOKEN_ALT))
        elif ch == "*":
            tokens.append(Token(TOKEN_STAR))
        elif ch == "+":
            tokens.append(Token(TOKEN_PLUS))
        elif ch == "?":
            tokens.append(Token(TOKEN_QUESTION))
        elif ch == "[":
            token, i = leer_clase(patron, i)
            tokens.append(token)
            continue
        elif ch == "{":
            token, i = leer_cuantificador(patron, i)
            tokens.append(token)
            continue
        else:
            tokens.append(Token(TOKEN_LIT, ch))
        i += 1
    return tokens


def leer_cuantificador(patron: str, i: int) -> Tuple[Token, int]:
    """Lee un cuantificador {n} o {n,m}."""
    j = i + 1
    numero = ""
    while j < len(patron) and patron[j].isdigit():
        numero += patron[j]
        j += 1
    if not numero:
        raise RegexError("Cuantificador sin numero")
    n = int(numero)
    m = None
    if j < len(patron) and patron[j] == ",":
        j += 1
        numero_m = ""
        while j < len(patron) and patron[j].isdigit():
            numero_m += patron[j]
            j += 1
        if numero_m:
            m = int(numero_m)
    if j >= len(patron) or patron[j] != "}":
        raise RegexError("Cuantificador sin cierre }")
    return Token(TOKEN_QUANT, (n, m)), j + 1


def leer_clase(patron: str, i: int) -> Tuple[Token, int]:
    """Lee una clase de caracteres [..]."""
    j = i + 1
    negado = False
    if j < len(patron) and patron[j] == "^":
        negado = True
        j += 1
    conjunto: set[str] = set()
    prev: str | None = None
    while j < len(patron):
        ch = patron[j]
        if ch == "]":
            if prev is None and not conjunto:
                conjunto.add("]")
                prev = "]"
                j += 1
                continue
            return Token(TOKEN_CLASS, (conjunto, negado)), j + 1
        if ch == "\\":
            if j + 1 >= len(patron):
                raise RegexError("Escape incompleto en clase")
            esc = patron[j + 1]
            if esc == "d":
                conjunto.update(DIGITOS)
                prev = None
            elif esc == "w":
                conjunto.update(PALABRA)
                prev = None
            elif esc == "s":
                conjunto.update(ESPACIOS)
                prev = None
            else:
                conjunto.add(esc)
                prev = esc
            j += 2
            continue
        if ch == "-" and prev is not None and j + 1 < len(patron) and patron[j + 1] != "]":
            siguiente = patron[j + 1]
            if siguiente == "\\":
                if j + 2 >= len(patron):
                    raise RegexError("Escape incompleto en rango")
                siguiente = patron[j + 2]
                j += 1
            for code in range(ord(prev), ord(siguiente) + 1):
                conjunto.add(chr(code))
            prev = None
            j += 2
            continue
        conjunto.add(ch)
        prev = ch
        j += 1
    raise RegexError("Clase sin cierre ]")


def insertar_concatenacion(tokens: Sequence[Token]) -> List[Token]:
    """Inserta operadores de concatenacion explicitos."""
    resultado: List[Token] = []

    def puede_terminar(tok: Token) -> bool:
        return tok.tipo in {
            TOKEN_LIT,
            TOKEN_ANY,
            TOKEN_CLASS,
            TOKEN_RPAREN,
            TOKEN_STAR,
            TOKEN_PLUS,
            TOKEN_QUESTION,
            TOKEN_QUANT,
            TOKEN_BOUNDARY,
        }

    def puede_empezar(tok: Token) -> bool:
        return tok.tipo in {
            TOKEN_LIT,
            TOKEN_ANY,
            TOKEN_CLASS,
            TOKEN_LPAREN,
            TOKEN_BOUNDARY,
        }

    for i, tok in enumerate(tokens):
        if resultado:
            prev = resultado[-1]
            if puede_terminar(prev) and puede_empezar(tok):
                resultado.append(Token(TOKEN_CONCAT))
        resultado.append(tok)
    return resultado


def a_postfijo(tokens: Sequence[Token]) -> List[Token]:
    """Convierte tokens a notacion postfija con shunting-yard."""
    salida: List[Token] = []
    pila: List[Token] = []
    precedencia = {TOKEN_ALT: 1, TOKEN_CONCAT: 2}

    for tok in tokens:
        if tok.tipo in {TOKEN_LIT, TOKEN_ANY, TOKEN_CLASS, TOKEN_BOUNDARY}:
            salida.append(tok)
        elif tok.tipo in {TOKEN_STAR, TOKEN_PLUS, TOKEN_QUESTION, TOKEN_QUANT}:
            salida.append(tok)
        elif tok.tipo == TOKEN_LPAREN:
            pila.append(tok)
        elif tok.tipo == TOKEN_RPAREN:
            while pila and pila[-1].tipo != TOKEN_LPAREN:
                salida.append(pila.pop())
            if not pila:
                raise RegexError("Parentesis desbalanceados")
            pila.pop()
        elif tok.tipo in {TOKEN_ALT, TOKEN_CONCAT}:
            while pila and pila[-1].tipo in precedencia and precedencia[pila[-1].tipo] >= precedencia[tok.tipo]:
                salida.append(pila.pop())
            pila.append(tok)
        else:
            raise RegexError(f"Token no soportado: {tok.tipo}")

    while pila:
        if pila[-1].tipo in {TOKEN_LPAREN, TOKEN_RPAREN}:
            raise RegexError("Parentesis desbalanceados")
        salida.append(pila.pop())
    return salida


def construir_nfa_desde_postfijo(tokens: Sequence[Token]) -> NFA:
    """Construye un NFA desde tokens en postfijo."""
    pila: List[NFA] = []
    for tok in tokens:
        if tok.tipo in {TOKEN_LIT, TOKEN_ANY, TOKEN_CLASS, TOKEN_BOUNDARY}:
            pila.append(nfa_desde_token(tok))
        elif tok.tipo == TOKEN_CONCAT:
            if len(pila) < 2:
                raise RegexError("Concat sin operandos")
            b = pila.pop()
            a = pila.pop()
            pila.append(concatenar(a, b))
        elif tok.tipo == TOKEN_ALT:
            if len(pila) < 2:
                raise RegexError("Alternancia sin operandos")
            b = pila.pop()
            a = pila.pop()
            pila.append(alternar(a, b))
        elif tok.tipo == TOKEN_STAR:
            if not pila:
                raise RegexError("* sin operando")
            pila.append(cerrar_kleene(pila.pop()))
        elif tok.tipo == TOKEN_PLUS:
            if not pila:
                raise RegexError("+ sin operando")
            pila.append(uno_o_mas(pila.pop()))
        elif tok.tipo == TOKEN_QUESTION:
            if not pila:
                raise RegexError("? sin operando")
            pila.append(cero_o_uno(pila.pop()))
        elif tok.tipo == TOKEN_QUANT:
            if not pila:
                raise RegexError("Cuantificador sin operando")
            n, m = tok.valor
            pila.append(cuantificar(pila.pop(), int(n), m))
        else:
            raise RegexError(f"Token no soportado: {tok.tipo}")

    if len(pila) != 1:
        raise RegexError("Expresion mal formada")
    return pila[0]


def nfa_desde_token(tok: Token) -> NFA:
    """Construye NFA para un token base."""
    inicio = Estado()
    fin = Estado(es_final=True)
    if tok.tipo == TOKEN_LIT:
        inicio.agregar_transicion(("LIT", tok.valor), fin)
    elif tok.tipo == TOKEN_ANY:
        inicio.agregar_transicion(("ANY", None), fin)
    elif tok.tipo == TOKEN_CLASS:
        conjunto, negado = tok.valor
        inicio.agregar_transicion(("CLASS", frozenset(conjunto), negado), fin)
    elif tok.tipo == TOKEN_BOUNDARY:
        inicio.agregar_epsilon_cond(fin, predicado_boundary)
    else:
        raise RegexError(f"Token base no soportado: {tok.tipo}")
    return NFA(inicio, fin)


def concatenar(a: NFA, b: NFA) -> NFA:
    """Concatena dos NFAs."""
    a.fin.es_final = False
    a.fin.agregar_epsilon(b.inicio)
    return NFA(a.inicio, b.fin)


def alternar(a: NFA, b: NFA) -> NFA:
    """Alternancia a|b."""
    inicio = Estado()
    fin = Estado(es_final=True)
    inicio.agregar_epsilon(a.inicio)
    inicio.agregar_epsilon(b.inicio)
    a.fin.es_final = False
    b.fin.es_final = False
    a.fin.agregar_epsilon(fin)
    b.fin.agregar_epsilon(fin)
    return NFA(inicio, fin)


def cerrar_kleene(a: NFA) -> NFA:
    """Cierre de Kleene a*."""
    inicio = Estado()
    fin = Estado(es_final=True)
    inicio.agregar_epsilon(fin)
    inicio.agregar_epsilon(a.inicio)
    a.fin.es_final = False
    a.fin.agregar_epsilon(a.inicio)
    a.fin.agregar_epsilon(fin)
    return NFA(inicio, fin)


def uno_o_mas(a: NFA) -> NFA:
    """Cierre positivo a+."""
    inicio = Estado()
    fin = Estado(es_final=True)
    inicio.agregar_epsilon(a.inicio)
    a.fin.es_final = False
    a.fin.agregar_epsilon(a.inicio)
    a.fin.agregar_epsilon(fin)
    return NFA(inicio, fin)


def cero_o_uno(a: NFA) -> NFA:
    """Operador opcional a?."""
    inicio = Estado()
    fin = Estado(es_final=True)
    inicio.agregar_epsilon(a.inicio)
    inicio.agregar_epsilon(fin)
    a.fin.es_final = False
    a.fin.agregar_epsilon(fin)
    return NFA(inicio, fin)


def cuantificar(a: NFA, n: int, m: int | None) -> NFA:
    """Expande cuantificadores {n} o {n,m}."""
    if n < 0:
        raise RegexError("Cuantificador negativo")
    if m is not None and m < n:
        raise RegexError("Cuantificador con m < n")
    if n == 0:
        base = nfa_vacio()
    else:
        base = clonar_nfa(a)
        for _ in range(n - 1):
            base = concatenar(base, clonar_nfa(a))
    if m is None:
        return concatenar(base, cerrar_kleene(clonar_nfa(a)))
    if m == n:
        return base
    opciones = [base]
    for k in range(n + 1, m + 1):
        actual = clonar_nfa(a)
        for _ in range(k - 1):
            actual = concatenar(actual, clonar_nfa(a))
        opciones.append(actual)
    resultado = opciones[0]
    for opt in opciones[1:]:
        resultado = alternar(resultado, opt)
    return resultado


def nfa_vacio() -> NFA:
    """NFA que acepta la cadena vacia."""
    inicio = Estado()
    fin = Estado(es_final=True)
    inicio.agregar_epsilon(fin)
    return NFA(inicio, fin)


def clonar_nfa(nfa: NFA) -> NFA:
    """Clona un NFA completo."""
    estados = listar_estados(nfa.inicio)
    mapa: Dict[Estado, Estado] = {estado: Estado(es_final=estado.es_final) for estado in estados}
    for estado in estados:
        nuevo = mapa[estado]
        for simbolo, destinos in estado.transiciones.items():
            for destino in destinos:
                nuevo.agregar_transicion(simbolo, mapa[destino])
        for destino in estado.epsilon:
            nuevo.agregar_epsilon(mapa[destino])
        for destino, pred in estado.epsilon_cond:
            nuevo.agregar_epsilon_cond(mapa[destino], pred)
    return NFA(mapa[nfa.inicio], mapa[nfa.fin])


def listar_estados(inicio: Estado) -> List[Estado]:
    """Lista todos los estados alcanzables."""
    visitados = set()
    pila = [inicio]
    while pila:
        estado = pila.pop()
        if estado in visitados:
            continue
        visitados.add(estado)
        for destinos in estado.transiciones.values():
            pila.extend(destinos)
        pila.extend(estado.epsilon)
        for destino, _ in estado.epsilon_cond:
            pila.append(destino)
    return list(visitados)


def predicado_boundary(cadena: str, indice: int) -> bool:
    """Evalua limite de palabra tipo \\b en el indice dado."""
    prev = cadena[indice - 1] if indice - 1 >= 0 else ""
    nxt = cadena[indice] if indice < len(cadena) else ""
    prev_is = prev in PALABRA
    next_is = nxt in PALABRA
    return prev_is != next_is


def compilar_regex(patron: str) -> Tuple[NFA, bool, bool]:
    """Compila un patron regex a NFA y retorna (nfa, ancla_inicio, ancla_fin)."""
    if "(?=" in patron or "(?<" in patron:
        raise RegexError("Lookahead/lookbehind no soportado")
    patron, ancla_inicio, ancla_fin = extraer_anclas(patron)
    tokens = tokenizar(patron)
    tokens = insertar_concatenacion(tokens)
    postfijo = a_postfijo(tokens)
    nfa = construir_nfa_desde_postfijo(postfijo)
    return nfa, ancla_inicio, ancla_fin

