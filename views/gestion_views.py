"""Vistas de Dashboard y gestión administrativa (Propiedades, Clientes, Agentes, Usuarios, Auditoría)."""

from __future__ import annotations

import tkinter as tk
from decimal import Decimal
from tkinter import filedialog, messagebox, ttk
from typing import Any

from controllers.gestion_controller import GestionController
from database.conexion import DatabaseError
from utils.formato import formato_fecha, formato_moneda, parsear_fecha, to_decimal
from views.estilos import ACCENT, CARD, MUTED, NAVY, SUCCESS, crear_treeview


class DashboardView(ttk.Frame):
    """Resumen ejecutivo con métricas en tiempo real de la inmobiliaria."""

    def __init__(self, parent: tk.Widget, controller: GestionController) -> None:
        super().__init__(parent)
        self._controller = controller
        self._cards_vars: dict[str, tk.StringVar] = {}
        self._construir_ui()
        self.actualizar()

    def _construir_ui(self) -> None:
        self.columnconfigure((0, 1, 2), weight=1)

        top = ttk.Frame(self)
        top.grid(row=0, column=0, columnspan=3, sticky="ew", pady=(0, 12))
        ttk.Label(top, text="Panel General — Propiedades Ideales", style="Title.TLabel").pack(
            side="left"
        )
        ttk.Button(
            top, text="Actualizar Métricas", style="Accent.TButton", command=self.actualizar
        ).pack(side="right")

        tarjetas = [
            ("total_propiedades", "Total Propiedades", NAVY),
            ("disponibles_venta", "Disponibles para Venta", SUCCESS),
            ("propiedades_vendidas", "Propiedades Vendidas", ACCENT),
            ("total_clientes", "Clientes Registrados", NAVY),
            ("total_agentes", "Agentes Activos", ACCENT),
            ("ventas_activas", "Ventas Activas", SUCCESS),
        ]

        for idx, (clave, titulo, color) in enumerate(tarjetas):
            fila = 1 + idx // 3
            col = idx % 3
            card = tk.Frame(
                self, bg=CARD, highlightthickness=1, highlightbackground="#CBD5E1", padx=18, pady=16
            )
            card.grid(row=fila, column=col, sticky="nsew", padx=6, pady=6)
            var = tk.StringVar(value="0")
            self._cards_vars[clave] = var
            tk.Label(card, text=titulo, font=("Segoe UI", 10, "bold"), fg=MUTED, bg=CARD).pack(
                anchor="w"
            )
            tk.Label(card, textvariable=var, font=("Segoe UI", 24, "bold"), fg=color, bg=CARD).pack(
                anchor="w", pady=(6, 0)
            )

        monto_card = tk.Frame(
            self, bg=CARD, highlightthickness=1, highlightbackground="#CBD5E1", padx=18, pady=18
        )
        monto_card.grid(row=3, column=0, columnspan=3, sticky="ew", padx=6, pady=(8, 0))
        self._var_monto = tk.StringVar(value="$0.00")
        tk.Label(
            monto_card,
            text="Monto Total en Ventas Activas (No Anuladas)",
            font=("Segoe UI", 11, "bold"),
            fg=MUTED,
            bg=CARD,
        ).pack(anchor="w")
        tk.Label(
            monto_card,
            textvariable=self._var_monto,
            font=("Segoe UI", 26, "bold"),
            fg=NAVY,
            bg=CARD,
        ).pack(anchor="w", pady=(6, 0))

    def actualizar(self) -> None:
        try:
            datos = self._controller.obtener_dashboard()
        except DatabaseError as exc:
            messagebox.showerror("Error", str(exc))
            return

        for clave, var in self._cards_vars.items():
            var.set(str(datos.get(clave, 0)))
        self._var_monto.set(formato_moneda(datos.get("monto_ventas_activas", 0)))


