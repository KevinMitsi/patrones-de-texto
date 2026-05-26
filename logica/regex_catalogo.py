"""Catalogo unificado de regex usadas en la aplicacion."""
from __future__ import annotations

from dataclasses import dataclass

from patrones.definiciones import DESCRIPCION_PATRONES, PATRONES
from .validador import VALIDACIONES_FORMULARIO


@dataclass(frozen=True)
class RegexDef:
    nombre: str
    patron: str
    fuente: str
    descripcion: str | None = None


def listar_regex_utilizados() -> list[RegexDef]:
    """Lista todas las regex usadas por la app, sin duplicados."""
    catalogo: list[RegexDef] = []
    vistos: set[str] = set()

    for nombre, patron in PATRONES.items():
        desc = DESCRIPCION_PATRONES.get(nombre)
        catalogo.append(RegexDef(nombre=nombre, patron=patron, fuente="patrones", descripcion=desc))
        vistos.add(patron)

    for campo, definicion in VALIDACIONES_FORMULARIO.items():
        patron = definicion.get("patron")
        if not patron:
            continue
        if patron == "fecha":
            continue
        if patron in vistos:
            continue
        catalogo.append(RegexDef(nombre=f"formulario:{campo}", patron=patron, fuente="formulario"))
        vistos.add(patron)

    return catalogo
