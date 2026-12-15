"""Controlador de operaciones maestro-detalle, consulta y exportación."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any, Sequence

from controllers.auth_controller import AuthController
from models.venta_model import DetalleLinea, TotalesVenta, VentaModel
from services.reportes_service import ReportesService


class VentaController:
    """Coordina la creación, consulta, anulación y exportación de ventas."""

    def __init__(
        self,
        venta_model: VentaModel,
        auth_controller: AuthController,
        reportes_service: ReportesService,
    ) -> None:
        self._model = venta_model
        self._auth = auth_controller
        self._reportes = reportes_service

    def calcular_totales(self, lineas: Sequence[DetalleLinea]) -> TotalesVenta:
        """Delega el cálculo de subtotal, impuestos y total al Modelo."""
        return self._model.calcular_totales(lineas)

    def cargar_catalogos_venta(
        self, incluir_no_disponibles: bool = False
    ) -> dict[str, list[dict[str, Any]]]:
        self._auth.exigir_permiso("nueva_venta")
        return {
            "propiedades": self._model.listar_propiedades_para_venta(
                incluir_no_disponibles=incluir_no_disponibles
            ),
            "conceptos": self._model.listar_conceptos_venta(),
            "clientes": self._model.listar_clientes_catalogo(),
        }

    def guardar_venta(
        self,
        fecha: date,
        forma_pago: str,
        reserva_recibida: Decimal,
        condiciones_especiales: str,
        fecha_estimada_escrituracion: date | None,
        comisiones_generadas: Decimal,
        estado_actual: str,
        codigo_propiedad: int,
        codigo_vendedor: int,
        codigo_comprador: int,
        lineas: Sequence[DetalleLinea],
    ) -> int:
        sesion = self._auth.exigir_permiso("nueva_venta")
        return self._model.registrar_venta_atomica(
            fecha=fecha,
            forma_pago=forma_pago,
            reserva_recibida=reserva_recibida,
            condiciones_especiales=condiciones_especiales,
            fecha_estimada_escrituracion=fecha_estimada_escrituracion,
            comisiones_generadas=comisiones_generadas,
            estado_actual=estado_actual,
            codigo_propiedad=codigo_propiedad,
            codigo_vendedor=codigo_vendedor,
            codigo_comprador=codigo_comprador,
            lineas=lineas,
            usuario_id=sesion.codigo_usuario,
        )

    def consultar_ventas(
        self, fecha_desde: date | None, fecha_hasta: date | None
    ) -> list[dict[str, Any]]:
        self._auth.exigir_permiso("consultar_ventas")
        if fecha_desde and fecha_hasta and fecha_desde > fecha_hasta:
            raise ValueError("La fecha 'Desde' no puede ser mayor que la fecha 'Hasta'.")
        return self._model.listar_ventas_rango(fecha_desde, fecha_hasta)

    def obtener_detalle_venta(
        self, numero_referencia: int
    ) -> tuple[dict[str, Any], list[dict[str, Any]], TotalesVenta]:
        self._auth.exigir_permiso("consultar_ventas")
        cabecera, detalles = self._model.obtener_venta_completa(numero_referencia)
        lineas = [
            DetalleLinea(
                tipo_item="CONCEPTO",
                codigo_item=int(d["codigo_detalle"]),
                concepto=str(d["concepto"]),
                cantidad=int(d["cantidad"]),
                valor_unitario=Decimal(str(d["valor_unitario"])),
            )
            for d in detalles
        ]
        totales = self._model.calcular_totales(lineas)
        return cabecera, detalles, totales

    def anular_venta(self, numero_referencia: int) -> None:
        sesion = self._auth.exigir_permiso("anular_venta")
        self._model.anular_venta_atomica(numero_referencia, sesion.codigo_usuario)

    def exportar_pdf_venta(self, numero_referencia: int, ruta_destino: str) -> str:
        self._auth.exigir_permiso("exportar_pdf")
        cabecera, detalles, totales = self.obtener_detalle_venta(numero_referencia)
        return self._reportes.generar_pdf_venta(
            ruta_destino=ruta_destino,
            venta=cabecera,
            detalles=detalles,
            totales=totales,
        )

    def exportar_excel_ventas(
        self,
        ruta_destino: str,
        fecha_desde: date | None,
        fecha_hasta: date | None,
    ) -> str:
        self._auth.exigir_permiso("exportar_excel")
        ventas = self.consultar_ventas(fecha_desde, fecha_hasta)
        return self._reportes.generar_excel_ventas(
            ruta_destino=ruta_destino,
            ventas=ventas,
            fecha_desde=fecha_desde,
            fecha_hasta=fecha_hasta,
        )
