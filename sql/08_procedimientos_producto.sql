-- =====================================================================
-- 08_procedimientos_producto.sql
-- Procedimientos almacenados para el producto terminado:
--   - Operación maestro-detalle transaccional (sin transacciones anidadas)
--   - Consulta de operaciones por rango de fechas y detalle
--   - Gestión de usuarios, roles, conceptos y auditoría
--   - Resumen ejecutivo para dashboard
-- Ejecutar DESPUES de 07_producto_final.sql
-- =====================================================================

USE propiedades_ideales;

-- ---------------------------------------------------------------------
-- 1. PROCEDIMIENTOS TRANSACCIONALES DE VENTA (SIN START TRANSACTION)
--    Nota: Se invocan dentro de una única transacción controlada desde
--    Python (DatabaseConnection.ejecutar_transaccion) para evitar
--    commits implícitos en MySQL por transacciones anidadas.
-- ---------------------------------------------------------------------

DROP PROCEDURE IF EXISTS sp_InsertarVentaTx;
DROP PROCEDURE IF EXISTS sp_InsertarDetalleVentaTx;
DROP PROCEDURE IF EXISTS sp_MarcarPropiedadVendidaTx;
DROP PROCEDURE IF EXISTS sp_RegistrarAuditoriaTx;
DROP PROCEDURE IF EXISTS sp_AnularVentaTx;

DELIMITER //

CREATE PROCEDURE sp_InsertarVentaTx (
    IN  p_fecha DATE,
    IN  p_precio_final_acordado DECIMAL(15,2),
    IN  p_forma_pago VARCHAR(100),
    IN  p_reserva_recibida DECIMAL(15,2),
    IN  p_condiciones_especiales TEXT,
    IN  p_fecha_estimada_escrituracion DATE,
    IN  p_comisiones_generadas DECIMAL(15,2),
    IN  p_estado_actual VARCHAR(100),
    IN  p_codigo_propiedad INT,
    IN  p_codigo_vendedor INT,
    IN  p_codigo_comprador INT,
    OUT p_numero_referencia INT
)
BEGIN
    IF NOT EXISTS (SELECT 1 FROM propiedad WHERE codigo_propiedad = p_codigo_propiedad) THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'La propiedad seleccionada no existe.';
    END IF;

    IF NOT EXISTS (SELECT 1 FROM propietario WHERE codigo_propietario = p_codigo_vendedor) THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'El propietario vendedor indicado no existe.';
    END IF;

    IF NOT EXISTS (SELECT 1 FROM cliente WHERE codigo_cliente = p_codigo_comprador) THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'El cliente comprador indicado no existe.';
    END IF;

    IF p_precio_final_acordado <= 0 THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'El total de la venta debe ser mayor que cero.';
    END IF;

    IF p_reserva_recibida IS NOT NULL AND p_reserva_recibida < 0 THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'La reserva recibida no puede ser negativa.';
    END IF;

    IF p_reserva_recibida IS NOT NULL AND p_reserva_recibida > p_precio_final_acordado THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'La reserva recibida no puede superar el total acordado.';
    END IF;

    INSERT INTO venta (
        fecha, precio_final_acordado, forma_pago, reserva_recibida,
        condiciones_especiales, fecha_estimada_escrituracion,
        comisiones_generadas, estado_actual,
        codigo_propiedad, codigo_vendedor, codigo_comprador
    ) VALUES (
        p_fecha, p_precio_final_acordado, p_forma_pago, COALESCE(p_reserva_recibida, 0.00),
        p_condiciones_especiales, p_fecha_estimada_escrituracion,
        COALESCE(p_comisiones_generadas, 0.00), COALESCE(p_estado_actual, 'Completada'),
        p_codigo_propiedad, p_codigo_vendedor, p_codigo_comprador
    );

    SET p_numero_referencia = LAST_INSERT_ID();
END //

