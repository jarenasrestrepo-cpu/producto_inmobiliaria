"""Modelo maestro-detalle de ventas inmobiliarias y cálculos financieros."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal, ROUND_HALF_UP
from typing import Any, Sequence

from database.conexion import DatabaseConnection, TransaccionSession


@dataclass(frozen=True)
class DetalleLinea:
    """Línea de detalle de una operación de venta (precio obtenido de BD)."""

    tipo_item: str  # 'PROPIEDAD' | 'CONCEPTO'
    codigo_item: int
    concepto: str
    cantidad: int
    valor_unitario: Decimal

    @property
    def subtotal(self) -> Decimal:
        return (Decimal(self.cantidad) * self.valor_unitario).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        )


@dataclass(frozen=True)
class TotalesVenta:
    """Totales calculados exclusivamente en el Modelo."""

    subtotal: Decimal
    impuestos: Decimal
    total: Decimal


class VentaModel:
    """Gestiona cálculos, transacciones atómicas maestro-detalle y consultas de ventas."""

    TASA_IMPUESTO_EXENTA = Decimal("0.00")

    def __init__(self, db: DatabaseConnection) -> None:
        self._db = db

    @staticmethod
    def calcular_totales(
        lineas: Sequence[DetalleLinea],
        tasa_impuesto: Decimal = TASA_IMPUESTO_EXENTA,
    ) -> TotalesVenta:
        """Calcula subtotal, impuestos (si aplican) y total en el Modelo."""
        subtotal = sum(
            (linea.subtotal for linea in lineas), Decimal("0.00")
        ).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        impuestos = (subtotal * tasa_impuesto).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        )
        total = (subtotal + impuestos).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        )
        return TotalesVenta(subtotal=subtotal, impuestos=impuestos, total=total)

    def listar_propiedades_para_venta(
        self, incluir_no_disponibles: bool = False
    ) -> list[dict[str, Any]]:
        sp = (
            "sp_ListarPropiedadesParaVentaTodas"
            if incluir_no_disponibles
            else "sp_ListarPropiedadesDisponiblesVenta"
        )
        return self._db.consultar_procedimiento(sp)

    def listar_conceptos_venta(self) -> list[dict[str, Any]]:
        return self._db.consultar_procedimiento("sp_ListarConceptosVenta")

    def listar_clientes_catalogo(self) -> list[dict[str, Any]]:
        return self._db.consultar_procedimiento("sp_ListarCatalogoClientes")

    def registrar_venta_atomica(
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
        usuario_id: int,
        tasa_impuesto: Decimal = TASA_IMPUESTO_EXENTA,
    ) -> int:
        """Registra venta maestra, detalles, bloqueo de propiedad y auditoría en una sola transacción."""
        if not lineas:
            raise ValueError("Debe agregar al menos una línea de detalle.")

        totales = self.calcular_totales(lineas, tasa_impuesto=tasa_impuesto)
        if totales.total <= Decimal("0.00"):
            raise ValueError("El total de la operación debe ser mayor que cero.")

        def _operacion(tx: TransaccionSession) -> int:
            args_venta = tx.llamar_procedimiento(
                "sp_InsertarVentaTx",
                (
                    fecha,
                    totales.total,
                    forma_pago,
                    reserva_recibida,
                    condiciones_especiales,
                    fecha_estimada_escrituracion,
                    comisiones_generadas,
                    estado_actual,
                    codigo_propiedad,
                    codigo_vendedor,
                    codigo_comprador,
                    0,
                ),
            )
            numero_referencia = int(args_venta[11])

            for linea in lineas:
                tx.llamar_procedimiento(
                    "sp_InsertarDetalleVentaTx",
                    (
                        numero_referencia,
                        linea.tipo_item,
                        linea.codigo_item,
                        int(linea.cantidad),
                    ),
                )

            tx.llamar_procedimiento("sp_MarcarPropiedadVendidaTx", (codigo_propiedad,))

            tx.llamar_procedimiento(
                "sp_RegistrarAuditoriaTx",
                (
                    usuario_id,
                    "INSERT",
                    "venta",
                    numero_referencia,
                    (
                        f"Venta #{numero_referencia} propiedad={codigo_propiedad} "
                        f"comprador={codigo_comprador} total={totales.total}"
                    ),
                ),
            )
            return numero_referencia

        return self._db.ejecutar_transaccion(_operacion)

    def anular_venta_atomica(self, numero_referencia: int, usuario_id: int) -> None:
        """Anula una venta y libera la propiedad asociada en una sola transacción."""

        def _operacion(tx: TransaccionSession) -> None:
            tx.llamar_procedimiento("sp_AnularVentaTx", (numero_referencia,))
            tx.llamar_procedimiento(
                "sp_RegistrarAuditoriaTx",
                (
                    usuario_id,
                    "ANULAR",
                    "venta",
                    numero_referencia,
                    f"Anulación de venta #{numero_referencia}",
                ),
            )

        self._db.ejecutar_transaccion(_operacion)

    def listar_ventas_rango(
        self, fecha_desde: date | None = None, fecha_hasta: date | None = None
    ) -> list[dict[str, Any]]:
        return self._db.consultar_procedimiento(
            "sp_ListarVentasPorRangoFechas", (fecha_desde, fecha_hasta)
        )

    def obtener_venta_completa(
        self, numero_referencia: int
    ) -> tuple[dict[str, Any], list[dict[str, Any]]]:
        cabeceras = self._db.consultar_procedimiento(
            "sp_ObtenerVentaPorReferencia", (numero_referencia,)
        )
        if not cabeceras:
            raise ValueError(f"No se encontró la venta #{numero_referencia}.")
        detalles = self._db.consultar_procedimiento(
            "sp_ListarDetalleVenta", (numero_referencia,)
        )
        return cabeceras[0], detalles
