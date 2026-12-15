"""Pruebas unitarias e integrales del sistema Propiedades Ideales."""

from __future__ import annotations

import os
import tempfile
import unittest
from datetime import date
from decimal import Decimal
from pathlib import Path

from openpyxl import load_workbook

from controllers.auth_controller import AuthController
from database.conexion import DatabaseConnection, DatabaseError
from models.usuario_model import UsuarioModel, UsuarioSesion
from models.venta_model import DetalleLinea, TotalesVenta, VentaModel
from services.reportes_service import ReportesService
from utils.seguridad import generar_hash_password, verificar_password


class TestSeguridadYModelo(unittest.TestCase):
    """Pruebas unitarias independientes de red."""

    def test_pbkdf2_sal_aleatoria_y_verificacion(self) -> None:
        h1, s1, it1 = generar_hash_password("Secreto123*")
        h2, s2, it2 = generar_hash_password("Secreto123*")
        self.assertEqual(len(s1), 16)
        self.assertEqual(len(h1), 32)
        self.assertGreaterEqual(it1, 100000)
        self.assertNotEqual(s1, s2)
        self.assertNotEqual(h1, h2)
        self.assertTrue(verificar_password("Secreto123*", h1, s1, it1))
        self.assertFalse(verificar_password("Incorrecta", h1, s1, it1))

    def test_totales_calculados_en_modelo(self) -> None:
        lineas = [
            DetalleLinea("PROPIEDAD", 11, "Inmueble Demo", 1, Decimal("125000.00")),
            DetalleLinea("CONCEPTO", 1, "Gastos administrativos", 2, Decimal("150.00")),
        ]
        totales = VentaModel.calcular_totales(lineas)
        self.assertEqual(totales.subtotal, Decimal("125300.00"))
        self.assertEqual(totales.impuestos, Decimal("0.00"))
        self.assertEqual(totales.total, Decimal("125300.00"))

    def test_roles_permisos(self) -> None:
        admin = UsuarioSesion(1, "admin", "ADMINISTRADOR")
        operador = UsuarioSesion(2, "operador", "OPERADOR")

        self.assertTrue(admin.tiene_permiso("usuarios"))
        self.assertTrue(admin.tiene_permiso("propiedades"))
        self.assertTrue(admin.tiene_permiso("anular_venta"))

        self.assertTrue(operador.tiene_permiso("nueva_venta"))
        self.assertTrue(operador.tiene_permiso("consultar_ventas"))
        self.assertFalse(operador.tiene_permiso("usuarios"))
        self.assertFalse(operador.tiene_permiso("propiedades"))
        self.assertFalse(operador.tiene_permiso("anular_venta"))

    def test_generacion_pdf_y_excel(self) -> None:
        servicio = ReportesService()
        with tempfile.TemporaryDirectory() as tmpdir:
            pdf_path = Path(tmpdir) / "comprobante.pdf"
            xlsx_path = Path(tmpdir) / "reporte.xlsx"

            venta = {
                "numero_referencia": 99,
                "fecha": date(2025, 4, 15),
                "estado_actual": "Completada",
                "forma_pago": "Contado",
                "reserva_recibida": Decimal("5000.00"),
                "comisiones_generadas": Decimal("3750.00"),
                "fecha_estimada_escrituracion": date(2025, 5, 15),
                "condiciones_especiales": "Prueba de exportación",
                "comprador_nombre": "Roberto Sosa",
                "comprador_telefono": "+595981999888",
                "comprador_correo": "roberto@email.com",
                "vendedor_nombre": "Inmobiliaria del Este S.A.",
                "vendedor_ruc": "80098765-9",
                "propiedad_direccion": "Casa Demo",
                "propiedad_tipo": "VIVIENDA",
                "propiedad_subtipo": "CASA",
            }
            detalles = [
                {
                    "concepto": "Casa Demo",
                    "cantidad": 1,
                    "valor_unitario": Decimal("125000.00"),
                    "subtotal": Decimal("125000.00"),
                }
            ]
            totales = TotalesVenta(
                subtotal=Decimal("125000.00"),
                impuestos=Decimal("0.00"),
                total=Decimal("125000.00"),
            )

            servicio.generar_pdf_venta(str(pdf_path), venta, detalles, totales)
            self.assertTrue(pdf_path.exists())
            self.assertTrue(pdf_path.read_bytes().startswith(b"%PDF"))

            ventas = [
                {
                    "numero_referencia": 1,
                    "fecha": date(2025, 4, 15),
                    "propiedad": "Casa Demo",
                    "tipo_propiedad": "VIVIENDA",
                    "vendedor": "Inmobiliaria del Este",
                    "comprador": "Roberto Sosa",
                    "forma_pago": "Contado",
                    "estado_actual": "Completada",
                    "reserva_recibida": Decimal("5000.00"),
                    "comisiones_generadas": Decimal("3750.00"),
                    "precio_final_acordado": Decimal("125000.00"),
                }
            ]
            servicio.generar_excel_ventas(
                str(xlsx_path), ventas, date(2025, 4, 1), date(2025, 4, 30)
            )
            self.assertTrue(xlsx_path.exists())

            wb = load_workbook(xlsx_path)
            ws = wb.active
            self.assertTrue(ws["A4"].font.bold)
            self.assertEqual(ws["K5"].number_format, '"$"#,##0.00')
            self.assertEqual(ws["K6"].value, "=SUM(K5:K5)")
            self.assertTrue(ws["K6"].font.bold)


