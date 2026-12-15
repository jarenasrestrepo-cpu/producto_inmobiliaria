-- =====================================================================
-- 06_procedimientos_catalogos.sql
-- Listados de catalogo para llaves foraneas.
-- Ejecutar DESPUES de 01 y 02.
-- =====================================================================

USE propiedades_ideales;

DROP PROCEDURE IF EXISTS sp_ListarCatalogoPropietarios;
DROP PROCEDURE IF EXISTS sp_ListarCatalogoAgentes;
DROP PROCEDURE IF EXISTS sp_ListarCatalogoClientes;

DELIMITER //

CREATE PROCEDURE sp_ListarCatalogoPropietarios ()
BEGIN
    SELECT codigo_propietario AS codigo,
           nombres_razon_social AS nombre
    FROM propietario
    ORDER BY nombres_razon_social;
END //

CREATE PROCEDURE sp_ListarCatalogoAgentes ()
BEGIN
    SELECT codigo_empleado AS codigo,
           CONCAT(nombres, ' ', apellidos) AS nombre
    FROM agente
    ORDER BY apellidos, nombres;
END //

CREATE PROCEDURE sp_ListarCatalogoClientes ()
BEGIN
    SELECT codigo_cliente AS codigo,
           nombres AS nombre
    FROM cliente
    ORDER BY nombres;
END //

DELIMITER ;
