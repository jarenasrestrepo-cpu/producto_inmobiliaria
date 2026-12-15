"""Vista de consulta de operaciones por rango de fechas, detalle y exportación PDF/Excel."""

from __future__ import annotations

import tkinter as tk
from datetime import date
from tkinter import filedialog, messagebox, ttk
from typing import Any

from controllers.auth_controller import AuthController
from controllers.venta_controller import VentaController
from database.conexion import DatabaseError
from utils.formato import formato_fecha, formato_moneda, parsear_fecha
from views.estilos import crear_treeview


class ConsultaVentasView(ttk.Frame):
    """Listado de operaciones con filtro por rango de fechas, detalle y reportes."""

    def __init__(
        self,
        parent: tk.Widget,
        controller: VentaController,
        auth: AuthController,
    ) -> None:
        super().__init__(parent)
        self._controller = controller
        self._auth = auth
        self._ventas: list[dict[str, Any]] = []
        self._venta_seleccionada: int | None = None

        self._construir_ui()
        self.buscar_ventas()

    def _construir_ui(self) -> None:
        self.columnconfigure(0, weight=1)
        self.rowconfigure(2, weight=1)
        self.rowconfigure(3, weight=1)

        ttk.Label(
            self, text="Consulta de Operaciones de Venta y Reportes", style="Title.TLabel"
        ).grid(row=0, column=0, sticky="w", pady=(0, 8))

        # Barra de filtros y acciones
        filtros = ttk.LabelFrame(
            self, text="Filtro por Rango de Fechas y Exportación", style="Card.TLabelframe", padding=10
        )
        filtros.grid(row=1, column=0, sticky="ew", pady=(0, 8))

        ttk.Label(filtros, text="Desde (YYYY-MM-DD):", style="Card.TLabel").pack(
            side="left", padx=(0, 4)
        )
        self._var_desde = tk.StringVar(value="2025-01-01")
        ttk.Entry(filtros, textvariable=self._var_desde, width=12).pack(
            side="left", padx=(0, 10)
        )

        ttk.Label(filtros, text="Hasta (YYYY-MM-DD):", style="Card.TLabel").pack(
            side="left", padx=(0, 4)
        )
        self._var_hasta = tk.StringVar(value=date.today().strftime("%Y-%m-%d"))
        ttk.Entry(filtros, textvariable=self._var_hasta, width=12).pack(
            side="left", padx=(0, 10)
        )

        ttk.Button(
            filtros, text="Filtrar", style="Primary.TButton", command=self.buscar_ventas
        ).pack(side="left", padx=(0, 6))

        ttk.Button(
            filtros, text="Todas", command=self._mostrar_todas
        ).pack(side="left", padx=(0, 12))

        if self._auth.tiene_permiso("exportar_excel"):
            ttk.Button(
                filtros,
                text="Exportar Reporte Excel (.xlsx)",
                style="Success.TButton",
                command=self._exportar_excel,
            ).pack(side="right", padx=(6, 0))

        if self._auth.tiene_permiso("exportar_pdf"):
            ttk.Button(
                filtros,
                text="Exportar Comprobante PDF",
                style="Accent.TButton",
                command=self._exportar_pdf,
            ).pack(side="right", padx=(6, 0))

        if self._auth.tiene_permiso("anular_venta"):
            ttk.Button(
                filtros,
                text="Anular Venta",
                style="Danger.TButton",
                command=self._anular_venta,
            ).pack(side="right", padx=(6, 0))

        # Tabla maestra de ventas
        marco_maestro = ttk.LabelFrame(
            self, text="Operaciones Registradas (Maestro)", style="Card.TLabelframe", padding=8
        )
        marco_maestro.grid(row=2, column=0, sticky="nsew", pady=(0, 8))
        marco_maestro.columnconfigure(0, weight=1)
        marco_maestro.rowconfigure(0, weight=1)

        self._tree_ventas = crear_treeview(
            marco_maestro,
            columnas=(
                "ref",
                "fecha",
                "propiedad",
                "vendedor",
                "comprador",
                "forma_pago",
                "estado",
                "total",
            ),
            encabezados=(
                "N° Ref.",
                "Fecha",
                "Propiedad",
                "Vendedor",
                "Comprador",
                "Forma de Pago",
                "Estado",
                "Total Acordado",
            ),
            anchos=(75, 95, 220, 160, 150, 150, 115, 120),
            alineaciones=("center", "center", "w", "w", "w", "w", "center", "e"),
            height=8,
        )
        self._tree_ventas._contenedor_frame.grid(row=0, column=0, sticky="nsew")  # type: ignore[attr-defined]
        self._tree_ventas.bind("<<TreeviewSelect>>", self._al_seleccionar_venta)

        # Panel de detalle de operación seleccionada
        marco_detalle = ttk.LabelFrame(
            self,
            text="Detalle de la Operación Seleccionada",
            style="Card.TLabelframe",
            padding=8,
        )
        marco_detalle.grid(row=3, column=0, sticky="nsew")
        marco_detalle.columnconfigure(0, weight=1)
        marco_detalle.rowconfigure(1, weight=1)

        self._lbl_resumen = ttk.Label(
            marco_detalle,
            text="Seleccione una operación en la tabla superior para visualizar sus líneas de detalle.",
            style="Muted.TLabel",
        )
        self._lbl_resumen.grid(row=0, column=0, sticky="w", pady=(0, 6))

        self._tree_detalle = crear_treeview(
            marco_detalle,
            columnas=("codigo", "concepto", "cantidad", "valor_unit", "subtotal"),
            encabezados=("Cód.", "Concepto", "Cant.", "Valor Unitario", "Subtotal"),
            anchos=(70, 420, 75, 140, 140),
            alineaciones=("center", "w", "center", "e", "e"),
            height=5,
        )
        self._tree_detalle._contenedor_frame.grid(row=1, column=0, sticky="nsew")  # type: ignore[attr-defined]

        self._lbl_totales_det = ttk.Label(
            marco_detalle, text="", style="Total.TLabel"
        )
        self._lbl_totales_det.grid(row=2, column=0, sticky="e", pady=(6, 0))

    def _leer_rango(self) -> tuple[date | None, date | None]:
        desde_txt = self._var_desde.get().strip()
        hasta_txt = self._var_hasta.get().strip()
        fecha_desde = parsear_fecha(desde_txt) if desde_txt else None
        fecha_hasta = parsear_fecha(hasta_txt) if hasta_txt else None
        return fecha_desde, fecha_hasta

    def _mostrar_todas(self) -> None:
        self._var_desde.set("")
        self._var_hasta.set("")
        self.buscar_ventas()

    def buscar_ventas(self) -> None:
        try:
            f_desde, f_hasta = self._leer_rango()
            self._ventas = self._controller.consultar_ventas(f_desde, f_hasta)
        except ValueError as exc:
            messagebox.showwarning("Rango inválido", str(exc))
            return
        except DatabaseError as exc:
            messagebox.showerror("Error", str(exc))
            return

        for item in self._tree_ventas.get_children():
            self._tree_ventas.delete(item)
        for v in self._ventas:
            self._tree_ventas.insert(
                "",
                "end",
                iid=str(v["numero_referencia"]),
                values=(
                    f"{int(v['numero_referencia']):06d}",
                    formato_fecha(v["fecha"]),
                    v["propiedad"],
                    v["vendedor"],
                    v["comprador"],
                    v["forma_pago"],
                    v["estado_actual"],
                    formato_moneda(v["precio_final_acordado"]),
                ),
            )

        self._venta_seleccionada = None
        for item in self._tree_detalle.get_children():
            self._tree_detalle.delete(item)
        self._lbl_resumen.configure(
            text=f"Operaciones encontradas: {len(self._ventas)}. Seleccione una fila para ver el detalle."
        )
        self._lbl_totales_det.configure(text="")

    def _al_seleccionar_venta(self, _event=None) -> None:
        sel = self._tree_ventas.selection()
        if not sel:
            return
        num_ref = int(sel[0])
        self._venta_seleccionada = num_ref

        try:
            cab, detalles, totales = self._controller.obtener_detalle_venta(num_ref)
        except (ValueError, DatabaseError) as exc:
            messagebox.showerror("Error", str(exc))
            return

        self._lbl_resumen.configure(
            text=(
                f"Ref. #{num_ref:06d} | Fecha: {formato_fecha(cab['fecha'])} | "
                f"Estado: {cab['estado_actual']} | Reserva: {formato_moneda(cab['reserva_recibida'])} | "
                f"Comisión: {formato_moneda(cab['comisiones_generadas'])}"
            )
        )

        for item in self._tree_detalle.get_children():
            self._tree_detalle.delete(item)
        for d in detalles:
            self._tree_detalle.insert(
                "",
                "end",
                values=(
                    d["codigo_detalle"],
                    d["concepto"],
                    d["cantidad"],
                    formato_moneda(d["valor_unitario"]),
                    formato_moneda(d["subtotal"]),
                ),
            )

        self._lbl_totales_det.configure(
            text=(
                f"Subtotal: {formato_moneda(totales.subtotal)}   |   "
                f"Impuestos: {formato_moneda(totales.impuestos)}   |   "
                f"Total: {formato_moneda(totales.total)}"
            )
        )

    def _exportar_pdf(self) -> None:
        if self._venta_seleccionada is None:
            messagebox.showinfo("Selección requerida", "Seleccione una operación de la tabla.")
            return
        num_ref = self._venta_seleccionada
        ruta = filedialog.asksaveasfilename(
            title="Guardar Comprobante PDF",
            defaultextension=".pdf",
            initialfile=f"Comprobante_Venta_{num_ref:06d}.pdf",
            filetypes=[("Documentos PDF", "*.pdf")],
        )
        if not ruta:
            return
        try:
            self._controller.exportar_pdf_venta(num_ref, ruta)
            messagebox.showinfo("Exportación exitosa", f"PDF guardado en:\n{ruta}")
        except Exception as exc:
            messagebox.showerror("Error al exportar PDF", str(exc))

    def _exportar_excel(self) -> None:
        try:
            f_desde, f_hasta = self._leer_rango()
        except ValueError:
            messagebox.showwarning("Fechas inválidas", "Use formato YYYY-MM-DD en los filtros.")
            return

        ruta = filedialog.asksaveasfilename(
            title="Guardar Reporte Excel",
            defaultextension=".xlsx",
            initialfile=f"Reporte_Ventas_{date.today().strftime('%Y%m%d')}.xlsx",
            filetypes=[("Libro de Excel", "*.xlsx")],
        )
        if not ruta:
            return
        try:
            self._controller.exportar_excel_ventas(ruta, f_desde, f_hasta)
            messagebox.showinfo("Exportación exitosa", f"Reporte Excel guardado en:\n{ruta}")
        except Exception as exc:
            messagebox.showerror("Error al exportar Excel", str(exc))

    def _anular_venta(self) -> None:
        if self._venta_seleccionada is None:
            messagebox.showinfo("Selección requerida", "Seleccione la venta que desea anular.")
            return
        num_ref = self._venta_seleccionada
        if not messagebox.askyesno(
            "Confirmar anulación",
            f"¿Está seguro de anular la venta #{num_ref:06d}?\n"
            "La propiedad volverá a quedar disponible para venta en la misma transacción.",
        ):
            return
        try:
            self._controller.anular_venta(num_ref)
            messagebox.showinfo("Anulación completada", f"Venta #{num_ref:06d} anulada correctamente.")
            self.buscar_ventas()
        except (DatabaseError, PermissionError) as exc:
            messagebox.showerror("Error al anular", str(exc))
