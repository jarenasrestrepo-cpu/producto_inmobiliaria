"""Modelo de usuarios, autenticación PBKDF2, roles y auditoría."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from database.conexion import DatabaseConnection
from utils.seguridad import generar_hash_password, verificar_password

ROLES_PERMISOS: dict[str, frozenset[str]] = {
    "ADMINISTRADOR": frozenset(
        {
            "dashboard",
            "nueva_venta",
            "consultar_ventas",
            "exportar_pdf",
            "exportar_excel",
            "anular_venta",
            "propiedades",
            "clientes",
            "agentes",
            "conceptos",
            "usuarios",
            "auditoria",
        }
    ),
    "OPERADOR": frozenset(
        {
            "dashboard",
            "nueva_venta",
            "consultar_ventas",
            "exportar_pdf",
            "exportar_excel",
        }
    ),
}


@dataclass(frozen=True)
class UsuarioSesion:
    """Representa al usuario autenticado en la sesión activa."""

    codigo_usuario: int
    nombre_usuario: str
    rol: str

    def tiene_permiso(self, permiso: str) -> bool:
        return permiso in ROLES_PERMISOS.get(self.rol, frozenset())


class UsuarioModel:
    """Gestiona autenticación, usuarios, roles y auditoría."""

    def __init__(self, db: DatabaseConnection) -> None:
        self._db = db

    def autenticar(self, nombre_usuario: str, password: str) -> UsuarioSesion:
        usuario_limpio = nombre_usuario.strip()
        if not usuario_limpio or not password:
            raise ValueError("Debe ingresar usuario y contraseña.")

        filas = self._db.consultar_procedimiento(
            "sp_ObtenerUsuarioLogin", (usuario_limpio,)
        )
        if not filas:
            raise ValueError("Usuario o contraseña incorrectos.")

        fila = filas[0]
        if not bool(fila.get("activo", 0)):
            raise ValueError("El usuario se encuentra desactivado.")

        valido = verificar_password(
            password=password,
            stored_hash=fila["password_hash"],
            salt=fila["salt"],
            iteraciones=int(fila["iteraciones"]),
        )
        if not valido:
            raise ValueError("Usuario o contraseña incorrectos.")

        return UsuarioSesion(
            codigo_usuario=int(fila["codigo_usuario"]),
            nombre_usuario=str(fila["nombre_usuario"]),
            rol=str(fila["rol"]),
        )

    def listar_usuarios(self) -> list[dict[str, Any]]:
        return self._db.consultar_procedimiento("sp_ListarUsuarios")

    def crear_usuario(
        self, nombre_usuario: str, password: str, rol: str, usuario_admin_id: int
    ) -> int:
        usuario_limpio = nombre_usuario.strip()
        if not usuario_limpio:
            raise ValueError("El nombre de usuario es obligatorio.")
        if len(password) < 6:
            raise ValueError("La contraseña debe tener al menos 6 caracteres.")
        if rol not in ROLES_PERMISOS:
            raise ValueError("Rol inválido.")

        digest, salt, iteraciones = generar_hash_password(password)
        args = self._db.ejecutar_procedimiento(
            "sp_InsertarUsuario",
            (usuario_limpio, digest, salt, iteraciones, rol, 0),
        )
        nuevo_id = int(args[5])
        self._db.ejecutar_transaccion(
            lambda tx: tx.llamar_procedimiento(
                "sp_RegistrarAuditoriaTx",
                (
                    usuario_admin_id,
                    "INSERT",
                    "usuario",
                    nuevo_id,
                    f"Alta de usuario '{usuario_limpio}' con rol {rol}",
                ),
            )
        )
        return nuevo_id

    def actualizar_rol_estado(
        self, codigo_usuario: int, rol: str, activo: bool, usuario_admin_id: int
    ) -> None:
        if rol not in ROLES_PERMISOS:
            raise ValueError("Rol inválido.")
        self._db.ejecutar_procedimiento(
            "sp_ActualizarUsuarioRolEstado",
            (codigo_usuario, rol, 1 if activo else 0),
        )
        self._db.ejecutar_transaccion(
            lambda tx: tx.llamar_procedimiento(
                "sp_RegistrarAuditoriaTx",
                (
                    usuario_admin_id,
                    "UPDATE",
                    "usuario",
                    codigo_usuario,
                    f"Actualización rol={rol}, activo={activo}",
                ),
            )
        )

    def cambiar_password(
        self, codigo_usuario: int, nueva_password: str, usuario_admin_id: int
    ) -> None:
        if len(nueva_password) < 6:
            raise ValueError("La contraseña debe tener al menos 6 caracteres.")
        digest, salt, iteraciones = generar_hash_password(nueva_password)
        self._db.ejecutar_procedimiento(
            "sp_CambiarPasswordUsuario",
            (codigo_usuario, digest, salt, iteraciones),
        )
        self._db.ejecutar_transaccion(
            lambda tx: tx.llamar_procedimiento(
                "sp_RegistrarAuditoriaTx",
                (
                    usuario_admin_id,
                    "PASSWORD",
                    "usuario",
                    codigo_usuario,
                    "Cambio de contraseña con PBKDF2-HMAC-SHA256",
                ),
            )
        )

    def listar_auditoria(self, limite: int = 100) -> list[dict[str, Any]]:
        return self._db.consultar_procedimiento("sp_ListarAuditoria", (limite,))

    def resumen_dashboard(self) -> dict[str, Any]:
        filas = self._db.consultar_procedimiento("sp_ResumenDashboard")
        return filas[0] if filas else {}
