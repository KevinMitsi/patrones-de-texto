"""Logica de validacion de campos del formulario."""
from __future__ import annotations

from typing import Tuple

from motor import search
from motor import match
from patrones.definiciones import PATRONES


VALIDACIONES_FORMULARIO = {
    "nombre_completo": {
        "patron": r"[A-ZÁÉÍÓÚÑa-záéíóúñ]{2,}( [A-ZÁÉÍÓÚÑa-záéíóúñ]{2,})+",
        "mensaje_error": "Ingrese nombre y apellido completos",
        "mensaje_ok": "Nombre valido",
    },
    "correo": {
        "patron": PATRONES["correo"],
        "mensaje_error": "Correo invalido",
        "mensaje_ok": "Correo valido",
    },
    "contrasena": {
        "patron": PATRONES["contrasena_segura"],
        "mensaje_error": "Contrasena no cumple requisitos",
        "mensaje_ok": "Contrasena segura",
    },
    "telefono": {
        "patron": PATRONES["telefono_co"],
        "mensaje_error": "Telefono invalido",
        "mensaje_ok": "Telefono valido",
    },
    "fecha_nacimiento": {
        "patron": "fecha",
        "mensaje_error": "Fecha invalida",
        "mensaje_ok": "Fecha valida",
    },
    "cedula": {
        "patron": PATRONES["cedula_co"],
        "mensaje_error": "Cedula invalida",
        "mensaje_ok": "Cedula valida",
    },
    "nombre_usuario": {
        "patron": PATRONES["nombre_usuario"],
        "mensaje_error": "Nombre de usuario invalido",
        "mensaje_ok": "Nombre de usuario valido",
    },
    "url_sitio": {
        "patron": PATRONES["url"],
        "mensaje_error": "URL invalida",
        "mensaje_ok": "URL valida",
    },
    "codigo_postal": {
        "patron": PATRONES["codigo_postal_co"],
        "mensaje_error": "Codigo postal invalido",
        "mensaje_ok": "Codigo postal valido",
    },
}


def validar_contrasena(pwd: str) -> bool:
    """Valida contrasena sin lookahead usando multiples search()."""
    if len(pwd) < 8:
        return False
    tiene_mayuscula = search(r"[A-Z]", pwd) is not None
    tiene_minuscula = search(r"[a-z]", pwd) is not None
    tiene_digito = search(r"[0-9]", pwd) is not None
    tiene_simbolo = search(r"[!@#$%^&*]", pwd) is not None
    return all([tiene_mayuscula, tiene_minuscula, tiene_digito, tiene_simbolo])


def validar_campo(valor: str, tipo_patron: str) -> Tuple[bool, str]:
    """Retorna (es_valido, mensaje)."""
    definicion = VALIDACIONES_FORMULARIO.get(tipo_patron)
    if not definicion:
        return False, "Tipo de validacion no soportado"

    if tipo_patron == "contrasena":
        es_valido = validar_contrasena(valor)
        mensaje = definicion["mensaje_ok"] if es_valido else definicion["mensaje_error"]
        return es_valido, mensaje

    if tipo_patron == "fecha_nacimiento":
        es_valido = match(PATRONES["fecha_slash"], valor) or match(PATRONES["fecha_iso"], valor)
        mensaje = definicion["mensaje_ok"] if es_valido else definicion["mensaje_error"]
        return es_valido, mensaje

    if tipo_patron == "url_sitio" and valor.strip() == "":
        return True, "URL opcional"

    patron = definicion["patron"]
    es_valido = match(patron, valor)
    mensaje = definicion["mensaje_ok"] if es_valido else definicion["mensaje_error"]
    return es_valido, mensaje

