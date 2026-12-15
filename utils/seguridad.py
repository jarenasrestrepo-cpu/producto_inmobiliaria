"""Cifrado y verificación segura de contraseñas con PBKDF2-HMAC-SHA256."""

from __future__ import annotations

import hashlib
import hmac
import os

from config import PBKDF2_ITERATIONS, SALT_BYTES


def generar_hash_password(
    password: str, iteraciones: int = PBKDF2_ITERATIONS
) -> tuple[bytes, bytes, int]:
    """Genera (password_hash, salt, iteraciones) con sal aleatoria de 16 bytes."""
    if not password:
        raise ValueError("La contraseña no puede estar vacía.")
    salt = os.urandom(SALT_BYTES)
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, iteraciones
    )
    return digest, salt, iteraciones


def verificar_password(
    password: str,
    stored_hash: bytes | bytearray,
    salt: bytes | bytearray,
    iteraciones: int,
) -> bool:
    """Verifica una contraseña en tiempo constante usando PBKDF2-HMAC-SHA256."""
    if not password or not stored_hash or not salt:
        return False
    candidato = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        bytes(salt),
        int(iteraciones),
    )
    return hmac.compare_digest(candidato, bytes(stored_hash))
