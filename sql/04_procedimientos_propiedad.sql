-- =====================================================================
-- 04_procedimientos_propiedad.sql
-- CRUD completo de la tabla propiedad (6 procedimientos).
-- Ejecutar DESPUES de 01 y 02.
-- =====================================================================

USE propiedades_ideales;

DROP PROCEDURE IF EXISTS sp_InsertarPropiedad;
DROP PROCEDURE IF EXISTS sp_ActualizarPropiedad;
DROP PROCEDURE IF EXISTS sp_EliminarPropiedad;
DROP PROCEDURE IF EXISTS sp_ObtenerPropiedad;
DROP PROCEDURE IF EXISTS sp_ListarPropiedades;
DROP PROCEDURE IF EXISTS sp_BuscarPropiedades;

DELIMITER //

CREATE PROCEDURE sp_InsertarPropiedad (
    IN  p_tipo VARCHAR(20),
    IN  p_subtipo VARCHAR(20),
    IN  p_direccion VARCHAR(300),
    IN  p_latitud DECIMAL(10,8),
    IN  p_longitud DECIMAL(11,8),
    IN  p_superficie_terreno DECIMAL(12,2),
    IN  p_superficie_construida DECIMAL(12,2),
    IN  p_anio_construccion INT,
    IN  p_habitaciones INT,
    IN  p_banos INT,
    IN  p_caracteristicas TEXT,
    IN  p_estado_conservacion VARCHAR(100),
    IN  p_situacion_legal VARCHAR(150),
    IN  p_disponibilidad VARCHAR(20),
    IN  p_precio DECIMAL(15,2),
    IN  p_comision DECIMAL(10,2),
    IN  p_foto VARCHAR(300),
    IN  p_codigo_propietario INT,
    OUT p_codigo_propiedad INT
)
BEGIN
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        RESIGNAL;
    END;

    START TRANSACTION;

    IF NOT EXISTS (SELECT 1 FROM propietario WHERE codigo_propietario = p_codigo_propietario) THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'El propietario indicado no existe.';
    END IF;

    INSERT INTO propiedad (
        tipo, subtipo, direccion_completa, latitud, longitud,
        superficie_terreno, superficie_construida, anio_construccion,
        habitaciones, banos, caracteristicas_destacadas, estado_conservacion,
        situacion_legal, disponibilidad, precio_solicitado, comision_aplicable,
        foto, codigo_propietario
    ) VALUES (
        p_tipo, p_subtipo, p_direccion, p_latitud, p_longitud,
        p_superficie_terreno, p_superficie_construida, p_anio_construccion,
        p_habitaciones, p_banos, p_caracteristicas, p_estado_conservacion,
        p_situacion_legal, p_disponibilidad, p_precio, p_comision,
        p_foto, p_codigo_propietario
    );

    SET p_codigo_propiedad = LAST_INSERT_ID();

    COMMIT;
END //

CREATE PROCEDURE sp_ActualizarPropiedad (
    IN p_codigo_propiedad INT,
    IN p_tipo VARCHAR(20),
    IN p_subtipo VARCHAR(20),
    IN p_direccion VARCHAR(300),
    IN p_latitud DECIMAL(10,8),
    IN p_longitud DECIMAL(11,8),
    IN p_superficie_terreno DECIMAL(12,2),
    IN p_superficie_construida DECIMAL(12,2),
    IN p_anio_construccion INT,
    IN p_habitaciones INT,
    IN p_banos INT,
    IN p_caracteristicas TEXT,
    IN p_estado_conservacion VARCHAR(100),
    IN p_situacion_legal VARCHAR(150),
    IN p_disponibilidad VARCHAR(20),
    IN p_precio DECIMAL(15,2),
    IN p_comision DECIMAL(10,2),
    IN p_foto VARCHAR(300),
    IN p_codigo_propietario INT
)
BEGIN
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        RESIGNAL;
    END;

    START TRANSACTION;

    IF NOT EXISTS (SELECT 1 FROM propiedad WHERE codigo_propiedad = p_codigo_propiedad) THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'La propiedad que intenta actualizar no existe.';
    END IF;

    IF NOT EXISTS (SELECT 1 FROM propietario WHERE codigo_propietario = p_codigo_propietario) THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'El propietario indicado no existe.';
    END IF;

    UPDATE propiedad
    SET tipo = p_tipo,
        subtipo = p_subtipo,
        direccion_completa = p_direccion,
        latitud = p_latitud,
        longitud = p_longitud,
        superficie_terreno = p_superficie_terreno,
        superficie_construida = p_superficie_construida,
        anio_construccion = p_anio_construccion,
        habitaciones = p_habitaciones,
        banos = p_banos,
        caracteristicas_destacadas = p_caracteristicas,
        estado_conservacion = p_estado_conservacion,
        situacion_legal = p_situacion_legal,
        disponibilidad = p_disponibilidad,
        precio_solicitado = p_precio,
        comision_aplicable = p_comision,
        foto = p_foto,
        codigo_propietario = p_codigo_propietario
    WHERE codigo_propiedad = p_codigo_propiedad;

    COMMIT;
