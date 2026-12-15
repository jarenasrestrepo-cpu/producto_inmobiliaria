"""Script utilitario para ejecutar los archivos SQL 01..08 en MySQL."""

from __future__ import annotations

from pathlib import Path
import mysql.connector

from config import DB_CONFIG, SQL_DIR


def dividir_sentencias_sql(contenido: str) -> list[str]:
    """Divide un script SQL respetando directivas DELIMITER // o $$."""
    sentencias: list[str] = []
    delimitador = ";"
    acumulador: list[str] = []

    for linea in contenido.splitlines():
        limpia = linea.strip()
        if not limpia or limpia.startswith("--"):
            continue
        if limpia.upper().startswith("DELIMITER "):
            delimitador = limpia.split(None, 1)[1].strip()
            continue

        acumulador.append(linea)
        texto_actual = "\n".join(acumulador).rstrip()
        if texto_actual.endswith(delimitador):
            stmt = texto_actual[: -len(delimitador)].strip()
            if stmt:
                sentencias.append(stmt)
            acumulador.clear()

    restante = "\n".join(acumulador).strip()
    if restante:
        sentencias.append(restante)
    return sentencias


def ejecutar_scripts_sql(sql_dir: Path = SQL_DIR) -> list[str]:
    """Ejecuta todos los scripts .sql ordenados numéricamente."""
    archivos = sorted(sql_dir.glob("*.sql"))
    conn = mysql.connector.connect(
        host=DB_CONFIG.host,
        port=DB_CONFIG.port,
        user=DB_CONFIG.user,
        password=DB_CONFIG.password,
        charset="utf8mb4",
        collation="utf8mb4_unicode_ci",
        autocommit=True,
    )
    ejecutados: list[str] = []
    try:
        cursor = conn.cursor()
        for archivo in archivos:
            contenido = archivo.read_text(encoding="utf-8")
            for stmt in dividir_sentencias_sql(contenido):
                cursor.execute(stmt)
                while cursor.nextset():
                    pass
            ejecutados.append(archivo.name)
        cursor.close()
    finally:
        conn.close()
    return ejecutados


if __name__ == "__main__":
    archivos = ejecutar_scripts_sql()
    print("Scripts ejecutados correctamente:")
    for nombre in archivos:
        print(f" - {nombre}")
