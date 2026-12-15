"""Punto de entrada de la aplicación Propiedades Ideales."""

from __future__ import annotations

from controllers.auth_controller import AuthController
from controllers.gestion_controller import GestionController
from controllers.venta_controller import VentaController
from database.conexion import DatabaseConnection
from models.entidades_model import (
    AgenteModel,
    ClienteModel,
    ConceptoModel,
    PropiedadModel,
)
from models.usuario_model import UsuarioModel
from models.venta_model import VentaModel
from services.reportes_service import ReportesService
from utils.generar_logo import asegurar_logo
from views.login_view import LoginView
from views.main_window import MainWindow


def ejecutar_aplicacion() -> None:
    """Inicializa dependencias MVC y alterna Login -> Ventana Principal."""
    asegurar_logo()
    db = DatabaseConnection()

    usuario_model = UsuarioModel(db)
    venta_model = VentaModel(db)
    propiedad_model = PropiedadModel(db)
    cliente_model = ClienteModel(db)
    agente_model = AgenteModel(db)
    concepto_model = ConceptoModel(db)
    reportes_service = ReportesService()

    auth_controller = AuthController(usuario_model)
    venta_controller = VentaController(venta_model, auth_controller, reportes_service)
    gestion_controller = GestionController(
        auth=auth_controller,
        usuario_model=usuario_model,
        propiedad_model=propiedad_model,
        cliente_model=cliente_model,
        agente_model=agente_model,
        concepto_model=concepto_model,
    )

    while True:
        login = LoginView(auth_controller)
        sesion = login.mostrar()
        if sesion is None:
            break
        ventana = MainWindow(auth_controller, venta_controller, gestion_controller)
        reabrir_login = ventana.ejecutar()
        if not reabrir_login:
            break


if __name__ == "__main__":
    ejecutar_aplicacion()
