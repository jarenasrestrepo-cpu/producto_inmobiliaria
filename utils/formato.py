"""Funciones auxiliares de formato numérico, moneda y fechas."""

from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from typing import Any


def to_decimal(valor: Any, default: Decimal = Decimal("0.00")) -> Decimal:
    """Convierte un valor a Decimal de forma segura."""
    if valor is None or valor == "":
        return default
    if isinstance(valor, Decimal):
        return valor
    try:
        return Decimal(str(valor).replace(",", "").strip())
    except (InvalidOperation, ValueError):
        return default


def formato_moneda(valor: Any, simbolo: str = "$") -> str:
    """Formatea un monto numérico con separador de miles y dos decimales."""
    monto = to_decimal(valor)
    return f"{simbolo}{monto:,.2f}"


def parsear_fecha(texto: str) -> date:
    """Convierte una cadena YYYY-MM-DD en objeto date."""
    return datetime.strptime(texto.strip(), "%Y-%m-%d").date()


def formato_fecha(valor: Any) -> str:
    """Formatea un date/datetime o cadena a YYYY-MM-DD."""
    if valor is None:
        return ""
    if isinstance(valor, datetime):
        return valor.strftime("%Y-%m-%d %H:%M")
    if isinstance(valor, date):
        return valor.strftime("%Y-%m-%d")
    return str(valor)
