"""Ventana principal con pestañas."""
from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from .tab_buscador import TabBuscador
from .tab_formulario import TabFormulario
from .tab_pruebas import TabPruebas


class AppPrincipal(tk.Tk):
    """Aplicacion principal."""

    def __init__(self) -> None:
        super().__init__()
        self.title("Validador de Patrones - Teoria de Lenguajes Formales")
        self.geometry("1000x700")
        self.minsize(800, 600)
        self.configurar_estilo()
        self.crear_notebook()

    def configurar_estilo(self) -> None:
        """Configura estilos generales de ttk."""
        style = ttk.Style(self)
        style.theme_use("default")

        fondo = "#1e1e2e"
        acento = "#7c3aed"
        texto = "#e2e8f0"

        self.configure(bg=fondo)

        style.configure("TFrame", background=fondo)
        style.configure("TLabel", background=fondo, foreground=texto)
        style.configure("TLabelframe", background=fondo, foreground=texto)
        style.configure("TLabelframe.Label", background=fondo, foreground=texto)
        style.configure("TButton", background=acento, foreground=texto)
        style.map("TButton", background=[("active", "#6d28d9")])
        style.configure("TCheckbutton", background=fondo, foreground=texto)

        style.configure("Valido.TEntry", fieldbackground="#052e16", foreground=texto)
        style.configure("Invalido.TEntry", fieldbackground="#450a0a", foreground=texto)

        style.configure("TNotebook", background=fondo, borderwidth=0)
        style.configure("TNotebook.Tab", background="#2a2a3c", foreground=texto)
        style.map("TNotebook.Tab", background=[("selected", acento)])

    def crear_notebook(self) -> None:
        """Crea las pestañas de la aplicacion."""
        notebook = ttk.Notebook(self)
        notebook.pack(fill=tk.BOTH, expand=True)

        tab_buscador = TabBuscador(notebook)
        tab_formulario = TabFormulario(notebook)
        tab_pruebas = TabPruebas(notebook)

        notebook.add(tab_buscador, text="Busqueda en texto")
        notebook.add(tab_formulario, text="Formulario interactivo")
        notebook.add(tab_pruebas, text="Casos de prueba")

