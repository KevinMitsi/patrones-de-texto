"""Motor de regex basado en NFA.

API publica: match, search, findall, findall_con_posicion.
"""
from __future__ import annotations

from typing import List, Tuple

from .automata import ejecutar_nfa, encontrar_coincidencia
from .regex_parser import RegexError, compilar_regex


def compilar(patron: str):
    """Compila un patron a NFA y retorna (nfa, ancla_inicio, ancla_fin)."""
    return compilar_regex(patron)


def match(patron: str, cadena: str) -> bool:
    """Verifica si la cadena completa coincide con el patron."""
    nfa, _, _ = compilar(patron)
    return ejecutar_nfa(nfa, cadena)


def search(patron: str, cadena: str) -> str | None:
    """Encuentra la primera coincidencia en cualquier posicion."""
    nfa, ancla_inicio, ancla_fin = compilar(patron)
    inicios = [0] if ancla_inicio else list(range(0, len(cadena) + 1))
    if ancla_fin:
        for inicio in inicios:
            if ejecutar_nfa(nfa, cadena[inicio:]):
                return cadena[inicio:]
        return None
    for inicio in inicios:
        resultado = encontrar_coincidencia(nfa, cadena, inicio)
        if resultado:
            ini, fin = resultado
            return cadena[ini:fin]
    return None


def findall(patron: str, cadena: str) -> List[str]:
    """Retorna todas las coincidencias no solapadas."""
    return [m for m, _, _ in findall_con_posicion(patron, cadena)]


def findall_con_posicion(patron: str, cadena: str) -> List[Tuple[str, int, int]]:
    """Retorna lista de (match, inicio, fin) para reporte."""
    nfa, ancla_inicio, ancla_fin = compilar(patron)
    resultados: List[Tuple[str, int, int]] = []

    if ancla_fin:
        inicios = [0] if ancla_inicio else list(range(0, len(cadena) + 1))
        for inicio in inicios:
            if ejecutar_nfa(nfa, cadena[inicio:]):
                resultados.append((cadena[inicio:], inicio, len(cadena)))
                return resultados
        return resultados

    indice = 0 if ancla_inicio else 0
    while indice <= len(cadena):
        resultado = encontrar_coincidencia(nfa, cadena, indice)
        if not resultado:
            if ancla_inicio:
                break
            indice += 1
            continue
        ini, fin = resultado
        resultados.append((cadena[ini:fin], ini, fin))
        if fin <= ini:
            indice = ini + 1
        else:
            indice = fin
        if ancla_inicio:
            break
    return resultados


__all__ = ["RegexError", "match", "search", "findall", "findall_con_posicion"]