class PropiedadesView(ttk.Frame):
    """Gestión CRUD de propiedades (solo Administrador)."""

    def __init__(self, parent: tk.Widget, controller: GestionController) -> None:
        super().__init__(parent)
        self._controller = controller
        self._propietarios: list[dict[str, Any]] = []
        self._registro_id: int | None = None
        self._construir_ui()
        self.cargar()

    def _construir_ui(self) -> None:
        self.columnconfigure(0, weight=1)
        self.rowconfigure(2, weight=1)

        top = ttk.Frame(self)
        top.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        ttk.Label(top, text="Gestión de Propiedades", style="Title.TLabel").pack(side="left")

        busq = ttk.Frame(top)
        busq.pack(side="right")
        self._var_buscar = tk.StringVar()
        ttk.Entry(busq, textvariable=self._var_buscar, width=28).pack(side="left", padx=4)
        ttk.Button(busq, text="Buscar", style="Primary.TButton", command=self.cargar).pack(
            side="left", padx=2
        )

        # Formulario
        form = ttk.LabelFrame(self, text="Datos de la Propiedad", style="Card.TLabelframe", padding=10)
        form.grid(row=1, column=0, sticky="ew", pady=(0, 8))
        for c in (1, 3, 5):
            form.columnconfigure(c, weight=1)

        self._vars: dict[str, tk.StringVar] = {
            "tipo": tk.StringVar(value="VIVIENDA"),
            "subtipo": tk.StringVar(value="CASA"),
            "direccion": tk.StringVar(),
            "disponibilidad": tk.StringVar(value="VENTA"),
            "precio": tk.StringVar(value="0.00"),
            "comision": tk.StringVar(value="0.00"),
            "propietario": tk.StringVar(),
            "foto": tk.StringVar(),
            "sup_terreno": tk.StringVar(value="0"),
            "sup_const": tk.StringVar(value="0"),
            "habitaciones": tk.StringVar(value="0"),
            "banos": tk.StringVar(value="0"),
            "estado_cons": tk.StringVar(value="Bueno"),
            "situacion_legal": tk.StringVar(value="Al día"),
            "caracteristicas": tk.StringVar(),
        }

        ttk.Label(form, text="Tipo*:", style="Card.TLabel").grid(row=0, column=0, sticky="w", padx=4, pady=3)
        ttk.Combobox(
            form,
            textvariable=self._vars["tipo"],
            state="readonly",
            values=["VIVIENDA", "COMERCIAL", "TERRENO", "INDUSTRIAL"],
        ).grid(row=0, column=1, sticky="ew", padx=4, pady=3)

        ttk.Label(form, text="Subtipo:", style="Card.TLabel").grid(row=0, column=2, sticky="w", padx=4, pady=3)
        ttk.Combobox(
            form,
            textvariable=self._vars["subtipo"],
            state="readonly",
            values=["", "DEPARTAMENTO", "CASA", "LOCAL", "OFICINA"],
        ).grid(row=0, column=3, sticky="ew", padx=4, pady=3)

        ttk.Label(form, text="Disponibilidad*:", style="Card.TLabel").grid(
            row=0, column=4, sticky="w", padx=4, pady=3
        )
        ttk.Combobox(
            form,
            textvariable=self._vars["disponibilidad"],
            state="readonly",
            values=["VENTA", "ALQUILER", "AMBAS"],
        ).grid(row=0, column=5, sticky="ew", padx=4, pady=3)

        ttk.Label(form, text="Dirección*:", style="Card.TLabel").grid(
            row=1, column=0, sticky="w", padx=4, pady=3
        )
        ttk.Entry(form, textvariable=self._vars["direccion"]).grid(
            row=1, column=1, columnspan=3, sticky="ew", padx=4, pady=3
        )

        ttk.Label(form, text="Propietario*:", style="Card.TLabel").grid(
            row=1, column=4, sticky="w", padx=4, pady=3
        )
        self._cmb_prop = ttk.Combobox(
            form, textvariable=self._vars["propietario"], state="readonly"
        )
        self._cmb_prop.grid(row=1, column=5, sticky="ew", padx=4, pady=3)

        ttk.Label(form, text="Precio Solicitado*:", style="Card.TLabel").grid(
            row=2, column=0, sticky="w", padx=4, pady=3
        )
        ttk.Entry(form, textvariable=self._vars["precio"]).grid(row=2, column=1, sticky="ew", padx=4, pady=3)

        ttk.Label(form, text="Comisión:", style="Card.TLabel").grid(
            row=2, column=2, sticky="w", padx=4, pady=3
        )
        ttk.Entry(form, textvariable=self._vars["comision"]).grid(
            row=2, column=3, sticky="ew", padx=4, pady=3
        )

        ttk.Label(form, text="Ruta Foto:", style="Card.TLabel").grid(
            row=2, column=4, sticky="w", padx=4, pady=3
        )
        foto_fr = ttk.Frame(form, style="Card.TFrame")
        foto_fr.grid(row=2, column=5, sticky="ew", padx=4, pady=3)
        foto_fr.columnconfigure(0, weight=1)
        ttk.Entry(foto_fr, textvariable=self._vars["foto"]).grid(row=0, column=0, sticky="ew")
        ttk.Button(foto_fr, text="...", width=3, command=self._elegir_foto).grid(
            row=0, column=1, padx=(4, 0)
        )

        ttk.Label(form, text="Sup. Terreno (m²):", style="Card.TLabel").grid(
            row=3, column=0, sticky="w", padx=4, pady=3
        )
        ttk.Entry(form, textvariable=self._vars["sup_terreno"]).grid(
            row=3, column=1, sticky="ew", padx=4, pady=3
        )
        ttk.Label(form, text="Hab. / Baños:", style="Card.TLabel").grid(
            row=3, column=2, sticky="w", padx=4, pady=3
        )
        hb_fr = ttk.Frame(form, style="Card.TFrame")
        hb_fr.grid(row=3, column=3, sticky="ew", padx=4, pady=3)
        ttk.Entry(hb_fr, textvariable=self._vars["habitaciones"], width=8).pack(side="left", padx=(0, 4))
        ttk.Entry(hb_fr, textvariable=self._vars["banos"], width=8).pack(side="left")

        ttk.Label(form, text="Características:", style="Card.TLabel").grid(
            row=3, column=4, sticky="w", padx=4, pady=3
        )
        ttk.Entry(form, textvariable=self._vars["caracteristicas"]).grid(
            row=3, column=5, sticky="ew", padx=4, pady=3
        )

        btns = ttk.Frame(form, style="Card.TFrame")
        btns.grid(row=4, column=0, columnspan=6, sticky="e", pady=(6, 0))
        ttk.Button(btns, text="Nuevo / Limpiar", command=self._limpiar).pack(side="left", padx=4)
        ttk.Button(btns, text="Guardar", style="Success.TButton", command=self._guardar).pack(
            side="left", padx=4
        )
        ttk.Button(btns, text="Eliminar", style="Danger.TButton", command=self._eliminar).pack(
            side="left", padx=4
        )

        self._tree = crear_treeview(
            self,
            columnas=("id", "tipo", "subtipo", "direccion", "disp", "precio", "vendida", "propietario"),
            encabezados=("ID", "Tipo", "Subtipo", "Dirección", "Disp.", "Precio", "Estado", "Propietario"),
            anchos=(50, 95, 105, 250, 85, 115, 90, 170),
            alineaciones=("center", "center", "center", "w", "center", "e", "center", "w"),
            height=9,
        )
        self._tree._contenedor_frame.grid(row=2, column=0, sticky="nsew")  # type: ignore[attr-defined]
        self._tree.bind("<<TreeviewSelect>>", self._al_seleccionar)

    def _elegir_foto(self) -> None:
        ruta = filedialog.askopenfilename(
            title="Seleccionar imagen",
            filetypes=[("Imágenes", "*.png *.jpg *.jpeg *.webp")],
        )
        if ruta:
            self._vars["foto"].set(ruta)

    def cargar(self) -> None:
        try:
            self._propietarios = self._controller.listar_propietarios_catalogo()
            self._cmb_prop["values"] = [
                f"#{p['codigo']} - {p['nombre']}" for p in self._propietarios
            ]
            if self._propietarios and not self._vars["propietario"].get():
                self._cmb_prop.current(0)

            filas = self._controller.listar_propiedades(self._var_buscar.get())
        except DatabaseError as exc:
            messagebox.showerror("Error", str(exc))
            return

        for item in self._tree.get_children():
            self._tree.delete(item)
        for p in filas:
            estado_txt = "VENDIDA" if int(p.get("vendida", 0)) == 1 else "Disponible"
            self._tree.insert(
                "",
                "end",
                iid=str(p["codigo_propiedad"]),
                values=(
                    p["codigo_propiedad"],
                    p["tipo"],
                    p.get("subtipo") or "",
                    p["direccion_completa"],
                    p["disponibilidad"],
                    formato_moneda(p["precio_solicitado"]),
                    estado_txt,
                    p["propietario"],
                ),
            )
        self._filas_cache = {int(p["codigo_propiedad"]): p for p in filas}

    def _al_seleccionar(self, _event=None) -> None:
        sel = self._tree.selection()
        if not sel:
            return
        cid = int(sel[0])
        p = self._filas_cache.get(cid)
        if not p:
            return
        self._registro_id = cid
        self._vars["tipo"].set(p["tipo"])
        self._vars["subtipo"].set(p.get("subtipo") or "")
        self._vars["direccion"].set(p["direccion_completa"])
        self._vars["disponibilidad"].set(p["disponibilidad"])
        self._vars["precio"].set(str(p.get("precio_solicitado") or "0.00"))
        self._vars["comision"].set(str(p.get("comision_aplicable") or "0.00"))
        self._vars["foto"].set(p.get("foto") or "")
        self._vars["sup_terreno"].set(str(p.get("superficie_terreno") or "0"))
        self._vars["habitaciones"].set(str(p.get("habitaciones") or "0"))
        self._vars["banos"].set(str(p.get("banos") or "0"))
        self._vars["caracteristicas"].set(p.get("caracteristicas_destacadas") or "")

        for idx, prop in enumerate(self._propietarios):
            if int(prop["codigo"]) == int(p["codigo_propietario"]):
                self._cmb_prop.current(idx)
                break

    def _limpiar(self) -> None:
        self._registro_id = None
        self._vars["direccion"].set("")
        self._vars["precio"].set("0.00")
        self._vars["comision"].set("0.00")
        self._vars["foto"].set("")
        self._vars["caracteristicas"].set("")

    def _guardar(self) -> None:
        idx = self._cmb_prop.current()
        if idx < 0:
            messagebox.showwarning("Atención", "Seleccione un propietario.")
            return
        direccion = self._vars["direccion"].get().strip()
        if not direccion:
            messagebox.showwarning("Atención", "La dirección es obligatoria.")
            return
        datos = {
            "tipo": self._vars["tipo"].get(),
            "subtipo": self._vars["subtipo"].get() or None,
            "direccion_completa": direccion,
            "disponibilidad": self._vars["disponibilidad"].get(),
            "precio_solicitado": to_decimal(self._vars["precio"].get()),
            "comision_aplicable": to_decimal(self._vars["comision"].get()),
            "foto": self._vars["foto"].get().strip(),
            "superficie_terreno": to_decimal(self._vars["sup_terreno"].get()),
            "superficie_construida": to_decimal(self._vars["sup_const"].get()),
            "habitaciones": int(self._vars["habitaciones"].get() or 0),
            "banos": int(self._vars["banos"].get() or 0),
            "estado_conservacion": self._vars["estado_cons"].get(),
            "situacion_legal": self._vars["situacion_legal"].get(),
            "caracteristicas_destacadas": self._vars["caracteristicas"].get().strip(),
            "codigo_propietario": int(self._propietarios[idx]["codigo"]),
        }
        try:
            self._controller.guardar_propiedad(self._registro_id, datos)
            messagebox.showinfo("Guardado", "Propiedad guardada correctamente.")
            self._limpiar()
            self.cargar()
        except (DatabaseError, ValueError) as exc:
            messagebox.showerror("Error", str(exc))

    def _eliminar(self) -> None:
        if self._registro_id is None:
            messagebox.showinfo("Selección", "Seleccione una propiedad de la tabla.")
            return
        if not messagebox.askyesno("Confirmar", "¿Eliminar la propiedad seleccionada?"):
            return
        try:
            self._controller.eliminar_propiedad(self._registro_id)
            self._limpiar()
            self.cargar()
        except DatabaseError as exc:
            messagebox.showerror("Error", str(exc))