END //

CREATE PROCEDURE sp_EliminarPropiedad (
    IN p_codigo_propiedad INT
)
BEGIN
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        RESIGNAL;
    END;

    START TRANSACTION;

    IF NOT EXISTS (SELECT 1 FROM propiedad WHERE codigo_propiedad = p_codigo_propiedad) THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'La propiedad que intenta eliminar no existe.';
    END IF;

    DELETE FROM propiedad WHERE codigo_propiedad = p_codigo_propiedad;

    COMMIT;
END //

CREATE PROCEDURE sp_ObtenerPropiedad (
    IN p_codigo_propiedad INT
)
BEGIN
    SELECT
        p.codigo_propiedad, p.tipo, p.subtipo, p.direccion_completa,
        p.latitud, p.longitud, p.superficie_terreno, p.superficie_construida,
        p.anio_construccion, p.habitaciones, p.banos,
        p.caracteristicas_destacadas, p.estado_conservacion, p.situacion_legal,
        p.disponibilidad, p.precio_solicitado, p.comision_aplicable, p.foto,
        p.codigo_propietario,
        pr.nombres_razon_social AS propietario
    FROM propiedad p
    INNER JOIN propietario pr ON p.codigo_propietario = pr.codigo_propietario
    WHERE p.codigo_propiedad = p_codigo_propiedad;
END //

CREATE PROCEDURE sp_ListarPropiedades ()
BEGIN
    SELECT
        p.codigo_propiedad, p.tipo, p.subtipo, p.direccion_completa,
        p.latitud, p.longitud, p.superficie_terreno, p.superficie_construida,
        p.anio_construccion, p.habitaciones, p.banos,
        p.caracteristicas_destacadas, p.estado_conservacion, p.situacion_legal,
        p.disponibilidad, p.precio_solicitado, p.comision_aplicable, p.foto,
        p.codigo_propietario,
        pr.nombres_razon_social AS propietario
    FROM propiedad p
    INNER JOIN propietario pr ON p.codigo_propietario = pr.codigo_propietario
    ORDER BY p.codigo_propiedad;
END //

CREATE PROCEDURE sp_BuscarPropiedades (
    IN p_texto VARCHAR(150)
)
BEGIN
    SELECT
        p.codigo_propiedad, p.tipo, p.subtipo, p.direccion_completa,
        p.latitud, p.longitud, p.superficie_terreno, p.superficie_construida,
        p.anio_construccion, p.habitaciones, p.banos,
        p.caracteristicas_destacadas, p.estado_conservacion, p.situacion_legal,
        p.disponibilidad, p.precio_solicitado, p.comision_aplicable, p.foto,
        p.codigo_propietario,
        pr.nombres_razon_social AS propietario
    FROM propiedad p
    INNER JOIN propietario pr ON p.codigo_propietario = pr.codigo_propietario
    WHERE p.direccion_completa LIKE CONCAT('%', p_texto, '%')
       OR p.tipo LIKE CONCAT('%', p_texto, '%')
       OR p.subtipo LIKE CONCAT('%', p_texto, '%')
       OR p.caracteristicas_destacadas LIKE CONCAT('%', p_texto, '%')
       OR pr.nombres_razon_social LIKE CONCAT('%', p_texto, '%')
    ORDER BY p.codigo_propiedad;
END //

DELIMITER ;
