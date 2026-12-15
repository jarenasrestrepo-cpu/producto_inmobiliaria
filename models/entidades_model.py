"""Modelos para gestión de Propiedades, Clientes, Agentes y Conceptos de venta."""

from __future__ import annotations

from decimal import Decimal
from typing import Any

from database.conexion import DatabaseConnection


class PropiedadModel:
    """CRUD de propiedades usando procedimientos almacenados."""

    def __init__(self, db: DatabaseConnection) -> None:
        self._db = db

    def listar(self) -> list[dict[str, Any]]:
        return self._db.consultar_procedimiento("sp_ListarPropiedadesConEstado")

    def buscar(self, texto: str) -> list[dict[str, Any]]:
        return self._db.consultar_procedimiento("sp_BuscarPropiedades", (texto,))

    def obtener(self, codigo_propiedad: int) -> dict[str, Any] | None:
        filas = self._db.consultar_procedimiento("sp_ObtenerPropiedad", (codigo_propiedad,))
        return filas[0] if filas else None

    def listar_propietarios_catalogo(self) -> list[dict[str, Any]]:
        return self._db.consultar_procedimiento("sp_ListarCatalogoPropietarios")

    def insertar(self, datos: dict[str, Any]) -> int:
        args = self._db.ejecutar_procedimiento(
            "sp_InsertarPropiedad",
            (
                datos["tipo"],
                datos.get("subtipo") or None,
                datos["direccion_completa"],
                datos.get("latitud"),
                datos.get("longitud"),
                datos.get("superficie_terreno"),
                datos.get("superficie_construida"),
                datos.get("anio_construccion"),
                datos.get("habitaciones"),
                datos.get("banos"),
                datos.get("caracteristicas_destacadas") or "",
                datos.get("estado_conservacion") or "",
                datos.get("situacion_legal") or "",
                datos["disponibilidad"],
                datos["precio_solicitado"],
                datos.get("comision_aplicable") or Decimal("0.00"),
                datos.get("foto") or "",
                datos["codigo_propietario"],
                0,
            ),
        )
        return int(args[18])

    def actualizar(self, codigo_propiedad: int, datos: dict[str, Any]) -> None:
        self._db.ejecutar_procedimiento(
            "sp_ActualizarPropiedad",
            (
                codigo_propiedad,
                datos["tipo"],
                datos.get("subtipo") or None,
                datos["direccion_completa"],
                datos.get("latitud"),
                datos.get("longitud"),
                datos.get("superficie_terreno"),
                datos.get("superficie_construida"),
                datos.get("anio_construccion"),
                datos.get("habitaciones"),
                datos.get("banos"),
                datos.get("caracteristicas_destacadas") or "",
                datos.get("estado_conservacion") or "",
                datos.get("situacion_legal") or "",
                datos["disponibilidad"],
                datos["precio_solicitado"],
                datos.get("comision_aplicable") or Decimal("0.00"),
                datos.get("foto") or "",
                datos["codigo_propietario"],
            ),
        )

    def eliminar(self, codigo_propiedad: int) -> None:
        self._db.ejecutar_procedimiento("sp_EliminarPropiedad", (codigo_propiedad,))