CREATE PROCEDURE sp_InsertarDetalleVentaTx (
    IN p_numero_referencia INT,
    IN p_tipo_item VARCHAR(20),
    IN p_codigo_item INT,
    IN p_cantidad INT
)
BEGIN
    DECLARE v_concepto VARCHAR(200);
    DECLARE v_valor_unitario DECIMAL(15,2);
    DECLARE v_vendida TINYINT(1);
    DECLARE v_disponibilidad VARCHAR(20);
    DECLARE v_activo TINYINT(1);

    IF NOT EXISTS (SELECT 1 FROM venta WHERE numero_referencia = p_numero_referencia) THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'La operación de venta maestra no existe.';
    END IF;

    IF p_cantidad IS NULL OR p_cantidad <= 0 THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'La cantidad de cada línea de detalle debe ser mayor que cero.';
    END IF;

    IF p_tipo_item = 'PROPIEDAD' THEN
        SELECT CONCAT('Inmueble: ', direccion_completa),
               COALESCE(precio_solicitado, 0.00),
               vendida,
               disponibilidad
          INTO v_concepto, v_valor_unitario, v_vendida, v_disponibilidad
          FROM propiedad
         WHERE codigo_propiedad = p_codigo_item
         FOR UPDATE;

        IF v_concepto IS NULL THEN
            SIGNAL SQLSTATE '45000'
                SET MESSAGE_TEXT = 'La propiedad incluida en el detalle no existe.';
        END IF;

        IF v_disponibilidad = 'ALQUILER' THEN
            SIGNAL SQLSTATE '45000'
                SET MESSAGE_TEXT = 'La propiedad seleccionada es exclusiva de ALQUILER y no puede venderse.';
        END IF;

        IF v_vendida = 1 THEN
            SIGNAL SQLSTATE '45000'
                SET MESSAGE_TEXT = 'Sin disponibilidad: la propiedad seleccionada ya fue vendida previamente.';
        END IF;

        IF p_cantidad <> 1 THEN
            SIGNAL SQLSTATE '45000'
                SET MESSAGE_TEXT = 'Una propiedad única solo puede facturarse con cantidad igual a 1.';
        END IF;

    ELSEIF p_tipo_item = 'CONCEPTO' THEN
        SELECT concepto, valor_unitario, activo
          INTO v_concepto, v_valor_unitario, v_activo
          FROM concepto_venta
         WHERE codigo_concepto = p_codigo_item;

        IF v_concepto IS NULL THEN
            SIGNAL SQLSTATE '45000'
                SET MESSAGE_TEXT = 'El concepto seleccionado no existe en el catálogo.';
        END IF;

        IF v_activo = 0 THEN
            SIGNAL SQLSTATE '45000'
                SET MESSAGE_TEXT = 'El concepto seleccionado se encuentra inactivo.';
        END IF;
    ELSE
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Tipo de ítem de detalle no reconocido.';
    END IF;

    INSERT INTO detalle_venta (numero_referencia, concepto, cantidad, valor_unitario)
    VALUES (p_numero_referencia, LEFT(v_concepto, 200), p_cantidad, v_valor_unitario);
END //

CREATE PROCEDURE sp_MarcarPropiedadVendidaTx (
    IN p_codigo_propiedad INT
)
BEGIN
    DECLARE v_vendida TINYINT(1);
    DECLARE v_disponibilidad VARCHAR(20);

    SELECT vendida, disponibilidad
      INTO v_vendida, v_disponibilidad
      FROM propiedad
     WHERE codigo_propiedad = p_codigo_propiedad
     FOR UPDATE;

    IF v_disponibilidad IS NULL THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'La propiedad indicada no existe.';
    END IF;

    IF v_disponibilidad = 'ALQUILER' THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Operación rechazada: la propiedad es solo para ALQUILER.';
    END IF;

    IF v_vendida = 1 THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Operación rechazada: la propiedad ya no tiene disponibilidad (vendida).';
    END IF;

    UPDATE propiedad
       SET vendida = 1
     WHERE codigo_propiedad = p_codigo_propiedad;
END //

CREATE PROCEDURE sp_RegistrarAuditoriaTx (
    IN p_usuario_id INT,
    IN p_accion VARCHAR(20),
    IN p_tabla_afectada VARCHAR(60),
    IN p_registro_id INT,
    IN p_detalle TEXT
)
BEGIN
    INSERT INTO auditoria (usuario_id, accion, tabla_afectada, registro_id, detalle)
    VALUES (p_usuario_id, p_accion, p_tabla_afectada, p_registro_id, p_detalle);
END //

CREATE PROCEDURE sp_AnularVentaTx (
    IN p_numero_referencia INT
)
BEGIN
    DECLARE v_estado VARCHAR(100);
    DECLARE v_codigo_propiedad INT;

    SELECT estado_actual, codigo_propiedad
      INTO v_estado, v_codigo_propiedad
      FROM venta
     WHERE numero_referencia = p_numero_referencia
     FOR UPDATE;

    IF v_codigo_propiedad IS NULL THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'La operación de venta indicada no existe.';
    END IF;

    IF v_estado = 'Anulada' THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'La venta ya se encuentra anulada.';
    END IF;

    UPDATE venta
       SET estado_actual = 'Anulada'
     WHERE numero_referencia = p_numero_referencia;

    IF NOT EXISTS (
        SELECT 1 FROM venta
         WHERE codigo_propiedad = v_codigo_propiedad
           AND estado_actual <> 'Anulada'
    ) THEN
        UPDATE propiedad
           SET vendida = 0
         WHERE codigo_propiedad = v_codigo_propiedad;
    END IF;
