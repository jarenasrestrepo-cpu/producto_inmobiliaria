-- Ejecutar DESPUES de 01_crear_bd_y_tablas.sql a 06_procedimientos_catalogos.sql.
-- No elimina ni recrea la base de datos.
USE propiedades_ideales;

CREATE TABLE IF NOT EXISTS usuario (
    codigo_usuario INT AUTO_INCREMENT PRIMARY KEY,
    nombre_usuario VARCHAR(60) NOT NULL UNIQUE,
    password_hash BINARY(32) NOT NULL,
    salt BINARY(16) NOT NULL,
    iteraciones INT NOT NULL DEFAULT 310000,
    rol ENUM('ADMINISTRADOR','OPERADOR') NOT NULL,
    activo TINYINT(1) NOT NULL DEFAULT 1,
    creado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- Catalogo de conceptos adicionales. El precio unitario nunca se digita en la venta:
-- se consulta desde este catalogo; la propiedad toma precio_solicitado.
ALTER TABLE propiedad ADD COLUMN vendida TINYINT(1) NOT NULL DEFAULT 0;

-- Conserva el estado de las ventas históricas no anuladas.
UPDATE propiedad p SET vendida=1
WHERE EXISTS (SELECT 1 FROM venta v WHERE v.codigo_propiedad=p.codigo_propiedad
              AND v.estado_actual <> 'Anulada');

-- Registro disponible para probar el flujo maestro-detalle con el usuario operador.
INSERT INTO propiedad (tipo,subtipo,direccion_completa,disponibilidad,precio_solicitado,comision_aplicable,codigo_propietario)
SELECT 'VIVIENDA','CASA','Propiedad de demostración - venta disponible','VENTA',125000.00,3750.00,2
FROM propietario WHERE codigo_propietario=2
  AND NOT EXISTS (SELECT 1 FROM propiedad WHERE direccion_completa='Propiedad de demostración - venta disponible')
LIMIT 1;

CREATE TABLE IF NOT EXISTS auditoria (
    codigo_auditoria BIGINT AUTO_INCREMENT PRIMARY KEY,
    usuario_id INT NOT NULL,
    accion VARCHAR(20) NOT NULL,
    tabla_afectada VARCHAR(60) NOT NULL,
    registro_id INT NOT NULL,
    detalle TEXT,
    fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_auditoria_usuario FOREIGN KEY(usuario_id) REFERENCES usuario(codigo_usuario)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS concepto_venta (
    codigo_concepto INT AUTO_INCREMENT PRIMARY KEY,
    concepto VARCHAR(200) NOT NULL UNIQUE,
    valor_unitario DECIMAL(15,2) NOT NULL,
    activo TINYINT(1) NOT NULL DEFAULT 1,
    CONSTRAINT chk_concepto_precio CHECK (valor_unitario >= 0)
) ENGINE=InnoDB;

INSERT IGNORE INTO concepto_venta (codigo_concepto, concepto, valor_unitario) VALUES
(1,'Gastos administrativos',150.00),
(2,'Estudio de títulos',250.00),
(3,'Avalúo comercial',300.00),
(4,'Trámite documental',100.00);

-- Credenciales demostrativas: admin / Admin123* ; operador / Operador123*
-- Hash PBKDF2-HMAC-SHA256, 310000 iteraciones, sal aleatoria de 16 bytes.
INSERT IGNORE INTO usuario (nombre_usuario,password_hash,salt,iteraciones,rol) VALUES
('admin', UNHEX('473b79d9502ddcad259be4d66342a64078945d05bcc5ed7bae69eae550fd4932'), UNHEX('6ad6b49722d3a868bcad88585ace9b16'),310000,'ADMINISTRADOR'),
('operador',UNHEX('0421e78ebd4c4768a47424f643120326cb2d6fd029786785572d07a739070cff'),UNHEX('8077b151683d19adf626c9e13c1d2553'),310000,'OPERADOR');

DELIMITER $$
DROP PROCEDURE IF EXISTS sp_ObtenerUsuarioLogin$$
CREATE PROCEDURE sp_ObtenerUsuarioLogin(IN p_usuario VARCHAR(60))
BEGIN
    SELECT codigo_usuario,nombre_usuario,password_hash,salt,iteraciones,rol,activo
    FROM usuario WHERE nombre_usuario=p_usuario LIMIT 1;
END$$

DROP PROCEDURE IF EXISTS sp_ListarConceptosVenta$$
CREATE PROCEDURE sp_ListarConceptosVenta()
BEGIN
    SELECT codigo_concepto,concepto,valor_unitario FROM concepto_venta
    WHERE activo=1 ORDER BY concepto;
END$$
DELIMITER ;