class ClientesView(ttk.Frame):
    """Gestión CRUD de clientes (solo Administrador)."""

    def __init__(self, parent: tk.Widget, controller: GestionController) -> None:
        super().__init__(parent)
        self._controller = controller
        self._agentes: list[dict[str, Any]] = []
        self._registro_id: int | None = None
        self._construir_ui()
        self.cargar()

    def _construir_ui(self) -> None:
        self.columnconfigure(0, weight=1)
        self.rowconfigure(2, weight=1)

        top = ttk.Frame(self)
        top.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        ttk.Label(top, text="Gestión de Clientes", style="Title.TLabel").pack(side="left")

        busq = ttk.Frame(top)
        busq.pack(side="right")
        self._var_buscar = tk.StringVar()
        ttk.Entry(busq, textvariable=self._var_buscar, width=28).pack(side="left", padx=4)
        ttk.Button(busq, text="Buscar", style="Primary.TButton", command=self.cargar).pack(
            side="left", padx=2
        )

        form = ttk.LabelFrame(self, text="Datos del Cliente", style="Card.TLabelframe", padding=10)
        form.grid(row=1, column=0, sticky="ew", pady=(0, 8))
        for c in (1, 3, 5):
            form.columnconfigure(c, weight=1)

        self._vars = {
            "nombres": tk.StringVar(),
            "telefono": tk.StringVar(),
            "correo": tk.StringVar(),
            "presupuesto": tk.StringVar(value="0.00"),
            "zona": tk.StringVar(),
            "tipo": tk.StringVar(value="CASA"),
            "urgencia": tk.StringVar(value="Media"),
            "origen": tk.StringVar(value="Sitio Web"),
            "agente": tk.StringVar(),
        }

        ttk.Label(form, text="Nombre Completo*:", style="Card.TLabel").grid(row=0, column=0, sticky="w", padx=4, pady=3)
        ttk.Entry(form, textvariable=self._vars["nombres"]).grid(row=0, column=1, sticky="ew", padx=4, pady=3)

        ttk.Label(form, text="Teléfono:", style="Card.TLabel").grid(row=0, column=2, sticky="w", padx=4, pady=3)
        ttk.Entry(form, textvariable=self._vars["telefono"]).grid(row=0, column=3, sticky="ew", padx=4, pady=3)

        ttk.Label(form, text="Correo:", style="Card.TLabel").grid(row=0, column=4, sticky="w", padx=4, pady=3)
        ttk.Entry(form, textvariable=self._vars["correo"]).grid(row=0, column=5, sticky="ew", padx=4, pady=3)

        ttk.Label(form, text="Presupuesto ($):", style="Card.TLabel").grid(row=1, column=0, sticky="w", padx=4, pady=3)
        ttk.Entry(form, textvariable=self._vars["presupuesto"]).grid(row=1, column=1, sticky="ew", padx=4, pady=3)

        ttk.Label(form, text="Zona Interés:", style="Card.TLabel").grid(row=1, column=2, sticky="w", padx=4, pady=3)
        ttk.Entry(form, textvariable=self._vars["zona"]).grid(row=1, column=3, sticky="ew", padx=4, pady=3)

        ttk.Label(form, text="Agente Asignado:", style="Card.TLabel").grid(row=1, column=4, sticky="w", padx=4, pady=3)
        self._cmb_agente = ttk.Combobox(form, textvariable=self._vars["agente"], state="readonly")
        self._cmb_agente.grid(row=1, column=5, sticky="ew", padx=4, pady=3)

        ttk.Label(form, text="Tipo Buscado:", style="Card.TLabel").grid(row=2, column=0, sticky="w", padx=4, pady=3)
        ttk.Entry(form, textvariable=self._vars["tipo"]).grid(row=2, column=1, sticky="ew", padx=4, pady=3)

        ttk.Label(form, text="Urgencia:", style="Card.TLabel").grid(row=2, column=2, sticky="w", padx=4, pady=3)
        ttk.Combobox(
            form,
            textvariable=self._vars["urgencia"],
            state="readonly",
            values=["Alta", "Media", "Baja"],
        ).grid(row=2, column=3, sticky="ew", padx=4, pady=3)

        ttk.Label(form, text="Origen:", style="Card.TLabel").grid(row=2, column=4, sticky="w", padx=4, pady=3)
        ttk.Entry(form, textvariable=self._vars["origen"]).grid(row=2, column=5, sticky="ew", padx=4, pady=3)

        btns = ttk.Frame(form, style="Card.TFrame")
        btns.grid(row=3, column=0, columnspan=6, sticky="e", pady=(6, 0))
        ttk.Button(btns, text="Nuevo / Limpiar", command=self._limpiar).pack(side="left", padx=4)
        ttk.Button(btns, text="Guardar", style="Success.TButton", command=self._guardar).pack(
            side="left", padx=4
        )
        ttk.Button(btns, text="Eliminar", style="Danger.TButton", command=self._eliminar).pack(
            side="left", padx=4
        )

        self._tree = crear_treeview(
            self,
            columnas=("id", "nombres", "telefono", "correo", "presupuesto", "zona", "agente"),
            encabezados=("ID", "Nombres", "Teléfono", "Correo", "Presupuesto", "Zona Interés", "Agente"),
            anchos=(50, 180, 115, 175, 115, 150, 160),
            alineaciones=("center", "w", "w", "w", "e", "w", "w"),
            height=10,
        )
        self._tree._contenedor_frame.grid(row=2, column=0, sticky="nsew")  # type: ignore[attr-defined]
        self._tree.bind("<<TreeviewSelect>>", self._al_seleccionar)

    def cargar(self) -> None:
        try:
            self._agentes = self._controller.listar_agentes_catalogo()
            self._cmb_agente["values"] = ["(Sin Asignar)"] + [
                f"#{a['codigo']} - {a['nombre']}" for a in self._agentes
            ]
            if not self._vars["agente"].get():
                self._cmb_agente.current(0)

            filas = self._controller.listar_clientes(self._var_buscar.get())
        except DatabaseError as exc:
            messagebox.showerror("Error", str(exc))
            return

        for item in self._tree.get_children():
            self._tree.delete(item)
        for c in filas:
            self._tree.insert(
                "",
                "end",
                iid=str(c["codigo_cliente"]),
                values=(
                    c["codigo_cliente"],
                    c["nombres"],
                    c.get("telefono") or "",
                    c.get("correo") or "",
                    formato_moneda(c.get("presupuesto_aproximado")),
                    c.get("zona_interes") or "",
                    c.get("agente_responsable") or "Sin Asignar",
                ),
            )
        self._filas_cache = {int(c["codigo_cliente"]): c for c in filas}

    def _al_seleccionar(self, _event=None) -> None:
        sel = self._tree.selection()
        if not sel:
            return
        cid = int(sel[0])
        c = self._filas_cache.get(cid)
        if not c:
            return
        self._registro_id = cid
        self._vars["nombres"].set(c["nombres"])
        self._vars["telefono"].set(c.get("telefono") or "")
        self._vars["correo"].set(c.get("correo") or "")
        self._vars["presupuesto"].set(str(c.get("presupuesto_aproximado") or "0.00"))
        self._vars["zona"].set(c.get("zona_interes") or "")
        self._vars["tipo"].set(c.get("tipo_propiedad_buscada") or "")
        self._vars["urgencia"].set(c.get("urgencia_busqueda") or "Media")
        self._vars["origen"].set(c.get("origen_contacto") or "")

        cod_emp = c.get("codigo_empleado")
        self._cmb_agente.current(0)
        if cod_emp is not None:
            for idx, ag in enumerate(self._agentes, start=1):
                if int(ag["codigo"]) == int(cod_emp):
                    self._cmb_agente.current(idx)
                    break

    def _limpiar(self) -> None:
        self._registro_id = None
        for key in ("nombres", "telefono", "correo", "zona", "origen"):
            self._vars[key].set("")
        self._vars["presupuesto"].set("0.00")
        self._cmb_agente.current(0)

    def _guardar(self) -> None:
        nombres = self._vars["nombres"].get().strip()
        if not nombres:
            messagebox.showwarning("Atención", "El nombre del cliente es obligatorio.")
            return
        idx_ag = self._cmb_agente.current()
        cod_emp = int(self._agentes[idx_ag - 1]["codigo"]) if idx_ag > 0 else None

        datos = {
            "nombres": nombres,
            "telefono": self._vars["telefono"].get().strip(),
            "correo": self._vars["correo"].get().strip(),
            "presupuesto_aproximado": to_decimal(self._vars["presupuesto"].get()),
            "zona_interes": self._vars["zona"].get().strip(),
            "tipo_propiedad_buscada": self._vars["tipo"].get().strip(),
            "urgencia_busqueda": self._vars["urgencia"].get(),
            "origen_contacto": self._vars["origen"].get().strip(),
            "codigo_empleado": cod_emp,
        }
        try:
            self._controller.guardar_cliente(self._registro_id, datos)
            messagebox.showinfo("Guardado", "Cliente guardado correctamente.")
            self._limpiar()
            self.cargar()
        except (DatabaseError, ValueError) as exc:
            messagebox.showerror("Error", str(exc))

    def _eliminar(self) -> None:
        if self._registro_id is None:
            messagebox.showinfo("Selección", "Seleccione un cliente de la tabla.")
            return
        if not messagebox.askyesno("Confirmar", "¿Eliminar el cliente seleccionado?"):
            return
        try:
            self._controller.eliminar_cliente(self._registro_id)
            self._limpiar()
            self.cargar()
        except DatabaseError as exc:
            messagebox.showerror("Error", str(exc))