END //

DELIMITER ;

-- ---------------------------------------------------------------------
-- 2. CONSULTAS DE OPERACIONES (MAESTRO-DETALLE) Y CATALOGOS DE VENTA
-- ---------------------------------------------------------------------

DROP PROCEDURE IF EXISTS sp_ListarVentasPorRangoFechas;
DROP PROCEDURE IF EXISTS sp_ObtenerVentaPorReferencia;
DROP PROCEDURE IF EXISTS sp_ListarDetalleVenta;
DROP PROCEDURE IF EXISTS sp_ListarPropiedadesDisponiblesVenta;
DROP PROCEDURE IF EXISTS sp_ListarPropiedadesParaVentaTodas;
DROP PROCEDURE IF EXISTS sp_ListarPropiedadesConEstado;

DELIMITER //

CREATE PROCEDURE sp_ListarVentasPorRangoFechas (
    IN p_fecha_desde DATE,
    IN p_fecha_hasta DATE
)
BEGIN
    SELECT
        v.numero_referencia,
        v.fecha,
        p.direccion_completa AS propiedad,
        p.tipo AS tipo_propiedad,
        pr.nombres_razon_social AS vendedor,
        c.nombres AS comprador,
        COALESCE(v.forma_pago, '') AS forma_pago,
        COALESCE(v.reserva_recibida, 0.00) AS reserva_recibida,
        COALESCE(v.comisiones_generadas, 0.00) AS comisiones_generadas,
        v.precio_final_acordado,
        COALESCE(v.estado_actual, '') AS estado_actual,
        v.fecha_estimada_escrituracion,
        COALESCE(v.condiciones_especiales, '') AS condiciones_especiales,
        v.codigo_propiedad,
        (SELECT COUNT(*) FROM detalle_venta dv WHERE dv.numero_referencia = v.numero_referencia) AS cantidad_items
    FROM venta v
    INNER JOIN propiedad p ON v.codigo_propiedad = p.codigo_propiedad
    INNER JOIN propietario pr ON v.codigo_vendedor = pr.codigo_propietario
    INNER JOIN cliente c ON v.codigo_comprador = c.codigo_cliente
    WHERE (p_fecha_desde IS NULL OR v.fecha >= p_fecha_desde)
      AND (p_fecha_hasta IS NULL OR v.fecha <= p_fecha_hasta)
    ORDER BY v.fecha DESC, v.numero_referencia DESC;
END //

CREATE PROCEDURE sp_ObtenerVentaPorReferencia (
    IN p_numero_referencia INT
)
BEGIN
    SELECT
        v.numero_referencia,
        v.fecha,
        v.precio_final_acordado,
        COALESCE(v.forma_pago, '') AS forma_pago,
        COALESCE(v.reserva_recibida, 0.00) AS reserva_recibida,
        COALESCE(v.condiciones_especiales, '') AS condiciones_especiales,
        v.fecha_estimada_escrituracion,
        COALESCE(v.comisiones_generadas, 0.00) AS comisiones_generadas,
        COALESCE(v.estado_actual, '') AS estado_actual,
        v.codigo_propiedad,
        p.direccion_completa AS propiedad_direccion,
        p.tipo AS propiedad_tipo,
        COALESCE(p.subtipo, '') AS propiedad_subtipo,
        COALESCE(p.superficie_terreno, 0) AS superficie_terreno,
        COALESCE(p.superficie_construida, 0) AS superficie_construida,
        v.codigo_vendedor,
        pr.nombres_razon_social AS vendedor_nombre,
        pr.documento_ruc AS vendedor_ruc,
        COALESCE(pr.telefono, '') AS vendedor_telefono,
        COALESCE(pr.correo, '') AS vendedor_correo,
        v.codigo_comprador,
        c.nombres AS comprador_nombre,
        COALESCE(c.telefono, '') AS comprador_telefono,
        COALESCE(c.correo, '') AS comprador_correo
    FROM venta v
    INNER JOIN propiedad p ON v.codigo_propiedad = p.codigo_propiedad
    INNER JOIN propietario pr ON v.codigo_vendedor = pr.codigo_propietario
    INNER JOIN cliente c ON v.codigo_comprador = c.codigo_cliente
    WHERE v.numero_referencia = p_numero_referencia;
END //

