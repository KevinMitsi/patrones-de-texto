"""Pestana de casos de prueba automatizados."""
from __future__ import annotations

import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from logica.validador import validar_contrasena
from motor import RegexError, match
from patrones.definiciones import PATRONES


CASOS_PRUEBA = [
    ("correo", "usuario@ejemplo.com", True),
    ("correo", "nombre.apellido+tag@dominio.co", True),
    ("correo", "@sinusuario.com", False),
    ("correo", "sin_arroba.com", False),
    ("correo", "doble@@arroba.com", False),
    ("telefono_co", "3001234567", True),
    ("telefono_co", "+573151234567", True),
    ("telefono_co", "57 300 123 4567", True),
    ("telefono_co", "123456", False),
    ("telefono_co", "+58 3001234567", False),
    ("telefono_fijo", "(1)2345678", True),
    ("telefono_fijo", "1-234567", True),
    ("telefono_fijo", "(12)12345", False),
    ("telefono_fijo", "abc", False),
    ("fecha_iso", "2024-12-31", True),
    ("fecha_iso", "31-12-2024", False),
    ("fecha_slash", "1/2/2024", True),
    ("fecha_slash", "12/31/24", True),
    ("fecha_slash", "2024/12/31", False),
    ("fecha_punto", "31.12.2024", True),
    ("fecha_punto", "31-12-2024", False),
    ("url", "https://www.google.com", True),
    ("url", "http://dominio.com/ruta?x=1", True),
    ("url", "ftp://archivo.txt", False),
    ("cedula_co", "1234567890", True),
    ("cedula_co", "0123456", False),
    ("placa_co", "ABC123", True),
    ("placa_co", "ABC 123", False),
    ("placa_co", "12ABC3", False),
    ("placa_moto", "ABC12D", True),
    ("placa_moto", "ABC123", False),
    ("ip", "192.168.1.1", True),
    ("ip", "192.168.1", False),
    ("tarjeta_credito", "4111 1111 1111 1111", True),
    ("tarjeta_credito", "4111-1111-1111-1111", True),
    ("tarjeta_credito", "411111111111", False),
    ("nombre_usuario", "user_name", True),
    ("nombre_usuario", "1usuario", False),
    ("nombre_usuario", "user.name", False),
    ("codigo_postal_co", "110111", True),
    ("codigo_postal_co", "11011", False),
    ("hora", "23:59", True),
    ("hora", "9:05 pm", True),
    ("hora", "99", False),
    ("hashtag", "#hola_mundo", True),
    ("hashtag", "hola", False),
    ("mencion", "@usuario99", True),
    ("mencion", "@9usuario", False),
    ("contrasena_segura", "MiClave#1", True),
    ("contrasena_segura", "sinsimbolo1A", False),
]


class TabPruebas(ttk.Frame):
    """Pestana con ejecucion de casos de prueba."""

    def __init__(self, master: tk.Misc) -> None:
        super().__init__(master, style="Bg.TFrame")
        self.resultados = []
        self._crear_ui()

    def _crear_ui(self) -> None:
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)

        # -- Header --
        header = ttk.Frame(self, style="Bg.TFrame")
        header.grid(row=0, column=0, sticky="ew", padx=10, pady=(10, 0))
        header.columnconfigure(0, weight=1)

        ttk.Label(header, text="Pruebas de validacion", style="Title.TLabel").grid(
            row=0, column=0, sticky="w"
        )

        barra = ttk.Frame(header, style="Bg.TFrame")
        barra.grid(row=1, column=0, sticky="ew", pady=(4, 0))

        ttk.Button(barra, text="Ejecutar pruebas", command=self._ejecutar, style="TButton").pack(side=tk.LEFT, padx=(0, 8))
        ttk.Button(barra, text="Exportar reporte", command=self._exportar, style="Secondary.TButton").pack(side=tk.LEFT)

        self.filtro = tk.StringVar(value="Todos")
        filtro_cb = ttk.Combobox(
            barra, textvariable=self.filtro,
            values=["Todos", "Paso", "Fallo"],
            width=12, font=("Segoe UI", 10), state="readonly"
        )
        filtro_cb.pack(side=tk.RIGHT)
        self.filtro.trace_add("write", lambda *_: self._render())

        # -- Treeview --
        tree_frame = ttk.Frame(self, style="Bg.TFrame")
        tree_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)
        tree_frame.rowconfigure(0, weight=1)
        tree_frame.columnconfigure(0, weight=1)

        columnas = ("Patron", "Entrada", "Esperado", "Obtenido", "Estado")
        self.tabla = ttk.Treeview(tree_frame, columns=columnas, show="headings", height=20)
        for col in columnas:
            self.tabla.heading(col, text=col)
            self.tabla.column(col, width=150, anchor="w", minwidth=80)
        self.tabla.column("Patron", width=160)
        self.tabla.column("Estado", width=80)

        scroll_y = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tabla.yview)
        scroll_x = ttk.Scrollbar(tree_frame, orient="horizontal", command=self.tabla.xview)
        self.tabla.configure(yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)

        self.tabla.grid(row=0, column=0, sticky="nsew")
        scroll_y.grid(row=0, column=1, sticky="ns")
        scroll_x.grid(row=1, column=0, sticky="ew")

        self.tabla.tag_configure("Paso", background="#052e16", foreground="#22c55e")
        self.tabla.tag_configure("Fallo", background="#450a0a", foreground="#ef4444")

    def _resolver(self, patron: str, entrada: str) -> bool:
        if patron == "contrasena_segura":
            return validar_contrasena(entrada)
        patron_str = PATRONES.get(patron, "")
        if not patron_str:
            return False
        return match(patron_str, entrada)

    def _ejecutar(self) -> None:
        self.resultados.clear()
        for patron, entrada, esperado in CASOS_PRUEBA:
            try:
                obtenido = self._resolver(patron, entrada)
            except RegexError as exc:
                obtenido = False
                messagebox.showerror("Error", f"Regex invalida en {patron}: {exc}")
            estado = "Paso" if obtenido == esperado else "Fallo"
            self.resultados.append((patron, entrada, esperado, obtenido, estado))
        self._render()

    def _render(self) -> None:
        for item in self.tabla.get_children():
            self.tabla.delete(item)
        filtro = self.filtro.get()
        for fila in self.resultados:
            if filtro != "Todos" and fila[4] != filtro:
                continue
            tag = fila[4]
            self.tabla.insert("", tk.END, values=fila, tags=(tag,))

    def _exportar(self) -> None:
        ruta = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Text files", "*.txt")])
        if not ruta:
            return
        try:
            with open(ruta, "w", encoding="utf-8") as f:
                for fila in self.resultados:
                    f.write(" | ".join(str(x) for x in fila) + "\n")
        except Exception as exc:
            messagebox.showerror("Error", f"No se pudo exportar: {exc}")
