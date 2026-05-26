"""Pestana de formulario interactivo."""
from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk

from logica.validador import validar_campo, validar_contrasena
from .theme import BG_PRIMARY, ERROR, FUENTE, SUCCESS


class TabFormulario(ttk.Frame):
    """Formulario con validaciones en tiempo real."""

    def __init__(self, master: tk.Misc) -> None:
        super().__init__(master, style="Bg.TFrame")
        self.vars: dict[str, tk.StringVar] = {}
        self.labels_estado: dict[str, ttk.Label] = {}
        self.entries: dict[str, ttk.Entry] = {}
        self._crear_ui()

    def _crear_ui(self) -> None:
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)

        canvas = tk.Canvas(self, bg=BG_PRIMARY, highlightthickness=0)
        scrollbar = ttk.Scrollbar(self, orient="vertical", command=canvas.yview)
        scroll_frame = ttk.Frame(canvas, style="Bg.TFrame")

        scroll_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scroll_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        scroll_frame.columnconfigure(0, weight=1)

        # -- Header --
        header = ttk.Frame(scroll_frame, style="Bg.TFrame")
        header.grid(row=0, column=0, sticky="ew", pady=(20, 10))
        header.columnconfigure(0, weight=1)

        ttk.Label(header, text="Formulario de registro", style="Title.TLabel").pack()
        ttk.Label(header, text="Complete todos los campos para validar", style="Subtitle.TLabel").pack()

        # -- Card --
        card = ttk.Frame(scroll_frame, style="Card.TFrame")
        card.grid(row=1, column=0, sticky="ew", padx=40, pady=(0, 20))
        card.columnconfigure(1, weight=1)

        campos = [
            ("Nombre completo", "nombre_completo", False),
            ("Correo electronico", "correo", False),
            ("Contrasena", "contrasena", True),
            ("Confirmar contrasena", "confirmacion_contrasena", True),
            ("Telefono", "telefono", False),
            ("Fecha de nacimiento", "fecha_nacimiento", False),
            ("Cedula", "cedula", False),
            ("Nombre de usuario", "nombre_usuario", False),
            ("Sitio web (opcional)", "url_sitio", False),
            ("Codigo postal", "codigo_postal", False),
        ]

        for fila, (etiqueta, clave, oculto) in enumerate(campos):
            row = fila * 2
            lbl = ttk.Label(card, text=etiqueta, font=(FUENTE, 10))
            lbl.grid(row=row, column=0, sticky="w", pady=(8, 0), padx=(16, 8))

            var = tk.StringVar()
            self.vars[clave] = var
            entry = ttk.Entry(card, textvariable=var, show="*" if oculto else "", font=(FUENTE, 10))
            entry.grid(row=row, column=1, sticky="ew", pady=(8, 0), padx=(0, 16))
            self.entries[clave] = entry

            lbl_estado = ttk.Label(card, text="", style="Muted.TLabel")
            lbl_estado.grid(row=row + 1, column=1, sticky="w", padx=(0, 16))
            self.labels_estado[clave] = lbl_estado

            var.trace_add("write", lambda *_args, c=clave: self._on_cambio(c))

        sep_fila = len(campos) * 2
        ttk.Separator(card, orient="horizontal").grid(row=sep_fila, column=0, columnspan=2, sticky="ew", pady=12, padx=16)

        ttk.Label(card, text="Fortaleza de contrasena", font=(FUENTE, 10)).grid(
            row=sep_fila + 1, column=0, sticky="w", pady=(0, 4), padx=(16, 8)
        )
        self.barra_fortaleza = ttk.Progressbar(card, maximum=4, mode="determinate")
        self.barra_fortaleza.grid(row=sep_fila + 1, column=1, sticky="ew", pady=(0, 4), padx=(0, 16))

        self.lbl_fortaleza = ttk.Label(card, text="Fortaleza: 0/4", style="Subtitle.TLabel")
        self.lbl_fortaleza.grid(row=sep_fila + 2, column=1, sticky="w", padx=(0, 16))

        btn_frame = ttk.Frame(card, style="Card.TFrame")
        btn_frame.grid(row=sep_fila + 3, column=0, columnspan=2, sticky="ew", pady=16, padx=16)
        btn_frame.columnconfigure(0, weight=1)

        btn_enviar = ttk.Button(btn_frame, text="Enviar formulario", command=self._enviar, style="TButton")
        btn_enviar.pack(fill=tk.X)

    def _on_cambio(self, clave: str) -> None:
        valor = self.vars[clave].get()

        if clave == "confirmacion_contrasena":
            referencia = self.vars["contrasena"].get()
            es_valido = valor == referencia and valor != ""
            mensaje = "Coincide" if es_valido else "No coincide"
            self._actualizar_estado(clave, es_valido, mensaje)
            return

        if clave == "contrasena":
            fortaleza = self._calcular_fortaleza(valor)
            self.barra_fortaleza["value"] = fortaleza
            self.lbl_fortaleza.config(text=f"Fortaleza: {fortaleza}/4")
            es_valido = validar_contrasena(valor)
            mensaje = "Contrasena segura" if es_valido else "Contrasena debil"
            self._actualizar_estado(clave, es_valido, mensaje)
            return

        es_valido, mensaje = validar_campo(valor, clave)
        if clave == "nombre_usuario":
            disponible = self._simular_disponibilidad(valor)
            if es_valido and not disponible:
                es_valido = False
                mensaje = "Nombre no disponible"
        self._actualizar_estado(clave, es_valido, mensaje)

    def _actualizar_estado(self, clave: str, es_valido: bool, mensaje: str) -> None:
        lbl = self.labels_estado[clave]
        entry = self.entries[clave]
        if es_valido:
            lbl.config(text=f"✓ {mensaje}", foreground=SUCCESS)
            entry.configure(style="Valido.TEntry")
        else:
            lbl.config(text=f"✗ {mensaje}", foreground=ERROR)
            entry.configure(style="Invalido.TEntry")

    def _calcular_fortaleza(self, valor: str) -> int:
        puntaje = 0
        if len(valor) >= 8:
            puntaje += 1
        if any(ch.isupper() for ch in valor):
            puntaje += 1
        if any(ch.islower() for ch in valor):
            puntaje += 1
        if any(ch.isdigit() for ch in valor):
            puntaje += 1
        if any(ch in "!@#$%^&*" for ch in valor):
            puntaje = min(4, puntaje + 1)
        return min(puntaje, 4)

    def _simular_disponibilidad(self, valor: str) -> bool:
        if not valor:
            return False
        return not valor.endswith("1")

    def _enviar(self) -> None:
        errores = []
        for clave, var in self.vars.items():
            valor = var.get()
            if clave == "confirmacion_contrasena":
                if valor != self.vars["contrasena"].get():
                    errores.append("Confirmacion de contrasena no coincide")
                continue
            if clave == "contrasena":
                if not validar_contrasena(valor):
                    errores.append("Contrasena no cumple requisitos")
                continue
            es_valido, mensaje = validar_campo(valor, clave)
            if not es_valido:
                errores.append(f"{clave}: {mensaje}")
        if errores:
            messagebox.showerror("Errores en el formulario", "\n".join(errores))
        else:
            messagebox.showinfo("Formulario valido", "Todos los campos son correctos.")
