-- =====================================================================
-- 03_procedimientos_cliente.sql
-- CRUD completo de la tabla cliente (6 procedimientos).
-- Ejecutar DESPUES de 01 y 02.
-- =====================================================================

USE propiedades_ideales;

DROP PROCEDURE IF EXISTS sp_InsertarCliente;
DROP PROCEDURE IF EXISTS sp_ActualizarCliente;
DROP PROCEDURE IF EXISTS sp_EliminarCliente;
DROP PROCEDURE IF EXISTS sp_ObtenerCliente;
DROP PROCEDURE IF EXISTS sp_ListarClientes;
DROP PROCEDURE IF EXISTS sp_BuscarClientes;

DELIMITER //

CREATE PROCEDURE sp_InsertarCliente (
    IN  p_nombres VARCHAR(150),
    IN  p_telefono VARCHAR(30),
    IN  p_correo VARCHAR(150),
    IN  p_presupuesto DECIMAL(15,2),
    IN  p_zona_interes VARCHAR(150),
    IN  p_tipo_propiedad_buscada VARCHAR(100),
    IN  p_caracteristicas TEXT,
    IN  p_urgencia VARCHAR(50),
    IN  p_origen VARCHAR(100),
    IN  p_codigo_empleado INT,
    OUT p_codigo_cliente INT
)
BEGIN
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        RESIGNAL;
    END;

    START TRANSACTION;

    IF p_codigo_empleado IS NOT NULL
       AND NOT EXISTS (SELECT 1 FROM agente WHERE codigo_empleado = p_codigo_empleado) THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'El agente indicado no existe.';
    END IF;

    INSERT INTO cliente (
        nombres, telefono, correo, presupuesto_aproximado, zona_interes,
        tipo_propiedad_buscada, caracteristicas_deseadas, urgencia_busqueda,
        origen_contacto, codigo_empleado
    ) VALUES (
        p_nombres, p_telefono, p_correo, p_presupuesto, p_zona_interes,
        p_tipo_propiedad_buscada, p_caracteristicas, p_urgencia,
        p_origen, p_codigo_empleado
    );

    SET p_codigo_cliente = LAST_INSERT_ID();

    COMMIT;
END //

CREATE PROCEDURE sp_ActualizarCliente (
    IN p_codigo_cliente INT,
    IN p_nombres VARCHAR(150),
    IN p_telefono VARCHAR(30),
    IN p_correo VARCHAR(150),
    IN p_presupuesto DECIMAL(15,2),
    IN p_zona_interes VARCHAR(150),
    IN p_tipo_propiedad_buscada VARCHAR(100),
    IN p_caracteristicas TEXT,
    IN p_urgencia VARCHAR(50),
    IN p_origen VARCHAR(100),
    IN p_codigo_empleado INT
)
BEGIN
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        RESIGNAL;
    END;

    START TRANSACTION;

    IF NOT EXISTS (SELECT 1 FROM cliente WHERE codigo_cliente = p_codigo_cliente) THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'El cliente que intenta actualizar no existe.';
    END IF;

    IF p_codigo_empleado IS NOT NULL
       AND NOT EXISTS (SELECT 1 FROM agente WHERE codigo_empleado = p_codigo_empleado) THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'El agente indicado no existe.';
    END IF;

    UPDATE cliente
    SET nombres = p_nombres,
        telefono = p_telefono,
        correo = p_correo,
        presupuesto_aproximado = p_presupuesto,
        zona_interes = p_zona_interes,
        tipo_propiedad_buscada = p_tipo_propiedad_buscada,
        caracteristicas_deseadas = p_caracteristicas,
        urgencia_busqueda = p_urgencia,
        origen_contacto = p_origen,
        codigo_empleado = p_codigo_empleado
    WHERE codigo_cliente = p_codigo_cliente;

    COMMIT;
END //

CREATE PROCEDURE sp_EliminarCliente (
    IN p_codigo_cliente INT
)
BEGIN
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        RESIGNAL;
    END;

    START TRANSACTION;

    IF NOT EXISTS (SELECT 1 FROM cliente WHERE codigo_cliente = p_codigo_cliente) THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'El cliente que intenta eliminar no existe.';
    END IF;

    DELETE FROM cliente WHERE codigo_cliente = p_codigo_cliente;

    COMMIT;
END //

CREATE PROCEDURE sp_ObtenerCliente (
    IN p_codigo_cliente INT
)
BEGIN
    SELECT
        c.codigo_cliente, c.nombres, c.telefono, c.correo,
        c.presupuesto_aproximado, c.zona_interes, c.tipo_propiedad_buscada,
        c.caracteristicas_deseadas, c.urgencia_busqueda, c.origen_contacto,
        c.codigo_empleado,
        COALESCE(CONCAT(a.nombres, ' ', a.apellidos), 'Sin Asignar') AS agente_responsable
    FROM cliente c
    LEFT JOIN agente a ON c.codigo_empleado = a.codigo_empleado
    WHERE c.codigo_cliente = p_codigo_cliente;
END //

CREATE PROCEDURE sp_ListarClientes ()
BEGIN
    SELECT
        c.codigo_cliente, c.nombres, c.telefono, c.correo,
        c.presupuesto_aproximado, c.zona_interes, c.tipo_propiedad_buscada,
        c.caracteristicas_deseadas, c.urgencia_busqueda, c.origen_contacto,
        c.codigo_empleado,
        COALESCE(CONCAT(a.nombres, ' ', a.apellidos), 'Sin Asignar') AS agente_responsable
    FROM cliente c
    LEFT JOIN agente a ON c.codigo_empleado = a.codigo_empleado
    ORDER BY c.nombres;
END //

CREATE PROCEDURE sp_BuscarClientes (
    IN p_texto VARCHAR(150)
)
BEGIN
    SELECT
        c.codigo_cliente, c.nombres, c.telefono, c.correo,
        c.presupuesto_aproximado, c.zona_interes, c.tipo_propiedad_buscada,
        c.caracteristicas_deseadas, c.urgencia_busqueda, c.origen_contacto,
        c.codigo_empleado,
        COALESCE(CONCAT(a.nombres, ' ', a.apellidos), 'Sin Asignar') AS agente_responsable
    FROM cliente c
    LEFT JOIN agente a ON c.codigo_empleado = a.codigo_empleado
    WHERE c.nombres LIKE CONCAT('%', p_texto, '%')
       OR c.telefono LIKE CONCAT('%', p_texto, '%')
       OR c.correo LIKE CONCAT('%', p_texto, '%')
       OR c.zona_interes LIKE CONCAT('%', p_texto, '%')
       OR c.tipo_propiedad_buscada LIKE CONCAT('%', p_texto, '%')
    ORDER BY c.nombres;
END //

DELIMITER ;
