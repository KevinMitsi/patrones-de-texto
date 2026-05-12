"""Paquete del motor de expresiones regulares."""

from .regex_engine import RegexError, findall, findall_con_posicion, match, search

__all__ = ["RegexError", "match", "search", "findall", "findall_con_posicion"]