class ClienteModel:
    """CRUD de clientes usando procedimientos almacenados."""

    def __init__(self, db: DatabaseConnection) -> None:
        self._db = db

    def listar(self) -> list[dict[str, Any]]:
        return self._db.consultar_procedimiento("sp_ListarClientes")

    def buscar(self, texto: str) -> list[dict[str, Any]]:
        return self._db.consultar_procedimiento("sp_BuscarClientes", (texto,))

    def listar_agentes_catalogo(self) -> list[dict[str, Any]]:
        return self._db.consultar_procedimiento("sp_ListarCatalogoAgentes")

    def insertar(self, datos: dict[str, Any]) -> int:
        args = self._db.ejecutar_procedimiento(
            "sp_InsertarCliente",
            (
                datos["nombres"],
                datos.get("telefono") or "",
                datos.get("correo") or "",
                datos.get("presupuesto_aproximado"),
                datos.get("zona_interes") or "",
                datos.get("tipo_propiedad_buscada") or "",
                datos.get("caracteristicas_deseadas") or "",
                datos.get("urgencia_busqueda") or "Media",
                datos.get("origen_contacto") or "",
                datos.get("codigo_empleado"),
                0,
            ),
        )
        return int(args[10])

    def actualizar(self, codigo_cliente: int, datos: dict[str, Any]) -> None:
        self._db.ejecutar_procedimiento(
            "sp_ActualizarCliente",
            (
                codigo_cliente,
                datos["nombres"],
                datos.get("telefono") or "",
                datos.get("correo") or "",
                datos.get("presupuesto_aproximado"),
                datos.get("zona_interes") or "",
                datos.get("tipo_propiedad_buscada") or "",
                datos.get("caracteristicas_deseadas") or "",
                datos.get("urgencia_busqueda") or "Media",
                datos.get("origen_contacto") or "",
                datos.get("codigo_empleado"),
            ),
        )

    def eliminar(self, codigo_cliente: int) -> None:
        self._db.ejecutar_procedimiento("sp_EliminarCliente", (codigo_cliente,))


class AgenteModel:
    """CRUD de agentes usando procedimientos almacenados."""

    def __init__(self, db: DatabaseConnection) -> None:
        self._db = db

    def listar(self) -> list[dict[str, Any]]:
        return self._db.consultar_procedimiento("sp_ListarAgentes")

    def buscar(self, texto: str) -> list[dict[str, Any]]:
        return self._db.consultar_procedimiento("sp_BuscarAgentes", (texto,))

    def insertar(self, datos: dict[str, Any]) -> int:
        args = self._db.ejecutar_procedimiento(
            "sp_InsertarAgente",
            (
                datos["nombres"],
                datos["apellidos"],
                datos["documento_identidad"],
                datos.get("fecha_nacimiento"),
                datos.get("direccion") or "",
                datos.get("telefono") or "",
                datos.get("correo") or "",
                datos.get("licencia_profesional") or "",
                datos.get("especializacion") or "",
                datos.get("comision_pactada"),
                datos.get("evaluacion_desempeno"),
                0,
            ),
        )
        return int(args[11])

    def actualizar(self, codigo_empleado: int, datos: dict[str, Any]) -> None:
        self._db.ejecutar_procedimiento(
            "sp_ActualizarAgente",
            (
                codigo_empleado,
                datos["nombres"],
                datos["apellidos"],
                datos["documento_identidad"],
                datos.get("fecha_nacimiento"),
                datos.get("direccion") or "",
                datos.get("telefono") or "",
                datos.get("correo") or "",
                datos.get("licencia_profesional") or "",
                datos.get("especializacion") or "",
                datos.get("comision_pactada"),
                datos.get("evaluacion_desempeno"),
            ),
        )

    def eliminar(self, codigo_empleado: int) -> None:
        self._db.ejecutar_procedimiento("sp_EliminarAgente", (codigo_empleado,))


class ConceptoModel:
    """Gestión de conceptos adicionales de venta cuyos precios se almacenan en BD."""

    def __init__(self, db: DatabaseConnection) -> None:
        self._db = db

    def listar_todos(self) -> list[dict[str, Any]]:
        return self._db.consultar_procedimiento("sp_ListarTodosConceptosVenta")

    def insertar(self, concepto: str, valor_unitario: Decimal) -> int:
        args = self._db.ejecutar_procedimiento(
            "sp_InsertarConceptoVenta", (concepto.strip(), valor_unitario, 0)
        )
        return int(args[2])

    def actualizar(
        self, codigo_concepto: int, concepto: str, valor_unitario: Decimal, activo: bool
    ) -> None:
        self._db.ejecutar_procedimiento(
            "sp_ActualizarConceptoVenta",
            (codigo_concepto, concepto.strip(), valor_unitario, 1 if activo else 0),
        )