CREATE PROCEDURE sp_ListarDetalleVenta (
    IN p_numero_referencia INT
)
BEGIN
    SELECT
        codigo_detalle,
        numero_referencia,
        concepto,
        cantidad,
        valor_unitario,
        subtotal
    FROM detalle_venta
    WHERE numero_referencia = p_numero_referencia
    ORDER BY codigo_detalle;
END //

CREATE PROCEDURE sp_ListarPropiedadesDisponiblesVenta ()
BEGIN
    SELECT
        p.codigo_propiedad,
        p.tipo,
        p.subtipo,
        p.direccion_completa,
        p.disponibilidad,
        COALESCE(p.precio_solicitado, 0.00) AS precio_solicitado,
        COALESCE(p.comision_aplicable, 0.00) AS comision_aplicable,
        p.vendida,
        p.foto,
        p.codigo_propietario,
        pr.nombres_razon_social AS propietario
    FROM propiedad p
    INNER JOIN propietario pr ON p.codigo_propietario = pr.codigo_propietario
    WHERE p.vendida = 0
      AND p.disponibilidad IN ('VENTA', 'AMBAS')
    ORDER BY p.codigo_propiedad;
END //

CREATE PROCEDURE sp_ListarPropiedadesParaVentaTodas ()
BEGIN
    SELECT
        p.codigo_propiedad,
        p.tipo,
        p.subtipo,
        p.direccion_completa,
        p.disponibilidad,
        COALESCE(p.precio_solicitado, 0.00) AS precio_solicitado,
        COALESCE(p.comision_aplicable, 0.00) AS comision_aplicable,
        p.vendida,
        p.foto,
        p.codigo_propietario,
        pr.nombres_razon_social AS propietario
    FROM propiedad p
    INNER JOIN propietario pr ON p.codigo_propietario = pr.codigo_propietario
    ORDER BY p.vendida ASC, p.codigo_propiedad ASC;
END //

CREATE PROCEDURE sp_ListarPropiedadesConEstado ()
BEGIN
    SELECT
        p.codigo_propiedad, p.tipo, p.subtipo, p.direccion_completa,
        p.latitud, p.longitud, p.superficie_terreno, p.superficie_construida,
        p.anio_construccion, p.habitaciones, p.banos,
        p.caracteristicas_destacadas, p.estado_conservacion, p.situacion_legal,
        p.disponibilidad, p.precio_solicitado, p.comision_aplicable, p.foto,
        p.vendida,
        p.codigo_propietario,
        pr.nombres_razon_social AS propietario
    FROM propiedad p
    INNER JOIN propietario pr ON p.codigo_propietario = pr.codigo_propietario
    ORDER BY p.codigo_propiedad;
END //

DELIMITER ;

-- ---------------------------------------------------------------------
-- 3. GESTION DE USUARIOS, CONCEPTOS, AUDITORIA Y DASHBOARD
-- ---------------------------------------------------------------------

DROP PROCEDURE IF EXISTS sp_ListarUsuarios;
DROP PROCEDURE IF EXISTS sp_InsertarUsuario;
DROP PROCEDURE IF EXISTS sp_ActualizarUsuarioRolEstado;
DROP PROCEDURE IF EXISTS sp_CambiarPasswordUsuario;
DROP PROCEDURE IF EXISTS sp_ListarTodosConceptosVenta;
DROP PROCEDURE IF EXISTS sp_InsertarConceptoVenta;
DROP PROCEDURE IF EXISTS sp_ActualizarConceptoVenta;
DROP PROCEDURE IF EXISTS sp_ListarAuditoria;
DROP PROCEDURE IF EXISTS sp_ResumenDashboard;

DELIMITER //

CREATE PROCEDURE sp_ListarUsuarios ()
BEGIN
    SELECT codigo_usuario, nombre_usuario, rol, activo, creado_en
    FROM usuario
    ORDER BY codigo_usuario;
END //

CREATE PROCEDURE sp_InsertarUsuario (
    IN  p_nombre_usuario VARCHAR(60),
    IN  p_password_hash BINARY(32),
    IN  p_salt BINARY(16),
    IN  p_iteraciones INT,
    IN  p_rol VARCHAR(20),
    OUT p_codigo_usuario INT
)
BEGIN
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        RESIGNAL;
    END;

    START TRANSACTION;

    IF EXISTS (SELECT 1 FROM usuario WHERE nombre_usuario = p_nombre_usuario) THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'El nombre de usuario ya existe.';
    END IF;

    INSERT INTO usuario (nombre_usuario, password_hash, salt, iteraciones, rol, activo)
    VALUES (p_nombre_usuario, p_password_hash, p_salt, p_iteraciones, p_rol, 1);

    SET p_codigo_usuario = LAST_INSERT_ID();

    COMMIT;
