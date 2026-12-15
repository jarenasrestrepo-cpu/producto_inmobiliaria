"""Configuración general de la aplicación Propiedades Ideales."""

import os
from dataclasses import dataclass
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

ASSETS_DIR = BASE_DIR / "assets"
LOGO_PATH = ASSETS_DIR / "logo_empresa.png"
IMAGES_DIR = BASE_DIR / "imagenes"
SQL_DIR = BASE_DIR / "sql"

PBKDF2_ITERATIONS = 310000
SALT_BYTES = 16


@dataclass(frozen=True)
class EmpresaInfo:
    """Datos institucionales mostrados en la interfaz y en los documentos PDF/Excel."""

    nombre: str = "Propiedades Ideales S.A."
    eslogan: str = "Gestión Integral de Bienes Raíces"
    ruc: str = "80045120-7"
    direccion: str = "Av. Aviadores del Chaco 2050, Asunción"
    telefono: str = "+595 21 612 400"
    correo: str = "contacto@propiedadesideales.com.py"
    sitio_web: str = "www.propiedadesideales.com.py"


@dataclass(frozen=True)
class DbConfig:
    """Parámetros de conexión a MySQL."""

    host: str = os.getenv("DB_HOST", "127.0.0.1")
    port: int = int(os.getenv("DB_PORT", "3306"))
    user: str = os.getenv("DB_USER", "root")
    password: str = os.getenv("DB_PASSWORD", "")
    database: str = os.getenv("DB_NAME", "propiedades_ideales")


EMPRESA = EmpresaInfo()
DB_CONFIG = DbConfig()
