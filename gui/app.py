"""Ventana principal con pestañas."""
from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from .tab_buscador import TabBuscador
from .tab_formulario import TabFormulario
from .tab_pruebas import TabPruebas
from .tab_automatas import TabAutomatas
from .theme import ACCENT, ACCENT_HOVER, BG_INPUT, BG_PRIMARY, BG_SURFACE, BORDER, ERROR, FUENTE, SUCCESS, TEXT_MUTED, TEXT_PRIMARY


class AppPrincipal(tk.Tk):
    """Aplicacion principal."""

    def __init__(self) -> None:
        super().__init__()
        self.title("Validador de Patrones - Teoria de Lenguajes Formales")
        self.geometry("1100x750")
        self.minsize(900, 650)
        self.configurar_estilo()
        self.crear_notebook()

    def configurar_estilo(self) -> None:
        style = ttk.Style(self)
        style.theme_use("default")

        self.configure(bg=BG_PRIMARY)

        style.configure(".", font=(FUENTE, 10))
        style.configure("TFrame", background=BG_SURFACE)
        style.configure("Bg.TFrame", background=BG_PRIMARY)
        style.configure("Card.TFrame", background=BG_SURFACE, relief="flat")

        style.configure("TLabel", background=BG_SURFACE, foreground=TEXT_PRIMARY, font=(FUENTE, 10))
        style.configure("Title.TLabel", font=(FUENTE, 14, "bold"), foreground=TEXT_PRIMARY)
        style.configure("Subtitle.TLabel", font=(FUENTE, 11), foreground=TEXT_MUTED)
        style.configure("Success.TLabel", foreground=SUCCESS, font=(FUENTE, 10, "bold"))
        style.configure("Error.TLabel", foreground=ERROR, font=(FUENTE, 10, "bold"))
        style.configure("Muted.TLabel", foreground=TEXT_MUTED, font=(FUENTE, 9))

        style.configure("Card.TLabelframe", background=BG_SURFACE, foreground=TEXT_PRIMARY, relief="groove", bordercolor=BORDER)
        style.configure("Card.TLabelframe.Label", background=BG_SURFACE, foreground=TEXT_PRIMARY, font=(FUENTE, 10, "bold"))

        style.configure("TButton", background=ACCENT, foreground=TEXT_PRIMARY, font=(FUENTE, 10, "bold"), borderwidth=1, focusthickness=3, padding=(16, 8))
        style.map("TButton", background=[("active", ACCENT_HOVER), ("pressed", "#4338ca")])

        style.configure("Secondary.TButton", background=BG_SURFACE, foreground=TEXT_PRIMARY, font=(FUENTE, 10), borderwidth=1, padding=(14, 6))
        style.map("Secondary.TButton", background=[("active", BORDER), ("pressed", "#1e293b")])

        style.configure("Small.TButton", font=(FUENTE, 9), padding=(10, 4))

        style.configure("TEntry", fieldbackground=BG_INPUT, foreground=TEXT_PRIMARY, bordercolor=BORDER, borderwidth=1, padding=(8, 6))
        style.map("TEntry", fieldbackground=[("focus", "#1e293b")])

        style.configure("Valido.TEntry", fieldbackground="#064e3b", foreground=TEXT_PRIMARY)
        style.configure("Invalido.TEntry", fieldbackground="#7f1d1d", foreground=TEXT_PRIMARY)

        style.configure("TCheckbutton", background=BG_SURFACE, foreground=TEXT_PRIMARY, font=(FUENTE, 9))
        style.map("TCheckbutton", background=[("active", "#334155")])

        style.configure("TNotebook", background=BG_PRIMARY, borderwidth=0)
        style.configure("TNotebook.Tab", background=BG_SURFACE, foreground=TEXT_MUTED, font=(FUENTE, 10, "bold"), padding=(16, 8))
        style.map("TNotebook.Tab", background=[("selected", ACCENT)], foreground=[("selected", TEXT_PRIMARY)])

        style.configure("TProgressbar", background=ACCENT, troughcolor=BG_INPUT, borderwidth=0, thickness=10)

        style.configure("Treeview", background=BG_SURFACE, foreground=TEXT_PRIMARY, fieldbackground=BG_SURFACE, bordercolor=BORDER)
        style.configure("Treeview.Heading", background=BG_PRIMARY, foreground=TEXT_PRIMARY, font=(FUENTE, 10, "bold"))
        style.map("Treeview", background=[("selected", ACCENT)])
        style.map("Treeview.Heading", background=[("active", BORDER)])

        style.configure("TSeparator", background=BORDER)

        style.configure("TCombobox", fieldbackground=BG_INPUT, foreground=TEXT_PRIMARY, background=BG_SURFACE)
        style.map("TCombobox", fieldbackground=[("focus", "#1e293b")])

    def crear_notebook(self) -> None:
        notebook = ttk.Notebook(self)
        notebook.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)

        tab_buscador = TabBuscador(notebook)
        tab_formulario = TabFormulario(notebook)
        tab_pruebas = TabPruebas(notebook)
        tab_automatas = TabAutomatas(notebook)

        notebook.add(tab_buscador, text="Busqueda en texto")
        notebook.add(tab_formulario, text="Formulario interactivo")
        notebook.add(tab_pruebas, text="Casos de prueba")
        notebook.add(tab_automatas, text="Automatas")

