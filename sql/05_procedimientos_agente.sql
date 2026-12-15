-- =====================================================================
-- 05_procedimientos_agente.sql
-- CRUD completo de la tabla agente (6 procedimientos).
-- Ejecutar DESPUES de 01 y 02.
-- =====================================================================

USE propiedades_ideales;

DROP PROCEDURE IF EXISTS sp_InsertarAgente;
DROP PROCEDURE IF EXISTS sp_ActualizarAgente;
DROP PROCEDURE IF EXISTS sp_EliminarAgente;
DROP PROCEDURE IF EXISTS sp_ObtenerAgente;
DROP PROCEDURE IF EXISTS sp_ListarAgentes;
DROP PROCEDURE IF EXISTS sp_BuscarAgentes;

DELIMITER //

CREATE PROCEDURE sp_InsertarAgente (
    IN  p_nombres VARCHAR(100),
    IN  p_apellidos VARCHAR(100),
    IN  p_documento VARCHAR(30),
    IN  p_fecha_nacimiento DATE,
    IN  p_direccion VARCHAR(250),
    IN  p_telefono VARCHAR(30),
    IN  p_correo VARCHAR(150),
    IN  p_licencia VARCHAR(50),
    IN  p_especializacion VARCHAR(150),
    IN  p_comision DECIMAL(10,2),
    IN  p_evaluacion DECIMAL(5,2),
    OUT p_codigo_empleado INT
)
BEGIN
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        RESIGNAL;
    END;

    START TRANSACTION;

    IF EXISTS (SELECT 1 FROM agente WHERE documento_identidad = p_documento) THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Ya existe un agente con ese documento de identidad.';
    END IF;

    INSERT INTO agente (
        nombres, apellidos, documento_identidad, fecha_nacimiento, direccion,
        telefono, correo, licencia_profesional, especializacion,
        comision_pactada, evaluacion_desempeno
    ) VALUES (
        p_nombres, p_apellidos, p_documento, p_fecha_nacimiento, p_direccion,
        p_telefono, p_correo, p_licencia, p_especializacion,
        p_comision, p_evaluacion
    );

    SET p_codigo_empleado = LAST_INSERT_ID();

    COMMIT;
END //

CREATE PROCEDURE sp_ActualizarAgente (
    IN p_codigo_empleado INT,
    IN p_nombres VARCHAR(100),
    IN p_apellidos VARCHAR(100),
    IN p_documento VARCHAR(30),
    IN p_fecha_nacimiento DATE,
    IN p_direccion VARCHAR(250),
    IN p_telefono VARCHAR(30),
    IN p_correo VARCHAR(150),
    IN p_licencia VARCHAR(50),
    IN p_especializacion VARCHAR(150),
    IN p_comision DECIMAL(10,2),
    IN p_evaluacion DECIMAL(5,2)
)
BEGIN
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        RESIGNAL;
    END;

    START TRANSACTION;

    IF NOT EXISTS (SELECT 1 FROM agente WHERE codigo_empleado = p_codigo_empleado) THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'El agente que intenta actualizar no existe.';
    END IF;

    IF EXISTS (SELECT 1 FROM agente
               WHERE documento_identidad = p_documento
                 AND codigo_empleado <> p_codigo_empleado) THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Ya existe otro agente con ese documento de identidad.';
    END IF;

    UPDATE agente
    SET nombres = p_nombres,
        apellidos = p_apellidos,
        documento_identidad = p_documento,
        fecha_nacimiento = p_fecha_nacimiento,
        direccion = p_direccion,
        telefono = p_telefono,
        correo = p_correo,
        licencia_profesional = p_licencia,
        especializacion = p_especializacion,
        comision_pactada = p_comision,
        evaluacion_desempeno = p_evaluacion
    WHERE codigo_empleado = p_codigo_empleado;

    COMMIT;
END //

CREATE PROCEDURE sp_EliminarAgente (
    IN p_codigo_empleado INT
)
BEGIN
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        RESIGNAL;
    END;

    START TRANSACTION;

    IF NOT EXISTS (SELECT 1 FROM agente WHERE codigo_empleado = p_codigo_empleado) THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'El agente que intenta eliminar no existe.';
    END IF;

    DELETE FROM agente WHERE codigo_empleado = p_codigo_empleado;

    COMMIT;
END //

CREATE PROCEDURE sp_ObtenerAgente (
    IN p_codigo_empleado INT
)
BEGIN
    SELECT
        codigo_empleado, nombres, apellidos, documento_identidad,
        fecha_nacimiento, direccion, telefono, correo, licencia_profesional,
        especializacion, comision_pactada, evaluacion_desempeno
    FROM agente
    WHERE codigo_empleado = p_codigo_empleado;
END //

CREATE PROCEDURE sp_ListarAgentes ()
BEGIN
    SELECT
        codigo_empleado, nombres, apellidos, documento_identidad,
        fecha_nacimiento, direccion, telefono, correo, licencia_profesional,
        especializacion, comision_pactada, evaluacion_desempeno
    FROM agente
    ORDER BY apellidos, nombres;
END //

CREATE PROCEDURE sp_BuscarAgentes (
    IN p_texto VARCHAR(150)
)
BEGIN
    SELECT
        codigo_empleado, nombres, apellidos, documento_identidad,
        fecha_nacimiento, direccion, telefono, correo, licencia_profesional,
        especializacion, comision_pactada, evaluacion_desempeno
    FROM agente
    WHERE nombres LIKE CONCAT('%', p_texto, '%')
       OR apellidos LIKE CONCAT('%', p_texto, '%')
       OR documento_identidad LIKE CONCAT('%', p_texto, '%')
       OR correo LIKE CONCAT('%', p_texto, '%')
       OR especializacion LIKE CONCAT('%', p_texto, '%')
    ORDER BY apellidos, nombres;
END //

DELIMITER ;
