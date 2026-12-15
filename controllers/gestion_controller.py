"""Controlador para módulos de administración, dashboard, CRUDs y auditoría."""

from __future__ import annotations

from decimal import Decimal
from typing import Any

from controllers.auth_controller import AuthController
from models.entidades_model import (
    AgenteModel,
    ClienteModel,
    ConceptoModel,
    PropiedadModel,
)
from models.usuario_model import UsuarioModel


class GestionController:
    """Coordina los módulos de gestión restringidos por rol."""

    def __init__(
        self,
        auth: AuthController,
        usuario_model: UsuarioModel,
        propiedad_model: PropiedadModel,
        cliente_model: ClienteModel,
        agente_model: AgenteModel,
        concepto_model: ConceptoModel,
    ) -> None:
        self._auth = auth
        self._usuarios = usuario_model
        self._propiedades = propiedad_model
        self._clientes = cliente_model
        self._agentes = agente_model
        self._conceptos = concepto_model

    def obtener_dashboard(self) -> dict[str, Any]:
        self._auth.exigir_permiso("dashboard")
        return self._usuarios.resumen_dashboard()

    # --- Propiedades ---
    def listar_propiedades(self, filtro: str = "") -> list[dict[str, Any]]:
        self._auth.exigir_permiso("propiedades")
        if filtro.strip():
            return self._propiedades.buscar(filtro.strip())
        return self._propiedades.listar()

    def listar_propietarios_catalogo(self) -> list[dict[str, Any]]:
        self._auth.exigir_permiso("propiedades")
        return self._propiedades.listar_propietarios_catalogo()

    def guardar_propiedad(
        self, codigo_propiedad: int | None, datos: dict[str, Any]
    ) -> int | None:
        self._auth.exigir_permiso("propiedades")
        if codigo_propiedad is None:
            return self._propiedades.insertar(datos)
        self._propiedades.actualizar(codigo_propiedad, datos)
        return codigo_propiedad

    def eliminar_propiedad(self, codigo_propiedad: int) -> None:
        self._auth.exigir_permiso("propiedades")
        self._propiedades.eliminar(codigo_propiedad)

    # --- Clientes ---
    def listar_clientes(self, filtro: str = "") -> list[dict[str, Any]]:
        self._auth.exigir_permiso("clientes")
        if filtro.strip():
            return self._clientes.buscar(filtro.strip())
        return self._clientes.listar()

    def listar_agentes_catalogo(self) -> list[dict[str, Any]]:
        self._auth.exigir_permiso("clientes")
        return self._clientes.listar_agentes_catalogo()

    def guardar_cliente(
        self, codigo_cliente: int | None, datos: dict[str, Any]
    ) -> int | None:
        self._auth.exigir_permiso("clientes")
        if codigo_cliente is None:
            return self._clientes.insertar(datos)
        self._clientes.actualizar(codigo_cliente, datos)
        return codigo_cliente

    def eliminar_cliente(self, codigo_cliente: int) -> None:
        self._auth.exigir_permiso("clientes")
        self._clientes.eliminar(codigo_cliente)

    # --- Agentes ---
    def listar_agentes(self, filtro: str = "") -> list[dict[str, Any]]:
        self._auth.exigir_permiso("agentes")
        if filtro.strip():
            return self._agentes.buscar(filtro.strip())
        return self._agentes.listar()

    def guardar_agente(
        self, codigo_empleado: int | None, datos: dict[str, Any]
    ) -> int | None:
        self._auth.exigir_permiso("agentes")
        if codigo_empleado is None:
            return self._agentes.insertar(datos)
        self._agentes.actualizar(codigo_empleado, datos)
        return codigo_empleado

    def eliminar_agente(self, codigo_empleado: int) -> None:
        self._auth.exigir_permiso("agentes")
        self._agentes.eliminar(codigo_empleado)

    # --- Conceptos de venta ---
    def listar_conceptos(self) -> list[dict[str, Any]]:
        self._auth.exigir_permiso("conceptos")
        return self._conceptos.listar_todos()

    def guardar_concepto(
        self,
        codigo_concepto: int | None,
        concepto: str,
        valor_unitario: Decimal,
        activo: bool,
    ) -> int | None:
        self._auth.exigir_permiso("conceptos")
        if codigo_concepto is None:
            return self._conceptos.insertar(concepto, valor_unitario)
        self._conceptos.actualizar(codigo_concepto, concepto, valor_unitario, activo)
        return codigo_concepto

    # --- Usuarios y Auditoría ---
    def listar_usuarios(self) -> list[dict[str, Any]]:
        self._auth.exigir_permiso("usuarios")
        return self._usuarios.listar_usuarios()

    def crear_usuario(self, nombre_usuario: str, password: str, rol: str) -> int:
        sesion = self._auth.exigir_permiso("usuarios")
        return self._usuarios.crear_usuario(
            nombre_usuario, password, rol, sesion.codigo_usuario
        )

    def actualizar_usuario(
        self, codigo_usuario: int, rol: str, activo: bool
    ) -> None:
        sesion = self._auth.exigir_permiso("usuarios")
        self._usuarios.actualizar_rol_estado(
            codigo_usuario, rol, activo, sesion.codigo_usuario
        )

    def cambiar_password_usuario(self, codigo_usuario: int, password: str) -> None:
        sesion = self._auth.exigir_permiso("usuarios")
        self._usuarios.cambiar_password(
            codigo_usuario, password, sesion.codigo_usuario
        )

    def listar_auditoria(self, limite: int = 100) -> list[dict[str, Any]]:
        self._auth.exigir_permiso("auditoria")
        return self._usuarios.listar_auditoria(limite)