END //

CREATE PROCEDURE sp_ActualizarUsuarioRolEstado (
    IN p_codigo_usuario INT,
    IN p_rol VARCHAR(20),
    IN p_activo TINYINT
)
BEGIN
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        RESIGNAL;
    END;

    START TRANSACTION;

    IF NOT EXISTS (SELECT 1 FROM usuario WHERE codigo_usuario = p_codigo_usuario) THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'El usuario indicado no existe.';
    END IF;

    UPDATE usuario
       SET rol = p_rol,
           activo = p_activo
     WHERE codigo_usuario = p_codigo_usuario;

    COMMIT;
END //

CREATE PROCEDURE sp_CambiarPasswordUsuario (
    IN p_codigo_usuario INT,
    IN p_password_hash BINARY(32),
    IN p_salt BINARY(16),
    IN p_iteraciones INT
)
BEGIN
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        RESIGNAL;
    END;

    START TRANSACTION;

    IF NOT EXISTS (SELECT 1 FROM usuario WHERE codigo_usuario = p_codigo_usuario) THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'El usuario indicado no existe.';
    END IF;

    UPDATE usuario
       SET password_hash = p_password_hash,
           salt = p_salt,
           iteraciones = p_iteraciones
     WHERE codigo_usuario = p_codigo_usuario;

    COMMIT;
END //

CREATE PROCEDURE sp_ListarTodosConceptosVenta ()
BEGIN
    SELECT codigo_concepto, concepto, valor_unitario, activo
    FROM concepto_venta
    ORDER BY codigo_concepto;
END //

CREATE PROCEDURE sp_InsertarConceptoVenta (
    IN  p_concepto VARCHAR(200),
    IN  p_valor_unitario DECIMAL(15,2),
    OUT p_codigo_concepto INT
)
BEGIN
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        RESIGNAL;
    END;

    START TRANSACTION;

    IF EXISTS (SELECT 1 FROM concepto_venta WHERE concepto = p_concepto) THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Ya existe un concepto con ese nombre.';
    END IF;

    INSERT INTO concepto_venta (concepto, valor_unitario, activo)
    VALUES (p_concepto, p_valor_unitario, 1);

    SET p_codigo_concepto = LAST_INSERT_ID();

    COMMIT;
END //

CREATE PROCEDURE sp_ActualizarConceptoVenta (
    IN p_codigo_concepto INT,
    IN p_concepto VARCHAR(200),
    IN p_valor_unitario DECIMAL(15,2),
    IN p_activo TINYINT
)
BEGIN
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        RESIGNAL;
    END;

    START TRANSACTION;

    IF NOT EXISTS (SELECT 1 FROM concepto_venta WHERE codigo_concepto = p_codigo_concepto) THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'El concepto indicado no existe.';
    END IF;

    UPDATE concepto_venta
       SET concepto = p_concepto,
           valor_unitario = p_valor_unitario,
           activo = p_activo
     WHERE codigo_concepto = p_codigo_concepto;

    COMMIT;
END //

CREATE PROCEDURE sp_ListarAuditoria (
    IN p_limite INT
)
BEGIN
    SELECT
        a.codigo_auditoria,
        a.fecha,
        u.nombre_usuario,
        u.rol,
        a.accion,
        a.tabla_afectada,
        a.registro_id,
        a.detalle
    FROM auditoria a
    INNER JOIN usuario u ON a.usuario_id = u.codigo_usuario
    ORDER BY a.codigo_auditoria DESC
    LIMIT p_limite;
END //

CREATE PROCEDURE sp_ResumenDashboard ()
BEGIN
    SELECT
        (SELECT COUNT(*) FROM propiedad) AS total_propiedades,
        (SELECT COUNT(*) FROM propiedad WHERE vendida = 0 AND disponibilidad IN ('VENTA', 'AMBAS')) AS disponibles_venta,
        (SELECT COUNT(*) FROM propiedad WHERE vendida = 1) AS propiedades_vendidas,
        (SELECT COUNT(*) FROM cliente) AS total_clientes,
        (SELECT COUNT(*) FROM agente) AS total_agentes,
        (SELECT COUNT(*) FROM venta WHERE estado_actual <> 'Anulada') AS ventas_activas,
        (SELECT COALESCE(SUM(precio_final_acordado), 0.00) FROM venta WHERE estado_actual <> 'Anulada') AS monto_ventas_activas;
END //

DELIMITER ;
