"""Vista de operación maestro-detalle transaccional de Venta Inmobiliaria."""

from __future__ import annotations

import tkinter as tk
from datetime import date, timedelta
from decimal import Decimal
from tkinter import filedialog, messagebox, ttk
from typing import Any

from controllers.venta_controller import VentaController
from database.conexion import DatabaseError
from models.venta_model import DetalleLinea
from utils.formato import formato_moneda, parsear_fecha, to_decimal
from views.estilos import CARD, MUTED, NAVY, crear_treeview


class VentaMaestroDetalleView(ttk.Frame):
    """Pantalla para registrar ventas inmobiliarias en una transacción atómica."""

    def __init__(self, parent: tk.Widget, controller: VentaController) -> None:
        super().__init__(parent)
        self._controller = controller
        self._propiedades: list[dict[str, Any]] = []
        self._conceptos: list[dict[str, Any]] = []
        self._clientes: list[dict[str, Any]] = []
        self._lineas: list[DetalleLinea] = []
        self._propiedad_actual: dict[str, Any] | None = None

        self._construir_ui()
        self.cargar_datos()

    def _construir_ui(self) -> None:
        self.columnconfigure(0, weight=1)
        self.rowconfigure(2, weight=1)

        # Cabecera título
        top = ttk.Frame(self)
        top.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        ttk.Label(
            top,
            text="Nueva Operación de Venta (Maestro - Detalle Transaccional)",
            style="Title.TLabel",
        ).pack(side="left")

        self._var_incluir_todas = tk.BooleanVar(value=False)
        ttk.Checkbutton(
            top,
            text="Modo prueba: incluir propiedades vendidas/alquiler (para demostrar ROLLBACK)",
            variable=self._var_incluir_todas,
            command=self.cargar_datos,
        ).pack(side="right")

        # 1. Marco Maestro (Encabezado de Venta)
        marco_maestro = ttk.LabelFrame(
            self, text="1. Encabezado de la Operación (Maestro)", style="Card.TLabelframe", padding=12
        )
        marco_maestro.grid(row=1, column=0, sticky="ew", pady=(0, 10))
        for col in (1, 3, 5):
            marco_maestro.columnconfigure(col, weight=1)

        # Fila 0: Propiedad, Vendedor (auto), Comprador
        ttk.Label(marco_maestro, text="Propiedad*:", style="Card.TLabel").grid(
            row=0, column=0, sticky="w", padx=4, pady=4
        )
        self._var_propiedad = tk.StringVar()
        self._cmb_propiedad = ttk.Combobox(
            marco_maestro, textvariable=self._var_propiedad, state="readonly", width=36
        )
        self._cmb_propiedad.grid(row=0, column=1, sticky="ew", padx=4, pady=4)
        self._cmb_propiedad.bind("<<ComboboxSelected>>", self._al_seleccionar_propiedad)

        ttk.Label(marco_maestro, text="Vendedor (Propietario):", style="Card.TLabel").grid(
            row=0, column=2, sticky="w", padx=4, pady=4
        )
        self._var_vendedor = tk.StringVar()
        ttk.Entry(
            marco_maestro, textvariable=self._var_vendedor, state="readonly"
        ).grid(row=0, column=3, sticky="ew", padx=4, pady=4)

        ttk.Label(marco_maestro, text="Comprador (Cliente)*:", style="Card.TLabel").grid(
            row=0, column=4, sticky="w", padx=4, pady=4
        )
        self._var_comprador = tk.StringVar()
        self._cmb_comprador = ttk.Combobox(
            marco_maestro, textvariable=self._var_comprador, state="readonly"
        )
        self._cmb_comprador.grid(row=0, column=5, sticky="ew", padx=4, pady=4)

        # Fila 1: Fecha, Forma de pago, Estado
        ttk.Label(marco_maestro, text="Fecha (YYYY-MM-DD)*:", style="Card.TLabel").grid(
            row=1, column=0, sticky="w", padx=4, pady=4
        )
        self._var_fecha = tk.StringVar(value=date.today().strftime("%Y-%m-%d"))
        ttk.Entry(marco_maestro, textvariable=self._var_fecha).grid(
            row=1, column=1, sticky="ew", padx=4, pady=4
        )

        ttk.Label(marco_maestro, text="Forma de Pago*:", style="Card.TLabel").grid(
            row=1, column=2, sticky="w", padx=4, pady=4
        )
        self._var_forma_pago = tk.StringVar(value="Contado")
        ttk.Combobox(
            marco_maestro,
            textvariable=self._var_forma_pago,
            state="readonly",
            values=[
                "Contado",
                "Crédito Bancario",
                "Financiado - 50% contado, 50% en cuotas",
                "Transferencia Bancaria",
            ],
        ).grid(row=1, column=3, sticky="ew", padx=4, pady=4)

        ttk.Label(marco_maestro, text="Estado Operación:", style="Card.TLabel").grid(
            row=1, column=4, sticky="w", padx=4, pady=4
        )
        self._var_estado = tk.StringVar(value="Completada")
        ttk.Combobox(
            marco_maestro,
            textvariable=self._var_estado,
            state="readonly",
            values=["Completada", "En proceso", "Pendiente de firma"],
        ).grid(row=1, column=5, sticky="ew", padx=4, pady=4)

        # Fila 2: Reserva, Est. Escrituración, Comisión
        ttk.Label(marco_maestro, text="Reserva Recibida ($):", style="Card.TLabel").grid(
            row=2, column=0, sticky="w", padx=4, pady=4
        )
        self._var_reserva = tk.StringVar(value="0.00")
        ttk.Entry(marco_maestro, textvariable=self._var_reserva).grid(
            row=2, column=1, sticky="ew", padx=4, pady=4
        )

        ttk.Label(marco_maestro, text="Est. Escrituración:", style="Card.TLabel").grid(
            row=2, column=2, sticky="w", padx=4, pady=4
        )
        self._var_fecha_esc = tk.StringVar(
            value=(date.today() + timedelta(days=30)).strftime("%Y-%m-%d")
        )
        ttk.Entry(marco_maestro, textvariable=self._var_fecha_esc).grid(
            row=2, column=3, sticky="ew", padx=4, pady=4
        )

        ttk.Label(marco_maestro, text="Comisión Propiedad (BD):", style="Card.TLabel").grid(
            row=2, column=4, sticky="w", padx=4, pady=4
        )
        self._var_comision = tk.StringVar(value="$0.00")
        ttk.Entry(
            marco_maestro, textvariable=self._var_comision, state="readonly"
        ).grid(row=2, column=5, sticky="ew", padx=4, pady=4)

        # Fila 3: Condiciones especiales
        ttk.Label(marco_maestro, text="Condiciones Especiales:", style="Card.TLabel").grid(
            row=3, column=0, sticky="w", padx=4, pady=4
        )
        self._var_condiciones = tk.StringVar()
        ttk.Entry(marco_maestro, textvariable=self._var_condiciones).grid(
            row=3, column=1, columnspan=5, sticky="ew", padx=4, pady=4
        )

        # 2. Marco Detalle
        marco_detalle = ttk.LabelFrame(
            self,
            text="2. Detalle de Conceptos (Valores unitarios obtenidos de la Base de Datos)",
            style="Card.TLabelframe",
            padding=12,
        )
        marco_detalle.grid(row=2, column=0, sticky="nsew")
        marco_detalle.columnconfigure(0, weight=1)
        marco_detalle.rowconfigure(1, weight=1)

        # Barra de agregación de ítems
        barra = ttk.Frame(marco_detalle, style="Card.TFrame")
        barra.grid(row=0, column=0, sticky="ew", pady=(0, 8))

        ttk.Button(
            barra,
            text="+ Agregar Inmueble",
            style="Accent.TButton",
            command=self._agregar_linea_propiedad,
        ).pack(side="left", padx=(0, 12))

        ttk.Label(barra, text="Concepto Adicional:", style="Card.TLabel").pack(
            side="left", padx=(0, 4)
        )
        self._var_concepto = tk.StringVar()
        self._cmb_concepto = ttk.Combobox(
            barra, textvariable=self._var_concepto, state="readonly", width=26
        )
        self._cmb_concepto.pack(side="left", padx=(0, 8))
        self._cmb_concepto.bind("<<ComboboxSelected>>", self._al_seleccionar_concepto)

        ttk.Label(barra, text="Valor Unit. (BD):", style="Card.TLabel").pack(
            side="left", padx=(0, 4)
        )
        self._var_valor_concepto = tk.StringVar(value="$0.00")
        ttk.Entry(
            barra,
            textvariable=self._var_valor_concepto,
            state="readonly",
            width=12,
        ).pack(side="left", padx=(0, 8))

        ttk.Label(barra, text="Cant.:", style="Card.TLabel").pack(
            side="left", padx=(0, 4)
        )
        self._var_cantidad = tk.StringVar(value="1")
        ttk.Spinbox(
            barra, from_=1, to=100, textvariable=self._var_cantidad, width=5
        ).pack(side="left", padx=(0, 8))

        ttk.Button(
            barra,
            text="+ Agregar Concepto",
            style="Accent.TButton",
            command=self._agregar_linea_concepto,
        ).pack(side="left", padx=(0, 8))

        ttk.Button(
            barra,
            text="- Quitar Línea",
            style="Danger.TButton",
            command=self._quitar_linea,
        ).pack(side="right")

        # Tabla de líneas
        self._tree = crear_treeview(
            marco_detalle,
            columnas=("tipo", "codigo", "concepto", "cantidad", "valor_unit", "subtotal"),
            encabezados=("Tipo", "Cód.", "Concepto / Ítem", "Cant.", "Valor Unitario (BD)", "Subtotal"),
            anchos=(100, 60, 380, 70, 140, 140),
            alineaciones=("center", "center", "w", "center", "e", "e"),
            height=7,
        )
        self._tree._contenedor_frame.grid(row=1, column=0, sticky="nsew")  # type: ignore[attr-defined]

        # Pie: Totales del Modelo + Botón Guardar
        pie = ttk.Frame(marco_detalle, style="Card.TFrame")
        pie.grid(row=2, column=0, sticky="ew", pady=(10, 0))

        panel_btns = ttk.Frame(pie, style="Card.TFrame")
        panel_btns.pack(side="left", anchor="s")

        ttk.Button(
            panel_btns,
            text="Guardar Venta (Transacción Atómica)",
            style="Success.TButton",
            command=self._guardar_venta,
        ).pack(side="left", padx=(0, 8))

        ttk.Button(
            panel_btns,
            text="Limpiar Formulario",
            command=self._limpiar_formulario,
        ).pack(side="left")

        panel_totales = ttk.Frame(pie, style="Card.TFrame")
        panel_totales.pack(side="right")

        self._lbl_subtotal = ttk.Label(
            panel_totales, text="Subtotal: $0.00", style="Card.TLabel"
        )
        self._lbl_subtotal.grid(row=0, column=0, sticky="e", padx=8)

        self._lbl_impuestos = ttk.Label(
            panel_totales, text="Impuestos (Exento): $0.00", style="Muted.TLabel"
        )
        self._lbl_impuestos.grid(row=1, column=0, sticky="e", padx=8)

        self._lbl_total = ttk.Label(
            panel_totales, text="TOTAL OPERACIÓN: $0.00", style="Total.TLabel"
        )
        self._lbl_total.grid(row=2, column=0, sticky="e", padx=8, pady=(4, 0))

    def cargar_datos(self) -> None:
        """Recarga propiedades, conceptos y clientes desde la base de datos."""
        try:
            datos = self._controller.cargar_catalogos_venta(
                incluir_no_disponibles=self._var_incluir_todas.get()
            )
        except DatabaseError as exc:
            messagebox.showerror("Error", f"No se pudieron cargar los catálogos:\n{exc}")
            return

        self._propiedades = datos["propiedades"]
        self._conceptos = datos["conceptos"]
        self._clientes = datos["clientes"]

        opciones_prop = []
        for p in self._propiedades:
            etiqueta_estado = ""
            if int(p.get("vendida", 0)) == 1:
                etiqueta_estado = " [VENDIDA]"
            elif p.get("disponibilidad") == "ALQUILER":
                etiqueta_estado = " [SOLO ALQUILER]"
            opciones_prop.append(
                f"#{p['codigo_propiedad']} - {p['direccion_completa']} "
                f"({formato_moneda(p['precio_solicitado'])}){etiqueta_estado}"
            )
        self._cmb_propiedad["values"] = opciones_prop
        if opciones_prop:
            self._cmb_propiedad.current(0)
            self._al_seleccionar_propiedad()
        else:
            self._propiedad_actual = None
            self._var_propiedad.set("")
            self._var_vendedor.set("")
            self._var_comision.set("$0.00")

        self._cmb_concepto["values"] = [
            f"#{c['codigo_concepto']} - {c['concepto']}" for c in self._conceptos
        ]
        if self._conceptos:
            self._cmb_concepto.current(0)
            self._al_seleccionar_concepto()

        self._cmb_comprador["values"] = [
            f"#{c['codigo']} - {c['nombre']}" for c in self._clientes
        ]
        if self._clientes:
            self._cmb_comprador.current(0)

    def _al_seleccionar_propiedad(self, _event=None) -> None:
        idx = self._cmb_propiedad.current()
        if idx < 0 or idx >= len(self._propiedades):
            return
        prop = self._propiedades[idx]
        self._propiedad_actual = prop
        self._var_vendedor.set(str(prop["propietario"]))
        self._var_comision.set(formato_moneda(prop["comision_aplicable"]))

        # Reemplaza automáticamente la línea de inmueble anterior por la nueva propiedad
        self._lineas = [ln for ln in self._lineas if ln.tipo_item != "PROPIEDAD"]
        self._lineas.insert(
            0,
            DetalleLinea(
                tipo_item="PROPIEDAD",
                codigo_item=int(prop["codigo_propiedad"]),
                concepto=f"Inmueble: {prop['direccion_completa']}",
                cantidad=1,
                valor_unitario=to_decimal(prop["precio_solicitado"]),
            ),
        )
        self._refrescar_tabla_y_totales()

    def _al_seleccionar_concepto(self, _event=None) -> None:
        idx = self._cmb_concepto.current()
        if idx < 0 or idx >= len(self._conceptos):
            self._var_valor_concepto.set("$0.00")
            return
        conc = self._conceptos[idx]
        self._var_valor_concepto.set(formato_moneda(conc["valor_unitario"]))

    def _agregar_linea_propiedad(self) -> None:
        if not self._propiedad_actual:
            messagebox.showwarning("Atención", "Seleccione primero una propiedad.")
            return
        if any(ln.tipo_item == "PROPIEDAD" for ln in self._lineas):
            messagebox.showinfo(
                "Inmueble ya incluido",
                "La propiedad seleccionada ya figura en el detalle de la venta.",
            )
            return
        prop = self._propiedad_actual
        self._lineas.insert(
            0,
            DetalleLinea(
                tipo_item="PROPIEDAD",
                codigo_item=int(prop["codigo_propiedad"]),
                concepto=f"Inmueble: {prop['direccion_completa']}",
                cantidad=1,
                valor_unitario=to_decimal(prop["precio_solicitado"]),
            ),
        )
        self._refrescar_tabla_y_totales()

    def _agregar_linea_concepto(self) -> None:
        idx = self._cmb_concepto.current()
        if idx < 0 or idx >= len(self._conceptos):
            messagebox.showwarning("Atención", "Seleccione un concepto del catálogo.")
            return
        try:
            cantidad = int(self._var_cantidad.get().strip())
            if cantidad <= 0:
                raise ValueError
        except ValueError:
            messagebox.showwarning("Cantidad inválida", "Ingrese una cantidad entera mayor a 0.")
            return

        conc = self._conceptos[idx]
        self._lineas.append(
            DetalleLinea(
                tipo_item="CONCEPTO",
                codigo_item=int(conc["codigo_concepto"]),
                concepto=str(conc["concepto"]),
                cantidad=cantidad,
                valor_unitario=to_decimal(conc["valor_unitario"]),
            )
        )
        self._refrescar_tabla_y_totales()

    def _quitar_linea(self) -> None:
        sel = self._tree.selection()
        if not sel:
            messagebox.showinfo("Selección", "Seleccione la línea que desea quitar.")
            return
        idx = self._tree.index(sel[0])
        if 0 <= idx < len(self._lineas):
            self._lineas.pop(idx)
            self._refrescar_tabla_y_totales()

    def _refrescar_tabla_y_totales(self) -> None:
        for item in self._tree.get_children():
            self._tree.delete(item)
        for ln in self._lineas:
            self._tree.insert(
                "",
                "end",
                values=(
                    ln.tipo_item,
                    ln.codigo_item,
                    ln.concepto,
                    ln.cantidad,
                    formato_moneda(ln.valor_unitario),
                    formato_moneda(ln.subtotal),
                ),
            )
        totales = self._controller.calcular_totales(self._lineas)
        self._lbl_subtotal.configure(text=f"Subtotal: {formato_moneda(totales.subtotal)}")
        self._lbl_impuestos.configure(
            text=f"Impuestos (Exento): {formato_moneda(totales.impuestos)}"
        )
        self._lbl_total.configure(text=f"TOTAL OPERACIÓN: {formato_moneda(totales.total)}")

    def _limpiar_formulario(self) -> None:
        self._lineas.clear()
        self._var_reserva.set("0.00")
        self._var_condiciones.set("")
        self._var_fecha.set(date.today().strftime("%Y-%m-%d"))
        self._refrescar_tabla_y_totales()
        self.cargar_datos()

    def _guardar_venta(self) -> None:
        if not self._propiedad_actual:
            messagebox.showwarning("Datos incompletos", "Debe seleccionar una propiedad.")
            return
        idx_cli = self._cmb_comprador.current()
        if idx_cli < 0 or idx_cli >= len(self._clientes):
            messagebox.showwarning("Datos incompletos", "Debe seleccionar un cliente comprador.")
            return
        if not self._lineas:
            messagebox.showwarning("Detalle vacío", "Agregue al menos una línea de detalle.")
            return

        try:
            fecha_op = parsear_fecha(self._var_fecha.get())
        except ValueError:
            messagebox.showwarning("Fecha inválida", "La fecha de venta debe tener formato YYYY-MM-DD.")
            return

        fecha_esc = None
        if self._var_fecha_esc.get().strip():
            try:
                fecha_esc = parsear_fecha(self._var_fecha_esc.get())
            except ValueError:
                messagebox.showwarning(
                    "Fecha inválida", "La fecha estimada de escrituración debe ser YYYY-MM-DD."
                )
                return

        try:
            reserva = Decimal(self._var_reserva.get().strip().replace(",", ""))
        except Exception:
            messagebox.showwarning("Reserva inválida", "Ingrese un monto numérico válido para la reserva.")
            return

        cliente = self._clientes[idx_cli]
        prop = self._propiedad_actual

        try:
            num_ref = self._controller.guardar_venta(
                fecha=fecha_op,
                forma_pago=self._var_forma_pago.get(),
                reserva_recibida=reserva,
                condiciones_especiales=self._var_condiciones.get().strip(),
                fecha_estimada_escrituracion=fecha_esc,
                comisiones_generadas=to_decimal(prop["comision_aplicable"]),
                estado_actual=self._var_estado.get(),
                codigo_propiedad=int(prop["codigo_propiedad"]),
                codigo_vendedor=int(prop["codigo_propietario"]),
                codigo_comprador=int(cliente["codigo"]),
                lineas=self._lineas,
            )
        except (ValueError, DatabaseError, PermissionError) as exc:
            messagebox.showerror(
                "Operación revertida (ROLLBACK)",
                f"No se guardó ningún registro.\n\nCausa reportada:\n{exc}",
            )
            return

        if messagebox.askyesno(
            "Venta registrada",
            f"Operación N° {num_ref:06d} registrada exitosamente de forma atómica.\n\n"
            "¿Desea exportar ahora el comprobante en PDF?",
        ):
            ruta = filedialog.asksaveasfilename(
                title="Guardar Comprobante PDF",
                defaultextension=".pdf",
                initialfile=f"Comprobante_Venta_{num_ref:06d}.pdf",
                filetypes=[("Documentos PDF", "*.pdf")],
            )
            if ruta:
                try:
                    self._controller.exportar_pdf_venta(num_ref, ruta)
                    messagebox.showinfo("PDF generado", f"Comprobante guardado en:\n{ruta}")
                except Exception as exc:
                    messagebox.showerror("Error al generar PDF", str(exc))

        self._limpiar_formulario()
