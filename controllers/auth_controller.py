"""Controlador de autenticación y control de acceso basado en roles."""

from __future__ import annotations

from models.usuario_model import UsuarioModel, UsuarioSesion


class AuthController:
    """Coordina el inicio de sesión y valida permisos del usuario activo."""

    def __init__(self, usuario_model: UsuarioModel) -> None:
        self._model = usuario_model
        self._sesion: UsuarioSesion | None = None

    @property
    def sesion(self) -> UsuarioSesion | None:
        return self._sesion

    def iniciar_sesion(self, nombre_usuario: str, password: str) -> UsuarioSesion:
        self._sesion = self._model.autenticar(nombre_usuario, password)
        return self._sesion

    def cerrar_sesion(self) -> None:
        self._sesion = None

    def tiene_permiso(self, permiso: str) -> bool:
        if self._sesion is None:
            return False
        return self._sesion.tiene_permiso(permiso)

    def exigir_permiso(self, permiso: str) -> UsuarioSesion:
        if self._sesion is None:
            raise PermissionError("No existe una sesión iniciada.")
        if not self._sesion.tiene_permiso(permiso):
            raise PermissionError(
                f"El rol {self._sesion.rol} no tiene permiso para '{permiso}'."
            )
        return self._sesion
