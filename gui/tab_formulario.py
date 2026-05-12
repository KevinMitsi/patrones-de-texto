"""Pestana de formulario interactivo."""
from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk

from logica.validador import validar_campo, validar_contrasena


class TabFormulario(ttk.Frame):
    """Formulario con validaciones en tiempo real."""

    def __init__(self, master: tk.Misc) -> None:
        super().__init__(master)
        self.vars: dict[str, tk.StringVar] = {}
        self.labels_estado: dict[str, ttk.Label] = {}
        self.entries: dict[str, ttk.Entry] = {}
        self._crear_ui()

    def _crear_ui(self) -> None:
        self.columnconfigure(0, weight=1)
        contenedor = ttk.Frame(self)
        contenedor.grid(row=0, column=0, sticky="nsew", padx=20, pady=20)
        contenedor.columnconfigure(1, weight=1)

        campos = [
            ("Nombre completo", "nombre_completo"),
            ("Correo electronico", "correo"),
            ("Contrasena", "contrasena"),
            ("Confirmar contrasena", "confirmacion_contrasena"),
            ("Telefono", "telefono"),
            ("Fecha de nacimiento", "fecha_nacimiento"),
            ("Cedula", "cedula"),
            ("Nombre de usuario", "nombre_usuario"),
            ("Sitio web (opcional)", "url_sitio"),
            ("Codigo postal", "codigo_postal"),
        ]

        for fila, (etiqueta, clave) in enumerate(campos):
            ttk.Label(contenedor, text=etiqueta).grid(row=fila * 2, column=0, sticky="w", pady=2)
            var = tk.StringVar()
            self.vars[clave] = var
            entry = ttk.Entry(contenedor, textvariable=var, show="*" if "contrasena" in clave else "")
            entry.grid(row=fila * 2, column=1, sticky="ew", pady=2)
            self.entries[clave] = entry

            lbl_estado = ttk.Label(contenedor, text="")
            lbl_estado.grid(row=fila * 2 + 1, column=1, sticky="w")
            self.labels_estado[clave] = lbl_estado

            var.trace_add("write", lambda *_args, c=clave: self._on_cambio(c))

        fila_extra = len(campos) * 2
        ttk.Label(contenedor, text="Fortaleza de contrasena").grid(row=fila_extra, column=0, sticky="w", pady=2)
        self.barra_fortaleza = ttk.Progressbar(contenedor, maximum=4)
        self.barra_fortaleza.grid(row=fila_extra, column=1, sticky="ew", pady=2)
        self.lbl_fortaleza = ttk.Label(contenedor, text="Fortaleza: 0/4")
        self.lbl_fortaleza.grid(row=fila_extra + 1, column=1, sticky="w")

        ttk.Button(contenedor, text="Enviar formulario", command=self._enviar).grid(
            row=fila_extra + 2, column=0, columnspan=2, sticky="ew", pady=10
        )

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
            lbl.config(text=f"OK: {mensaje}", foreground="#22c55e")
            entry.configure(style="Valido.TEntry")
        else:
            lbl.config(text=f"X: {mensaje}", foreground="#ef4444")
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
            messagebox.showerror("Errores", "\n".join(errores))
        else:
            messagebox.showinfo("Formulario", "Formulario valido")