class AgentesView(ttk.Frame):
    """Gestión CRUD de agentes inmobiliarios (solo Administrador)."""

    def __init__(self, parent: tk.Widget, controller: GestionController) -> None:
        super().__init__(parent)
        self._controller = controller
        self._registro_id: int | None = None
        self._construir_ui()
        self.cargar()

    def _construir_ui(self) -> None:
        self.columnconfigure(0, weight=1)
        self.rowconfigure(2, weight=1)

        top = ttk.Frame(self)
        top.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        ttk.Label(top, text="Gestión de Agentes Inmobiliarios", style="Title.TLabel").pack(side="left")

        busq = ttk.Frame(top)
        busq.pack(side="right")
        self._var_buscar = tk.StringVar()
        ttk.Entry(busq, textvariable=self._var_buscar, width=28).pack(side="left", padx=4)
        ttk.Button(busq, text="Buscar", style="Primary.TButton", command=self.cargar).pack(
            side="left", padx=2
        )

        form = ttk.LabelFrame(self, text="Datos del Agente", style="Card.TLabelframe", padding=10)
        form.grid(row=1, column=0, sticky="ew", pady=(0, 8))
        for c in (1, 3, 5):
            form.columnconfigure(c, weight=1)

        self._vars = {
            "nombres": tk.StringVar(),
            "apellidos": tk.StringVar(),
            "documento": tk.StringVar(),
            "telefono": tk.StringVar(),
            "correo": tk.StringVar(),
            "licencia": tk.StringVar(),
            "especializacion": tk.StringVar(),
            "comision": tk.StringVar(value="3.50"),
            "evaluacion": tk.StringVar(value="9.00"),
        }

        campos = [
            ("Nombres*:", "nombres", 0, 0),
            ("Apellidos*:", "apellidos", 0, 2),
            ("Documento*:", "documento", 0, 4),
            ("Teléfono:", "telefono", 1, 0),
            ("Correo:", "correo", 1, 2),
            ("Licencia:", "licencia", 1, 4),
            ("Especialización:", "especializacion", 2, 0),
            ("Comisión (%):", "comision", 2, 2),
            ("Evaluación:", "evaluacion", 2, 4),
        ]
        for etiqueta, key, r, c in campos:
            ttk.Label(form, text=etiqueta, style="Card.TLabel").grid(
                row=r, column=c, sticky="w", padx=4, pady=3
            )
            ttk.Entry(form, textvariable=self._vars[key]).grid(
                row=r, column=c + 1, sticky="ew", padx=4, pady=3
            )

        btns = ttk.Frame(form, style="Card.TFrame")
        btns.grid(row=3, column=0, columnspan=6, sticky="e", pady=(6, 0))
        ttk.Button(btns, text="Nuevo / Limpiar", command=self._limpiar).pack(side="left", padx=4)
        ttk.Button(btns, text="Guardar", style="Success.TButton", command=self._guardar).pack(
            side="left", padx=4
        )
        ttk.Button(btns, text="Eliminar", style="Danger.TButton", command=self._eliminar).pack(
            side="left", padx=4
        )

        self._tree = crear_treeview(
            self,
            columnas=("id", "nombres", "apellidos", "doc", "licencia", "esp", "comision"),
            encabezados=("ID", "Nombres", "Apellidos", "Documento", "Licencia", "Especialización", "Comisión %"),
            anchos=(50, 140, 140, 110, 115, 190, 95),
            alineaciones=("center", "w", "w", "center", "center", "w", "e"),
            height=10,
        )
        self._tree._contenedor_frame.grid(row=2, column=0, sticky="nsew")  # type: ignore[attr-defined]
        self._tree.bind("<<TreeviewSelect>>", self._al_seleccionar)

    def cargar(self) -> None:
        try:
            filas = self._controller.listar_agentes(self._var_buscar.get())
        except DatabaseError as exc:
            messagebox.showerror("Error", str(exc))
            return

        for item in self._tree.get_children():
            self._tree.delete(item)
        for a in filas:
            self._tree.insert(
                "",
                "end",
                iid=str(a["codigo_empleado"]),
                values=(
                    a["codigo_empleado"],
                    a["nombres"],
                    a["apellidos"],
                    a["documento_identidad"],
                    a.get("licencia_profesional") or "",
                    a.get("especializacion") or "",
                    a.get("comision_pactada") or "0.00",
                ),
            )
        self._filas_cache = {int(a["codigo_empleado"]): a for a in filas}

    def _al_seleccionar(self, _event=None) -> None:
        sel = self._tree.selection()
        if not sel:
            return
        aid = int(sel[0])
        a = self._filas_cache.get(aid)
        if not a:
            return
        self._registro_id = aid
        self._vars["nombres"].set(a["nombres"])
        self._vars["apellidos"].set(a["apellidos"])
        self._vars["documento"].set(a["documento_identidad"])
        self._vars["telefono"].set(a.get("telefono") or "")
        self._vars["correo"].set(a.get("correo") or "")
        self._vars["licencia"].set(a.get("licencia_profesional") or "")
        self._vars["especializacion"].set(a.get("especializacion") or "")
        self._vars["comision"].set(str(a.get("comision_pactada") or "0.00"))
        self._vars["evaluacion"].set(str(a.get("evaluacion_desempeno") or "0.00"))

    def _limpiar(self) -> None:
        self._registro_id = None
        for key in ("nombres", "apellidos", "documento", "telefono", "correo", "licencia", "especializacion"):
            self._vars[key].set("")

    def _guardar(self) -> None:
        if (
            not self._vars["nombres"].get().strip()
            or not self._vars["apellidos"].get().strip()
            or not self._vars["documento"].get().strip()
        ):
            messagebox.showwarning("Atención", "Nombres, apellidos y documento son obligatorios.")
            return
        datos = {
            "nombres": self._vars["nombres"].get().strip(),
            "apellidos": self._vars["apellidos"].get().strip(),
            "documento_identidad": self._vars["documento"].get().strip(),
            "telefono": self._vars["telefono"].get().strip(),
            "correo": self._vars["correo"].get().strip(),
            "licencia_profesional": self._vars["licencia"].get().strip(),
            "especializacion": self._vars["especializacion"].get().strip(),
            "comision_pactada": to_decimal(self._vars["comision"].get()),
            "evaluacion_desempeno": to_decimal(self._vars["evaluacion"].get()),
        }
        try:
            self._controller.guardar_agente(self._registro_id, datos)
            messagebox.showinfo("Guardado", "Agente guardado correctamente.")
            self._limpiar()
            self.cargar()
        except DatabaseError as exc:
            messagebox.showerror("Error", str(exc))

    def _eliminar(self) -> None:
        if self._registro_id is None:
            messagebox.showinfo("Selección", "Seleccione un agente de la tabla.")
            return
        if not messagebox.askyesno("Confirmar", "¿Eliminar el agente seleccionado?"):
            return
        try:
            self._controller.eliminar_agente(self._registro_id)
            self._limpiar()
            self.cargar()
        except DatabaseError as exc:
            messagebox.showerror("Error", str(exc))


