"""Logica de busqueda de patrones en texto."""
from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Tuple

from logica.validador import validar_contrasena
from motor.regex_engine import findall_con_posicion
from patrones.definiciones import PATRONES


def buscar_en_texto(texto: str, patrones_seleccionados: List[str]) -> Dict[str, List[Tuple[str, int, int]]]:
    """Busca patrones predefinidos en el texto y retorna coincidencias."""
    resultados: Dict[str, List[Tuple[str, int, int]]] = {}
    for nombre in patrones_seleccionados:
        if nombre == "contrasena_segura":
            coincidencias = []
            for i, palabra in enumerate(texto.split()):
                if validar_contrasena(palabra):
                    inicio = texto.find(palabra)
                    fin = inicio + len(palabra)
                    coincidencias.append((palabra, inicio, fin))
            resultados[nombre] = coincidencias
            continue
        patron = PATRONES.get(nombre)
        if patron is None:
            continue
        coincidencias = findall_con_posicion(patron, texto)
        resultados[nombre] = coincidencias
    return resultados


def buscar_patron_personalizado(texto: str, patron_str: str) -> List[Tuple[str, int, int]]:
    """Busca un patron personalizado en el texto."""
    if not patron_str:
        return []
    return findall_con_posicion(patron_str, texto)


def generar_reporte(resultados: Dict[str, List[Tuple[str, int, int]]]) -> str:
    """Convierte los resultados a un reporte en texto plano."""
    lineas = []
    for nombre, coincidencias in resultados.items():
        lineas.append(f"Patron: {nombre} | Coincidencias: {len(coincidencias)}")
        for match, inicio, fin in coincidencias:
            lineas.append(f"  - '{match}' ({inicio}, {fin})")
        lineas.append("")
    return "\n".join(lineas).strip()


def cargar_archivo(ruta: str) -> str:
    """Lee un archivo .txt y retorna su contenido."""
    path = Path(ruta)
    return path.read_text(encoding="utf-8")
