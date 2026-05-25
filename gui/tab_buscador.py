"""Pestana de busqueda en texto."""
from __future__ import annotations

import itertools
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from logica.buscador import buscar_en_texto, buscar_patron_personalizado, cargar_archivo, generar_reporte
from motor import RegexError
from patrones.definiciones import DESCRIPCION_PATRONES, PATRONES

COLORES = [
    "#f87171", "#60a5fa", "#34d399", "#fbbf24",
    "#c084fc", "#f472b6", "#22d3ee", "#a3e635",
    "#fb923c", "#818cf8", "#e879f9", "#2dd4bf",
]


class TabBuscador(ttk.Frame):
    """Pestana con busqueda y resaltado de patrones."""

    def __init__(self, master: tk.Misc) -> None:
        super().__init__(master, style="Bg.TFrame")
        self.vars_patrones: dict[str, tk.BooleanVar] = {}
        self.patrones_personalizados: dict[str, str] = {}
        self._color_por_patron: dict[str, str] = {}
        self._color_cycle = itertools.cycle(COLORES)
        self._contenedor_checks: ttk.Frame | None = None
        self._crear_ui()

    def _crear_ui(self) -> None:
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)

        panel_izq = ttk.Frame(self, style="Bg.TFrame")
        panel_izq.grid(row=0, column=0, sticky="ns", padx=(10, 0), pady=10)

        panel_der = ttk.Frame(self, style="Bg.TFrame")
        panel_der.grid(row=0, column=1, sticky="nsew", padx=(10, 10), pady=10)
        panel_der.rowconfigure(1, weight=1)
        panel_der.rowconfigure(3, weight=1)
        panel_der.columnconfigure(0, weight=1)

        self._crear_selector_patrones(panel_izq)
        self._crear_patron_personalizado(panel_izq)
        self._crear_area_texto(panel_der)
        self._crear_resultados(panel_der)

    def _crear_selector_patrones(self, parent: ttk.Frame) -> None:
        frame = ttk.LabelFrame(parent, text="Patrones", style="Card.TLabelframe")
        frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        canvas = tk.Canvas(frame, width=260, height=300, bg="#0f172a", highlightthickness=0)
        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=canvas.yview)
        contenedor = ttk.Frame(canvas, style="Bg.TFrame")
        self._contenedor_checks = contenedor

        contenedor.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=contenedor, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        for nombre in sorted(PATRONES.keys()):
            var = tk.BooleanVar(value=False)
            self.vars_patrones[nombre] = var
            desc = DESCRIPCION_PATRONES.get(nombre, nombre)
            cb = ttk.Checkbutton(contenedor, text=f"{nombre} — {desc}", variable=var)
            cb.pack(anchor="w", padx=6, pady=3)

    def _crear_patron_personalizado(self, parent: ttk.Frame) -> None:
        frame = ttk.LabelFrame(parent, text="Patron personalizado", style="Card.TLabelframe")
        frame.pack(fill=tk.X, pady=(0, 10))

        self.entry_patron = ttk.Entry(frame, font=("Consolas", 10))
        self.entry_patron.pack(fill=tk.X, padx=8, pady=(8, 4))

        btn_agregar = ttk.Button(frame, text="+ Agregar patron", command=self._agregar_patron, style="Small.TButton")
        btn_agregar.pack(fill=tk.X, padx=8, pady=(0, 8))

    def _crear_area_texto(self, parent: ttk.Frame) -> None:
        frame = ttk.LabelFrame(parent, text="Texto de entrada", style="Card.TLabelframe")
        frame.grid(row=0, column=0, sticky="nsew")
        frame.rowconfigure(0, weight=1)
        frame.columnconfigure(0, weight=1)

        self.text_entrada = tk.Text(
            frame, wrap="word", height=12,
            bg="#0f172a", fg="#f8fafc", insertbackground="#f8fafc",
            font=("Consolas", 11), relief="flat", borderwidth=8
        )
        self.text_entrada.grid(row=0, column=0, sticky="nsew", padx=8, pady=(8, 0))

        botones = ttk.Frame(frame, style="Bg.TFrame")
        botones.grid(row=1, column=0, sticky="ew", padx=8, pady=8)
        botones.columnconfigure((0, 1, 2), weight=1)

        ttk.Button(botones, text="Cargar archivo", command=self._cargar_archivo, style="Secondary.TButton").grid(
            row=0, column=0, sticky="ew", padx=(0, 4)
        )
        ttk.Button(botones, text="Limpiar", command=self._limpiar, style="Secondary.TButton").grid(
            row=0, column=1, sticky="ew", padx=(4, 4)
        )
        ttk.Button(botones, text="Buscar patrones", command=self._buscar, style="TButton").grid(
            row=0, column=2, sticky="ew", padx=(4, 0)
        )

    def _crear_resultados(self, parent: ttk.Frame) -> None:
        frame = ttk.LabelFrame(parent, text="Resultados", style="Card.TLabelframe")
        frame.grid(row=2, column=0, sticky="nsew")
        frame.rowconfigure(0, weight=1)
        frame.columnconfigure(0, weight=1)

        self.text_resultados = tk.Text(
            frame, wrap="word", state="disabled",
            bg="#0b1020", fg="#f8fafc", font=("Consolas", 10),
            relief="flat", borderwidth=8
        )
        self.text_resultados.grid(row=0, column=0, sticky="nsew", padx=8, pady=(8, 0))

        btn_exportar = ttk.Button(
            frame, text="Exportar reporte", command=self._exportar_reporte, style="Secondary.TButton"
        )
        btn_exportar.grid(row=1, column=0, sticky="ew", padx=8, pady=8)

    def _agregar_patron(self) -> None:
        patron = self.entry_patron.get().strip()
        if not patron:
            return
        nombre = f"personalizado_{len(self.patrones_personalizados) + 1}"
        self.patrones_personalizados[nombre] = patron
        var = tk.BooleanVar(value=True)
        self.vars_patrones[nombre] = var
        if self._contenedor_checks is not None:
            cb = ttk.Checkbutton(self._contenedor_checks, text=nombre, variable=var)
            cb.pack(anchor="w", padx=6, pady=3)
        self.entry_patron.delete(0, tk.END)

    def _cargar_archivo(self) -> None:
        ruta = filedialog.askopenfilename(filetypes=[("Text files", "*.txt")])
        if not ruta:
            return
        try:
            contenido = cargar_archivo(ruta)
        except Exception as exc:
            messagebox.showerror("Error", f"No se pudo leer el archivo: {exc}")
            return
        self.text_entrada.delete("1.0", tk.END)
        self.text_entrada.insert(tk.END, contenido)

    def _limpiar(self) -> None:
        self.text_entrada.delete("1.0", tk.END)
        self._actualizar_resultados("")

    def _buscar(self) -> None:
        texto = self.text_entrada.get("1.0", tk.END)
        seleccionados = [k for k, v in self.vars_patrones.items() if v.get()]
        resultados = {}

        for tag in self.text_entrada.tag_names():
            self.text_entrada.tag_delete(tag)

        try:
            predef = [k for k in seleccionados if k in PATRONES]
            resultados.update(buscar_en_texto(texto, predef))
            for nombre in seleccionados:
                if nombre in self.patrones_personalizados:
                    resultados[nombre] = buscar_patron_personalizado(texto, self.patrones_personalizados[nombre])
        except RegexError as exc:
            messagebox.showerror("Error", f"Regex invalida: {exc}")
            return

        self._resaltar_resultados(resultados)
        self._actualizar_resultados(generar_reporte(resultados))

    def _resaltar_resultados(self, resultados: dict[str, list[tuple[str, int, int]]]) -> None:
        for nombre, coincidencias in resultados.items():
            color = self._color_por_patron.get(nombre)
            if not color:
                color = next(self._color_cycle)
                self._color_por_patron[nombre] = color
            self.text_entrada.tag_configure(nombre, background=color, foreground="#0f172a")
            for _, inicio, fin in coincidencias:
                ini_idx = self.text_entrada.index(f"1.0+{inicio}c")
                fin_idx = self.text_entrada.index(f"1.0+{fin}c")
                self.text_entrada.tag_add(nombre, ini_idx, fin_idx)

    def _actualizar_resultados(self, texto: str) -> None:
        self.text_resultados.configure(state="normal")
        self.text_resultados.delete("1.0", tk.END)
        self.text_resultados.insert(tk.END, texto)
        self.text_resultados.configure(state="disabled")

    def _exportar_reporte(self) -> None:
        ruta = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Text files", "*.txt")])
        if not ruta:
            return
        contenido = self.text_resultados.get("1.0", tk.END)
        try:
            with open(ruta, "w", encoding="utf-8") as f:
                f.write(contenido)
        except Exception as exc:
            messagebox.showerror("Error", f"No se pudo guardar el reporte: {exc}")