class AdminSeguridadView(ttk.Frame):
    """Administración de Usuarios/Roles (PBKDF2), Conceptos de Venta y Auditoría."""

    def __init__(self, parent: tk.Widget, controller: GestionController) -> None:
        super().__init__(parent)
        self._controller = controller
        self._usuario_sel: int | None = None
        self._concepto_sel: int | None = None
        self._construir_ui()
        self.cargar_todo()

    def _construir_ui(self) -> None:
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)

        ttk.Label(
            self,
            text="Administración de Usuarios, Catálogo de Precios y Auditoría",
            style="Title.TLabel",
        ).grid(row=0, column=0, sticky="w", pady=(0, 8))

        notebook = ttk.Notebook(self)
        notebook.grid(row=1, column=0, sticky="nsew")

        # Tab 1: Usuarios y Roles
        tab_usr = ttk.Frame(notebook, padding=10)
        tab_usr.columnconfigure(0, weight=1)
        tab_usr.rowconfigure(1, weight=1)
        notebook.add(tab_usr, text="Usuarios y Roles")

        form_u = ttk.LabelFrame(
            tab_usr, text="Crear / Editar Usuario (PBKDF2-HMAC-SHA256)", style="Card.TLabelframe", padding=10
        )
        form_u.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        for c in (1, 3, 5):
            form_u.columnconfigure(c, weight=1)

        self._var_u_nombre = tk.StringVar()
        self._var_u_pass = tk.StringVar()
        self._var_u_rol = tk.StringVar(value="OPERADOR")
        self._var_u_activo = tk.BooleanVar(value=True)

        ttk.Label(form_u, text="Usuario:", style="Card.TLabel").grid(row=0, column=0, sticky="w", padx=4)
        ttk.Entry(form_u, textvariable=self._var_u_nombre).grid(row=0, column=1, sticky="ew", padx=4)

        ttk.Label(form_u, text="Contraseña:", style="Card.TLabel").grid(row=0, column=2, sticky="w", padx=4)
        ttk.Entry(form_u, textvariable=self._var_u_pass, show="•").grid(
            row=0, column=3, sticky="ew", padx=4
        )

        ttk.Label(form_u, text="Rol:", style="Card.TLabel").grid(row=0, column=4, sticky="w", padx=4)
        ttk.Combobox(
            form_u,
            textvariable=self._var_u_rol,
            state="readonly",
            values=["ADMINISTRADOR", "OPERADOR"],
        ).grid(row=0, column=5, sticky="ew", padx=4)

        ttk.Checkbutton(form_u, text="Usuario Activo", variable=self._var_u_activo).grid(
            row=1, column=0, columnspan=2, sticky="w", padx=4, pady=(6, 0)
        )

        btns_u = ttk.Frame(form_u, style="Card.TFrame")
        btns_u.grid(row=1, column=2, columnspan=4, sticky="e", pady=(6, 0))
        ttk.Button(btns_u, text="Crear Usuario", style="Success.TButton", command=self._crear_usuario).pack(
            side="left", padx=4
        )
        ttk.Button(btns_u, text="Actualizar Rol/Estado", style="Primary.TButton", command=self._actualizar_usuario).pack(
            side="left", padx=4
        )
        ttk.Button(btns_u, text="Cambiar Contraseña", style="Accent.TButton", command=self._cambiar_pass).pack(
            side="left", padx=4
        )

        self._tree_usr = crear_treeview(
            tab_usr,
            columnas=("id", "nombre", "rol", "activo", "creado"),
            encabezados=("ID", "Usuario", "Rol", "Estado", "Creado en"),
            anchos=(60, 180, 150, 110, 190),
            alineaciones=("center", "w", "center", "center", "center"),
            height=9,
        )
        self._tree_usr._contenedor_frame.grid(row=1, column=0, sticky="nsew")  # type: ignore[attr-defined]
        self._tree_usr.bind("<<TreeviewSelect>>", self._al_sel_usuario)

        # Tab 2: Conceptos de Venta
        tab_con = ttk.Frame(notebook, padding=10)
        tab_con.columnconfigure(0, weight=1)
        tab_con.rowconfigure(1, weight=1)
        notebook.add(tab_con, text="Catálogo Conceptos de Venta")

        form_c = ttk.LabelFrame(
            tab_con, text="Conceptos y Precios Unitarios en Base de Datos", style="Card.TLabelframe", padding=10
        )
        form_c.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        form_c.columnconfigure(1, weight=1)

        self._var_c_nombre = tk.StringVar()
        self._var_c_precio = tk.StringVar(value="0.00")
        self._var_c_activo = tk.BooleanVar(value=True)

        ttk.Label(form_c, text="Concepto:", style="Card.TLabel").grid(row=0, column=0, sticky="w", padx=4)
        ttk.Entry(form_c, textvariable=self._var_c_nombre).grid(row=0, column=1, sticky="ew", padx=4)
        ttk.Label(form_c, text="Valor Unitario ($):", style="Card.TLabel").grid(row=0, column=2, sticky="w", padx=4)
        ttk.Entry(form_c, textvariable=self._var_c_precio, width=14).grid(row=0, column=3, padx=4)
        ttk.Checkbutton(form_c, text="Activo", variable=self._var_c_activo).grid(row=0, column=4, padx=6)
        ttk.Button(form_c, text="Nuevo", command=self._limpiar_concepto).grid(row=0, column=5, padx=4)
        ttk.Button(form_c, text="Guardar", style="Success.TButton", command=self._guardar_concepto).grid(
            row=0, column=6, padx=4
        )

        self._tree_con = crear_treeview(
            tab_con,
            columnas=("id", "concepto", "valor", "activo"),
            encabezados=("ID", "Concepto", "Valor Unitario", "Estado"),
            anchos=(70, 380, 150, 110),
            alineaciones=("center", "w", "e", "center"),
            height=9,
        )
        self._tree_con._contenedor_frame.grid(row=1, column=0, sticky="nsew")  # type: ignore[attr-defined]
        self._tree_con.bind("<<TreeviewSelect>>", self._al_sel_concepto)

        # Tab 3: Auditoría
        tab_aud = ttk.Frame(notebook, padding=10)
        tab_aud.columnconfigure(0, weight=1)
        tab_aud.rowconfigure(1, weight=1)
        notebook.add(tab_aud, text="Auditoría del Sistema")

        ttk.Button(
            tab_aud, text="Actualizar Auditoría", style="Accent.TButton", command=self.cargar_auditoria
        ).grid(row=0, column=0, sticky="e", pady=(0, 6))

        self._tree_aud = crear_treeview(
            tab_aud,
            columnas=("id", "fecha", "usuario", "rol", "accion", "tabla", "reg", "detalle"),
            encabezados=("ID", "Fecha", "Usuario", "Rol", "Acción", "Tabla", "Reg. ID", "Detalle"),
            anchos=(55, 140, 100, 115, 85, 85, 65, 330),
            alineaciones=("center", "center", "w", "center", "center", "center", "center", "w"),
            height=11,
        )
        self._tree_aud._contenedor_frame.grid(row=1, column=0, sticky="nsew")  # type: ignore[attr-defined]

    def cargar_todo(self) -> None:
        self.cargar_usuarios()
        self.cargar_conceptos()
        self.cargar_auditoria()

    def cargar_usuarios(self) -> None:
        try:
            usuarios = self._controller.listar_usuarios()
        except DatabaseError as exc:
            messagebox.showerror("Error", str(exc))
            return
        for item in self._tree_usr.get_children():
            self._tree_usr.delete(item)
        for u in usuarios:
            self._tree_usr.insert(
                "",
                "end",
                iid=str(u["codigo_usuario"]),
                values=(
                    u["codigo_usuario"],
                    u["nombre_usuario"],
                    u["rol"],
                    "Activo" if int(u["activo"]) == 1 else "Inactivo",
                    formato_fecha(u.get("creado_en")),
                ),
            )
        self._usuarios_cache = {int(u["codigo_usuario"]): u for u in usuarios}

    def _al_sel_usuario(self, _event=None) -> None:
        sel = self._tree_usr.selection()
        if not sel:
            return
        uid = int(sel[0])
        u = self._usuarios_cache.get(uid)
        if not u:
            return
        self._usuario_sel = uid
        self._var_u_nombre.set(u["nombre_usuario"])
        self._var_u_rol.set(u["rol"])
        self._var_u_activo.set(int(u["activo"]) == 1)

    def _crear_usuario(self) -> None:
        try:
            self._controller.crear_usuario(
                self._var_u_nombre.get(), self._var_u_pass.get(), self._var_u_rol.get()
            )
            messagebox.showinfo("Usuario creado", "Usuario registrado con contraseña cifrada PBKDF2.")
            self._var_u_pass.set("")
            self.cargar_todo()
        except (ValueError, DatabaseError) as exc:
            messagebox.showerror("Error", str(exc))

    def _actualizar_usuario(self) -> None:
        if self._usuario_sel is None:
            messagebox.showinfo("Selección", "Seleccione un usuario de la tabla.")
            return
        try:
            self._controller.actualizar_usuario(
                self._usuario_sel, self._var_u_rol.get(), self._var_u_activo.get()
            )
            messagebox.showinfo("Actualizado", "Rol/estado actualizado correctamente.")
            self.cargar_todo()
        except (ValueError, DatabaseError) as exc:
            messagebox.showerror("Error", str(exc))

    def _cambiar_pass(self) -> None:
        if self._usuario_sel is None:
            messagebox.showinfo("Selección", "Seleccione un usuario de la tabla.")
            return
        try:
            self._controller.cambiar_password_usuario(self._usuario_sel, self._var_u_pass.get())
            messagebox.showinfo("Contraseña actualizada", "Nueva contraseña cifrada con sal aleatoria.")
            self._var_u_pass.set("")
            self.cargar_auditoria()
        except (ValueError, DatabaseError) as exc:
            messagebox.showerror("Error", str(exc))

    def cargar_conceptos(self) -> None:
        try:
            conceptos = self._controller.listar_conceptos()
        except DatabaseError as exc:
            messagebox.showerror("Error", str(exc))
            return
        for item in self._tree_con.get_children():
            self._tree_con.delete(item)
        for c in conceptos:
            self._tree_con.insert(
                "",
                "end",
                iid=str(c["codigo_concepto"]),
                values=(
                    c["codigo_concepto"],
                    c["concepto"],
                    formato_moneda(c["valor_unitario"]),
                    "Activo" if int(c["activo"]) == 1 else "Inactivo",
                ),
            )
        self._conceptos_cache = {int(c["codigo_concepto"]): c for c in conceptos}

    def _al_sel_concepto(self, _event=None) -> None:
        sel = self._tree_con.selection()
        if not sel:
            return
        cid = int(sel[0])
        c = self._conceptos_cache.get(cid)
        if not c:
            return
        self._concepto_sel = cid
        self._var_c_nombre.set(c["concepto"])
        self._var_c_precio.set(str(c["valor_unitario"]))
        self._var_c_activo.set(int(c["activo"]) == 1)

    def _limpiar_concepto(self) -> None:
        self._concepto_sel = None
        self._var_c_nombre.set("")
        self._var_c_precio.set("0.00")
        self._var_c_activo.set(True)

    def _guardar_concepto(self) -> None:
        nombre = self._var_c_nombre.get().strip()
        if not nombre:
            messagebox.showwarning("Atención", "El nombre del concepto es obligatorio.")
            return
        precio = to_decimal(self._var_c_precio.get())
        try:
            self._controller.guardar_concepto(
                self._concepto_sel, nombre, precio, self._var_c_activo.get()
            )
            messagebox.showinfo("Guardado", "Concepto guardado correctamente.")
            self._limpiar_concepto()
            self.cargar_conceptos()
        except DatabaseError as exc:
            messagebox.showerror("Error", str(exc))

    def cargar_auditoria(self) -> None:
        try:
            filas = self._controller.listar_auditoria(150)
        except DatabaseError as exc:
            messagebox.showerror("Error", str(exc))
            return
        for item in self._tree_aud.get_children():
            self._tree_aud.delete(item)
        for a in filas:
            self._tree_aud.insert(
                "",
                "end",
                values=(
                    a["codigo_auditoria"],
                    formato_fecha(a["fecha"]),
                    a["nombre_usuario"],
                    a["rol"],
                    a["accion"],
                    a["tabla_afectada"],
                    a["registro_id"],
                    a.get("detalle") or "",
                ),
            )
