"""Automata NFA base y simulacion.

Implementa estados con transiciones, cierres epsilon y ejecucion de NFA.
"""
from __future__ import annotations

from typing import Callable, Dict, Iterable, List, Set, Tuple

Simbolo = Tuple[str, object]
PredicadoEpsilon = Callable[[str, int], bool]


class Estado:
    """Estado de NFA con transiciones y epsilons."""

    def __init__(self, es_final: bool = False) -> None:
        self.es_final = es_final
        self.transiciones: Dict[Simbolo, List[Estado]] = {}
        self.epsilon: List[Estado] = []
        self.epsilon_cond: List[Tuple[Estado, PredicadoEpsilon]] = []

    def agregar_transicion(self, simbolo: Simbolo, estado: Estado) -> None:
        """Agrega una transicion etiquetada."""
        self.transiciones.setdefault(simbolo, []).append(estado)

    def agregar_epsilon(self, estado: Estado) -> None:
        """Agrega una transicion epsilon sin condicion."""
        self.epsilon.append(estado)

    def agregar_epsilon_cond(self, estado: Estado, predicado: PredicadoEpsilon) -> None:
        """Agrega una transicion epsilon condicionada."""
        self.epsilon_cond.append((estado, predicado))


class NFA:
    """Automata finito no determinista con inicio y fin unicos."""

    def __init__(self, inicio: Estado, fin: Estado) -> None:
        self.inicio = inicio
        self.fin = fin


class DFA:
    """Placeholder para conversion NFA -> DFA (opcional)."""

    pass


def coincide_simbolo(simbolo: Simbolo, ch: str) -> bool:
    """Determina si un simbolo de transicion acepta el caracter."""
    tipo = simbolo[0]
    if tipo == "LIT":
        return simbolo[1] == ch
    if tipo == "ANY":
        return True
    if tipo == "CLASS":
        conjunto, negado = simbolo[1], simbolo[2]
        en = ch in conjunto
        return (not en) if negado else en
    return False


def epsilon_closure(estados: Iterable[Estado], cadena: str, indice: int) -> Set[Estado]:
    """Cierre epsilon considerando transiciones condicionales en indice."""
    cierre: Set[Estado] = set(estados)
    pila = list(estados)
    while pila:
        estado = pila.pop()
        for siguiente in estado.epsilon:
            if siguiente not in cierre:
                cierre.add(siguiente)
                pila.append(siguiente)
        for siguiente, predicado in estado.epsilon_cond:
            if predicado(cadena, indice) and siguiente not in cierre:
                cierre.add(siguiente)
                pila.append(siguiente)
    return cierre


def mover(estados: Iterable[Estado], ch: str) -> Set[Estado]:
    """Mueve desde un conjunto de estados consumiendo un caracter."""
    resultado: Set[Estado] = set()
    for estado in estados:
        for simbolo, destinos in estado.transiciones.items():
            if coincide_simbolo(simbolo, ch):
                resultado.update(destinos)
    return resultado


def ejecutar_nfa(nfa: NFA, cadena: str) -> bool:
    """Ejecuta el NFA y retorna True si consume toda la cadena."""
    estados = epsilon_closure([nfa.inicio], cadena, 0)
    for i, ch in enumerate(cadena):
        estados = mover(estados, ch)
        if not estados:
            return False
        estados = epsilon_closure(estados, cadena, i + 1)
    return any(estado.es_final for estado in estados)


def encontrar_coincidencia(nfa: NFA, cadena: str, inicio: int) -> Tuple[int, int] | None:
    """Encuentra la coincidencia mas larga desde un indice dado (greedy)."""
    estados = epsilon_closure([nfa.inicio], cadena, inicio)
    ultimo_final = inicio if any(estado.es_final for estado in estados) else None
    for i in range(inicio, len(cadena)):
        estados = mover(estados, cadena[i])
        if not estados:
            break
        estados = epsilon_closure(estados, cadena, i + 1)
        if any(estado.es_final for estado in estados):
            ultimo_final = i + 1
    if ultimo_final is not None:
        return (inicio, ultimo_final)
    return None

