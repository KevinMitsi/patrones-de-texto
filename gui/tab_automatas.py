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
        panel_der.rowconfigure(2, weight=0)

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

        frame = ttk.LabelFrame(parent, text="Diagrama", style="Card.TLabelframe")
        frame.grid(row=1, column=0, sticky="nsew", pady=(8, 0))
        frame.rowconfigure(0, weight=1)
        frame.columnconfigure(0, weight=1)

        self.canvas = tk.Canvas(
            frame,
            bg="#0b1020",
            highlightthickness=0,
            width=900,
            height=600,
        )
        scroll_y = ttk.Scrollbar(frame, orient="vertical", command=self.canvas.yview)
        scroll_x = ttk.Scrollbar(frame, orient="horizontal", command=self.canvas.xview)
        self.canvas.configure(yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)

        self.canvas.grid(row=0, column=0, sticky="nsew", padx=8, pady=8)
        scroll_y.grid(row=0, column=1, sticky="ns")
        scroll_x.grid(row=1, column=0, sticky="ew")

        resumen = ttk.LabelFrame(parent, text="Resumen", style="Card.TLabelframe")
        resumen.grid(row=2, column=0, sticky="ew", pady=(8, 0))
        resumen.columnconfigure(0, weight=1)

        self.lbl_resumen = ttk.Label(resumen, text="", style="Subtitle.TLabel", anchor="w")
        self.lbl_resumen.grid(row=0, column=0, sticky="ew", padx=10, pady=8)

    def _on_select(self, _event: tk.Event) -> None:
        seleccion = self.tree.selection()
        if not seleccion:
            self._limpiar_diagrama()
            return
        nombre = seleccion[0]
        item = self._regex_por_nombre.get(nombre)
        if not item:
            self._limpiar_diagrama()
            return
        self._mostrar_automata(item)

    def _mostrar_automata(self, item: RegexDef) -> None:
        try:
            nfa, ancla_inicio, ancla_fin = compilar(item.patron)
        except RegexError as exc:
            self._limpiar_diagrama(f"Error al compilar: {exc}")
            return

        estados = listar_estados(nfa.inicio)
        id_por_estado = {estado: idx for idx, estado in enumerate(estados)}

        total_transiciones = 0
        total_epsilon = 0
        for estado in estados:
            for _, destinos in estado.transiciones.items():
                total_transiciones += len(destinos)
            total_epsilon += len(estado.epsilon) + len(estado.epsilon_cond)

        resumen = [
            f"{item.nombre} | {item.fuente}",
            f"Patron: {item.patron}",
            f"Anclas: inicio={ancla_inicio} fin={ancla_fin}",
            f"Estados: {len(estados)} | Transiciones: {total_transiciones} | Epsilon: {total_epsilon}",
        ]
        if item.descripcion:
            resumen.insert(2, f"Descripcion: {item.descripcion}")
        self.lbl_resumen.config(text=" | ".join(resumen))

        self._dibujar_automata(nfa, estados, id_por_estado)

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

    def _limpiar_diagrama(self, mensaje: str | None = None) -> None:
        self.canvas.delete("all")
        self.canvas.configure(scrollregion=(0, 0, 0, 0))
        self.lbl_resumen.config(text=mensaje or "")

    def _dibujar_automata(self, nfa, estados, id_por_estado) -> None:
        self.canvas.delete("all")
        posiciones, ancho, alto = self._layout_layered(nfa, estados)
        self.canvas.configure(scrollregion=(0, 0, ancho, alto))

        for estado in estados:
            origen = posiciones[estado]
            for simbolo, destinos in estado.transiciones.items():
                for idx, destino in enumerate(destinos):
                    self._dibujar_arista(origen, posiciones[destino], self._formatear_simbolo(simbolo), idx)
            for destino in estado.epsilon:
                self._dibujar_arista(origen, posiciones[destino], "EPS", 0, dashed=True)
            for destino, pred in estado.epsilon_cond:
                etiqueta = "EPS? boundary" if pred is predicado_boundary else "EPS? cond"
                self._dibujar_arista(origen, posiciones[destino], etiqueta, 0, dashed=True)

        for estado in estados:
            x, y = posiciones[estado]
            est_id = id_por_estado[estado]
            self._dibujar_estado(x, y, est_id, estado is nfa.inicio, estado.es_final)

    def _layout_layered(self, nfa, estados) -> tuple[dict, int, int]:
        niveles: dict[object, int] = {nfa.inicio: 0}
        orden = [nfa.inicio]
        cola = [nfa.inicio]
        while cola:
            actual = cola.pop(0)
            nivel = niveles[actual]
            for simbolo, destinos in actual.transiciones.items():
                for destino in destinos:
                    if destino not in niveles:
                        niveles[destino] = nivel + 1
                        cola.append(destino)
                        orden.append(destino)
            for destino in actual.epsilon:
                if destino not in niveles:
                    niveles[destino] = nivel + 1
                    cola.append(destino)
                    orden.append(destino)
            for destino, _ in actual.epsilon_cond:
                if destino not in niveles:
                    niveles[destino] = nivel + 1
                    cola.append(destino)
                    orden.append(destino)

        for estado in estados:
            if estado not in niveles:
                niveles[estado] = max(niveles.values() or [0]) + 1
                orden.append(estado)

        capas: dict[int, list[object]] = {}
        for estado in orden:
            capas.setdefault(niveles[estado], []).append(estado)

        col_gap = 180
        row_gap = 80
        margen_x = 80
        margen_y = 80
        posiciones = {}

        max_col = max(capas.keys() or [0])
        for col in range(max_col + 1):
            fila = capas.get(col, [])
            total_fila = len(fila)
            alto_col = max(1, total_fila) * row_gap
            inicio_y = margen_y
            for idx, estado in enumerate(fila):
                x = margen_x + col * col_gap
                y = inicio_y + idx * row_gap
                posiciones[estado] = (x, y)

        ancho = margen_x * 2 + col_gap * max_col
        max_filas = max((len(v) for v in capas.values()), default=1)
        alto = margen_y * 2 + row_gap * (max_filas - 1)
        return posiciones, int(ancho), int(alto)

    def _dibujar_estado(self, x: float, y: float, est_id: int, es_inicio: bool, es_final: bool) -> None:
        r = 18
        color = "#22c55e" if es_final else "#38bdf8"
        borde = "#f59e0b" if es_inicio else color
        self.canvas.create_oval(x - r, y - r, x + r, y + r, fill="#0f172a", outline=borde, width=2)
        if es_final:
            self.canvas.create_oval(x - r + 4, y - r + 4, x + r - 4, y + r - 4, outline=color, width=2)
        self.canvas.create_text(x, y, text=str(est_id), fill="#f8fafc", font=("Consolas", 9, "bold"))
        if es_inicio:
            self.canvas.create_text(x, y - r - 10, text="inicio", fill="#f59e0b", font=("Consolas", 8))

    def _dibujar_arista(
        self,
        origen: tuple[float, float],
        destino: tuple[float, float],
        etiqueta: str,
        offset_idx: int,
        dashed: bool = False,
    ) -> None:
        x1, y1 = origen
        x2, y2 = destino
        if (x1, y1) == (x2, y2):
            r = 26
            self.canvas.create_oval(x1 - r, y1 - r * 2, x1 + r, y1, outline="#94a3b8", width=1)
            self.canvas.create_text(x1, y1 - r * 2 - 6, text=etiqueta, fill="#e2e8f0", font=("Consolas", 8))
            return

        dx = x2 - x1
        dy = y2 - y1
        distancia = (dx * dx + dy * dy) ** 0.5 or 1
        ux = dx / distancia
        uy = dy / distancia
        separacion = 22
        x1o = x1 + ux * separacion
        y1o = y1 + uy * separacion
        x2o = x2 - ux * separacion
        y2o = y2 - uy * separacion

        normal_x = -uy
        normal_y = ux
        desplazamiento = (offset_idx % 3) * 6
        x1o += normal_x * desplazamiento
        y1o += normal_y * desplazamiento
        x2o += normal_x * desplazamiento
        y2o += normal_y * desplazamiento

        estilo = (4, 2) if dashed else None
        es_hacia_adelante = x2o >= x1o
        self.canvas.create_line(
            x1o,
            y1o,
            x2o,
            y2o,
            arrow=tk.LAST,
            fill="#94a3b8" if es_hacia_adelante else "#64748b",
            width=1,
            dash=estilo,
        )
        mx = (x1o + x2o) / 2
        my = (y1o + y2o) / 2
        offset = -8 if es_hacia_adelante else 10
        self.canvas.create_text(mx, my + offset, text=etiqueta, fill="#e2e8f0", font=("Consolas", 8))
