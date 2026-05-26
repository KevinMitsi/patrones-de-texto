"""Pestana de visualizacion de automatas compilados."""
from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from logica.regex_catalogo import RegexDef, listar_regex_utilizados
from motor import RegexError
from motor.regex_engine import compilar
from motor.regex_parser import listar_estados, predicado_boundary


class TabAutomatas(ttk.Frame):
    """Pestana que muestra automatas para todas las regex usadas."""

    def __init__(self, master: tk.Misc) -> None:
        super().__init__(master, style="Bg.TFrame")
        self._regex_defs: list[RegexDef] = listar_regex_utilizados()
        self._regex_por_nombre = {item.nombre: item for item in self._regex_defs}
        self._crear_ui()

    def _crear_ui(self) -> None:
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)

        panel_izq = ttk.Frame(self, style="Bg.TFrame")
        panel_izq.grid(row=0, column=0, sticky="ns", padx=(10, 0), pady=10)

        panel_der = ttk.Frame(self, style="Bg.TFrame")
        panel_der.grid(row=0, column=1, sticky="nsew", padx=(10, 10), pady=10)
        panel_der.columnconfigure(0, weight=1)
        panel_der.rowconfigure(1, weight=1)

        self._crear_lista(panel_izq)
        self._crear_detalle(panel_der)

    def _crear_lista(self, parent: ttk.Frame) -> None:
        frame = ttk.LabelFrame(parent, text="Regex utilizadas", style="Card.TLabelframe")
        frame.pack(fill=tk.BOTH, expand=True)

        columnas = ("Nombre", "Fuente", "Patron")
        self.tree = ttk.Treeview(frame, columns=columnas, show="headings", height=22)
        for col in columnas:
            self.tree.heading(col, text=col)
            ancho = 140 if col != "Patron" else 220
            self.tree.column(col, width=ancho, anchor="w", minwidth=80)

        scroll_y = ttk.Scrollbar(frame, orient="vertical", command=self.tree.yview)
        scroll_x = ttk.Scrollbar(frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        scroll_y.grid(row=0, column=1, sticky="ns")
        scroll_x.grid(row=1, column=0, sticky="ew")
        frame.rowconfigure(0, weight=1)
        frame.columnconfigure(0, weight=1)

        for item in self._regex_defs:
            self.tree.insert("", tk.END, iid=item.nombre, values=(item.nombre, item.fuente, item.patron))

        self.tree.bind("<<TreeviewSelect>>", self._on_select)

    def _crear_detalle(self, parent: ttk.Frame) -> None:
        header = ttk.Frame(parent, style="Bg.TFrame")
        header.grid(row=0, column=0, sticky="ew")
        header.columnconfigure(0, weight=1)

        ttk.Label(header, text="Automata compilado", style="Title.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Label(header, text="Seleccione un patron para ver el detalle", style="Subtitle.TLabel").grid(
            row=1, column=0, sticky="w"
        )

        frame = ttk.LabelFrame(parent, text="Detalle", style="Card.TLabelframe")
        frame.grid(row=1, column=0, sticky="nsew", pady=(8, 0))
        frame.rowconfigure(0, weight=1)
        frame.columnconfigure(0, weight=1)

        self.text_detalle = tk.Text(
            frame,
            wrap="word",
            state="disabled",
            bg="#0b1020",
            fg="#f8fafc",
            font=("Consolas", 10),
            relief="flat",
            borderwidth=8,
        )
        self.text_detalle.grid(row=0, column=0, sticky="nsew", padx=8, pady=8)

    def _on_select(self, _event: tk.Event) -> None:
        seleccion = self.tree.selection()
        if not seleccion:
            self._actualizar_detalle("")
            return
        nombre = seleccion[0]
        item = self._regex_por_nombre.get(nombre)
        if not item:
            self._actualizar_detalle("")
            return
        self._mostrar_automata(item)

    def _mostrar_automata(self, item: RegexDef) -> None:
        try:
            nfa, ancla_inicio, ancla_fin = compilar(item.patron)
        except RegexError as exc:
            self._actualizar_detalle(f"Error al compilar: {exc}")
            return

        estados = listar_estados(nfa.inicio)
        id_por_estado = {estado: idx for idx, estado in enumerate(estados)}

        total_transiciones = 0
        total_epsilon = 0
        for estado in estados:
            for _, destinos in estado.transiciones.items():
                total_transiciones += len(destinos)
            total_epsilon += len(estado.epsilon) + len(estado.epsilon_cond)

        lineas: list[str] = []
        lineas.append(f"Nombre: {item.nombre}")
        lineas.append(f"Fuente: {item.fuente}")
        if item.descripcion:
            lineas.append(f"Descripcion: {item.descripcion}")
        lineas.append(f"Patron: {item.patron}")
        lineas.append(f"Anclas: inicio={ancla_inicio} fin={ancla_fin}")
        lineas.append("")
        lineas.append(
            f"Estados: {len(estados)} | Transiciones: {total_transiciones} | Epsilon: {total_epsilon}"
        )
        lineas.append("")

        for estado in estados:
            est_id = id_por_estado[estado]
            flags = []
            if estado is nfa.inicio:
                flags.append("inicio")
            if estado.es_final:
                flags.append("final")
            sufijo = f" ({', '.join(flags)})" if flags else ""
            lineas.append(f"Estado {est_id}{sufijo}")

            tiene_trans = False
            for simbolo, destinos in estado.transiciones.items():
                for destino in destinos:
                    tiene_trans = True
                    dest_id = id_por_estado[destino]
                    lineas.append(f"  - {self._formatear_simbolo(simbolo)} -> {dest_id}")
            for destino in estado.epsilon:
                tiene_trans = True
                dest_id = id_por_estado[destino]
                lineas.append(f"  - EPS -> {dest_id}")
            for destino, pred in estado.epsilon_cond:
                tiene_trans = True
                dest_id = id_por_estado[destino]
                etiqueta = "boundary" if pred is predicado_boundary else "cond"
                lineas.append(f"  - EPS? {etiqueta} -> {dest_id}")

            if not tiene_trans:
                lineas.append("  - (sin transiciones)")
            lineas.append("")

        self._actualizar_detalle("\n".join(lineas).strip())

    def _formatear_simbolo(self, simbolo: tuple) -> str:
        tipo = simbolo[0]
        if tipo == "LIT":
            return f"LIT '{simbolo[1]}'"
        if tipo == "ANY":
            return "ANY"
        if tipo == "CLASS":
            conjunto, negado = simbolo[1], simbolo[2]
            contenido = self._formatear_conjunto(conjunto)
            prefijo = "^" if negado else ""
            return f"CLASS[{prefijo}{contenido}]"
        return str(simbolo)

    def _formatear_conjunto(self, conjunto: set | frozenset) -> str:
        traducido = [self._escapar_char(ch) for ch in sorted(conjunto)]
        texto = "".join(traducido)
        if len(texto) > 80:
            return f"{texto[:80]}...({len(conjunto)} chars)"
        return texto

    @staticmethod
    def _escapar_char(ch: str) -> str:
        if ch == "\n":
            return "\\n"
        if ch == "\t":
            return "\\t"
        if ch == "\r":
            return "\\r"
        return ch

    def _actualizar_detalle(self, texto: str) -> None:
        self.text_detalle.configure(state="normal")
        self.text_detalle.delete("1.0", tk.END)
        self.text_detalle.insert(tk.END, texto)
        self.text_detalle.configure(state="disabled")