class TestIntegracionMySQL(unittest.TestCase):
    """Pruebas de integración contra MySQL (se omiten si el servidor no responde)."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.db = DatabaseConnection()
        try:
            cls.db.probar_conexion()
            cls.disponible = True
        except DatabaseError:
            cls.disponible = False

    def setUp(self) -> None:
        if not self.disponible:
            self.skipTest("MySQL no accesible en este entorno.")
        self.usr_model = UsuarioModel(self.db)
        self.venta_model = VentaModel(self.db)

    def test_login_y_transaccion_maestro_detalle_rollback(self) -> None:
        admin = self.usr_model.autenticar("admin", "Admin123*")
        self.assertEqual(admin.rol, "ADMINISTRADOR")
        operador = self.usr_model.autenticar("operador", "Operador123*")
        self.assertEqual(operador.rol, "OPERADOR")

        auth = AuthController(self.usr_model)
        auth.iniciar_sesion("operador", "Operador123*")
        self.assertFalse(auth.tiene_permiso("usuarios"))

        disponibles = self.venta_model.listar_propiedades_para_venta(False)
        self.assertTrue(len(disponibles) >= 1)
        prop = disponibles[0]
        cod_prop = int(prop["codigo_propiedad"])
        cod_vend = int(prop["codigo_propietario"])

        clientes = self.venta_model.listar_clientes_catalogo()
        cod_comp = int(clientes[0]["codigo"])

        conceptos = self.venta_model.listar_conceptos_venta()
        conc = conceptos[0]

        lineas = [
            DetalleLinea(
                "PROPIEDAD",
                cod_prop,
                f"Inmueble: {prop['direccion_completa']}",
                1,
                Decimal(str(prop["precio_solicitado"])),
            ),
            DetalleLinea(
                "CONCEPTO",
                int(conc["codigo_concepto"]),
                str(conc["concepto"]),
                2,
                Decimal(str(conc["valor_unitario"])),
            ),
        ]

        # 1. COMMIT atómico
        num_ref = self.venta_model.registrar_venta_atomica(
            fecha=date.today(),
            forma_pago="Contado",
            reserva_recibida=Decimal("1000.00"),
            condiciones_especiales="Prueba integral automatizada",
            fecha_estimada_escrituracion=date.today(),
            comisiones_generadas=Decimal(str(prop["comision_aplicable"])),
            estado_actual="Completada",
            codigo_propiedad=cod_prop,
            codigo_vendedor=cod_vend,
            codigo_comprador=cod_comp,
            lineas=lineas,
            usuario_id=operador.codigo_usuario,
        )
        try:
            cab, det = self.venta_model.obtener_venta_completa(num_ref)
            self.assertEqual(len(det), 2)
            self.assertEqual(
                Decimal(str(cab["precio_final_acordado"])),
                self.venta_model.calcular_totales(lineas).total,
            )

            # 2. ROLLBACK atómico al intentar vender la misma propiedad ya vendida
            ventas_antes = len(self.venta_model.listar_ventas_rango(None, None))
            with self.assertRaises(DatabaseError):
                self.venta_model.registrar_venta_atomica(
                    fecha=date.today(),
                    forma_pago="Contado",
                    reserva_recibida=Decimal("0.00"),
                    condiciones_especiales="Debe revertirse",
                    fecha_estimada_escrituracion=date.today(),
                    comisiones_generadas=Decimal("0.00"),
                    estado_actual="Completada",
                    codigo_propiedad=cod_prop,
                    codigo_vendedor=cod_vend,
                    codigo_comprador=cod_comp,
                    lineas=[
                        DetalleLinea(
                            "CONCEPTO",
                            int(conc["codigo_concepto"]),
                            str(conc["concepto"]),
                            1,
                            Decimal(str(conc["valor_unitario"])),
                        ),
                        DetalleLinea(
                            "PROPIEDAD",
                            cod_prop,
                            "Propiedad ya vendida",
                            1,
                            Decimal(str(prop["precio_solicitado"])),
                        ),
                    ],
                    usuario_id=operador.codigo_usuario,
                )
            ventas_despues = len(self.venta_model.listar_ventas_rango(None, None))
            self.assertEqual(ventas_antes, ventas_despues)
        finally:
            # Dejar la propiedad de demostración disponible nuevamente
            self.venta_model.anular_venta_atomica(num_ref, admin.codigo_usuario)


if __name__ == "__main__":
    unittest.main()
