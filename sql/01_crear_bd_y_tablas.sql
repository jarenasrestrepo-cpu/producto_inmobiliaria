-- =====================================================================
-- 01_crear_bd_y_tablas.sql
-- Base de datos: propiedades_ideales (inmobiliaria)
-- Compatible con MySQL 8.x
--
-- ORDEN DE EJECUCION DE LOS SCRIPTS:
--   01_crear_bd_y_tablas.sql
--   02_datos_prueba.sql
--   03_procedimientos_cliente.sql
--   04_procedimientos_propiedad.sql
--   05_procedimientos_agente.sql
--   06_procedimientos_catalogos.sql
--   07_producto_final.sql
--   08_procedimientos_producto.sql
-- =====================================================================

DROP DATABASE IF EXISTS propiedades_ideales;

CREATE DATABASE propiedades_ideales
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE propiedades_ideales;

-- ---------------------------------------------------------------------
-- TABLAS PRINCIPALES
-- ---------------------------------------------------------------------

CREATE TABLE propietario (
    codigo_propietario INT PRIMARY KEY AUTO_INCREMENT,
    tipo ENUM('PERSONA_FISICA', 'PERSONA_JURIDICA') NOT NULL,
    nombres_razon_social VARCHAR(150) NOT NULL,
    documento_ruc VARCHAR(30) NOT NULL UNIQUE,
    direccion VARCHAR(250),
    telefono VARCHAR(30),
    correo VARCHAR(150),
    datos_bancarios VARCHAR(250),
    forma_contacto_preferida VARCHAR(50),
    observaciones TEXT
);

CREATE TABLE agente (
    codigo_empleado INT PRIMARY KEY AUTO_INCREMENT,
    nombres VARCHAR(100) NOT NULL,
    apellidos VARCHAR(100) NOT NULL,
    documento_identidad VARCHAR(30) NOT NULL UNIQUE,
    fecha_nacimiento DATE,
    direccion VARCHAR(250),
    telefono VARCHAR(30),
    correo VARCHAR(150),
    licencia_profesional VARCHAR(50),
    especializacion VARCHAR(150),
    comision_pactada DECIMAL(10,2),
    evaluacion_desempeno DECIMAL(5,2)
);

CREATE TABLE propiedad (
    codigo_propiedad INT PRIMARY KEY AUTO_INCREMENT,
    tipo ENUM('VIVIENDA', 'COMERCIAL', 'TERRENO', 'INDUSTRIAL') NOT NULL,
    subtipo ENUM('DEPARTAMENTO', 'CASA', 'LOCAL', 'OFICINA'),
    direccion_completa VARCHAR(300) NOT NULL,
    latitud DECIMAL(10,8),
    longitud DECIMAL(11,8),
    superficie_terreno DECIMAL(12,2),
    superficie_construida DECIMAL(12,2),
    anio_construccion YEAR,
    habitaciones INT,
    banos INT,
    caracteristicas_destacadas TEXT,
    estado_conservacion VARCHAR(100),
    situacion_legal VARCHAR(150),
    disponibilidad ENUM('VENTA', 'ALQUILER', 'AMBAS') NOT NULL,
    precio_solicitado DECIMAL(15,2),
    comision_aplicable DECIMAL(10,2),
    foto VARCHAR(300),

    codigo_propietario INT NOT NULL,

    CONSTRAINT fk_propiedad_propietario
        FOREIGN KEY (codigo_propietario)
        REFERENCES propietario(codigo_propietario)
        ON DELETE CASCADE
        ON UPDATE CASCADE
);

CREATE TABLE cliente (
    codigo_cliente INT PRIMARY KEY AUTO_INCREMENT,
    nombres VARCHAR(150) NOT NULL,
    telefono VARCHAR(30),
    correo VARCHAR(150),
    presupuesto_aproximado DECIMAL(15,2),
    zona_interes VARCHAR(150),
    tipo_propiedad_buscada VARCHAR(100),
    caracteristicas_deseadas TEXT,
    urgencia_busqueda VARCHAR(50),
    origen_contacto VARCHAR(100),

    codigo_empleado INT,

    CONSTRAINT fk_cliente_agente
        FOREIGN KEY (codigo_empleado)
        REFERENCES agente(codigo_empleado)
        ON DELETE SET NULL
        ON UPDATE CASCADE
);

CREATE TABLE visita (
    codigo_visita INT PRIMARY KEY AUTO_INCREMENT,
    fecha DATE NOT NULL,
    hora TIME NOT NULL,
    duracion INT,
    interes_mostrado VARCHAR(100),
    observaciones_cliente TEXT,
    proximos_pasos_acordados TEXT,
    seguimiento_posterior TEXT,

    codigo_propiedad INT NOT NULL,
    codigo_cliente INT NOT NULL,
    codigo_empleado INT NOT NULL,

    CONSTRAINT fk_visita_propiedad
        FOREIGN KEY (codigo_propiedad)
        REFERENCES propiedad(codigo_propiedad)
        ON DELETE CASCADE
        ON UPDATE CASCADE,

    CONSTRAINT fk_visita_cliente
        FOREIGN KEY (codigo_cliente)
        REFERENCES cliente(codigo_cliente)
        ON DELETE CASCADE
        ON UPDATE CASCADE,

    CONSTRAINT fk_visita_agente
        FOREIGN KEY (codigo_empleado)
        REFERENCES agente(codigo_empleado)
        ON DELETE CASCADE
        ON UPDATE CASCADE
);

-- ---------------------------------------------------------------------
-- RELACION MAESTRO-DETALLE: venta (maestro) -> detalle_venta (detalle)
-- ---------------------------------------------------------------------

CREATE TABLE venta (
    numero_referencia INT PRIMARY KEY AUTO_INCREMENT,
    fecha DATE NOT NULL,
    precio_final_acordado DECIMAL(15,2) NOT NULL,
    forma_pago VARCHAR(100),
    reserva_recibida DECIMAL(15,2),
    condiciones_especiales TEXT,
    fecha_estimada_escrituracion DATE,
    comisiones_generadas DECIMAL(15,2),
    estado_actual VARCHAR(100),

    codigo_propiedad INT NOT NULL,
    codigo_vendedor INT NOT NULL,
    codigo_comprador INT NOT NULL,

    CONSTRAINT fk_venta_propiedad
        FOREIGN KEY (codigo_propiedad)
        REFERENCES propiedad(codigo_propiedad)
        ON DELETE CASCADE
        ON UPDATE CASCADE,

    CONSTRAINT fk_venta_vendedor
        FOREIGN KEY (codigo_vendedor)
        REFERENCES propietario(codigo_propietario)
        ON DELETE CASCADE
        ON UPDATE CASCADE,

    CONSTRAINT fk_venta_comprador
        FOREIGN KEY (codigo_comprador)
        REFERENCES cliente(codigo_cliente)
        ON DELETE CASCADE
        ON UPDATE CASCADE
);

CREATE TABLE detalle_venta (
    codigo_detalle INT PRIMARY KEY AUTO_INCREMENT,
    numero_referencia INT NOT NULL,
    concepto VARCHAR(200) NOT NULL,
    cantidad INT NOT NULL DEFAULT 1,
    valor_unitario DECIMAL(15,2) NOT NULL,
    subtotal DECIMAL(15,2) GENERATED ALWAYS AS (cantidad * valor_unitario) STORED,

    CONSTRAINT chk_detalle_cantidad CHECK (cantidad > 0),
    CONSTRAINT chk_detalle_valor CHECK (valor_unitario >= 0),

    CONSTRAINT fk_detalle_venta
        FOREIGN KEY (numero_referencia)
        REFERENCES venta(numero_referencia)
        ON DELETE CASCADE
        ON UPDATE CASCADE
);

-- ---------------------------------------------------------------------
-- RESTO DE TABLAS
-- ---------------------------------------------------------------------

CREATE TABLE contrato_alquiler (
    numero_contrato INT PRIMARY KEY AUTO_INCREMENT,
    fecha DATE NOT NULL,
    duracion INT,
    fecha_inicio DATE NOT NULL,
    fecha_fin DATE NOT NULL,
    renta_mensual DECIMAL(15,2) NOT NULL,
    dia_pago INT,
    deposito_garantia DECIMAL(15,2),
    servicios_incluidos TEXT,
    clausulas_especificas TEXT,
    seguros_asociados TEXT,
    inventario TEXT,
    estado VARCHAR(50),

    codigo_propiedad INT NOT NULL,
    codigo_propietario INT NOT NULL,
    codigo_inquilino INT NOT NULL,

    CONSTRAINT fk_contrato_propiedad
        FOREIGN KEY (codigo_propiedad)
        REFERENCES propiedad(codigo_propiedad)
        ON DELETE CASCADE
        ON UPDATE CASCADE,

    CONSTRAINT fk_contrato_propietario
        FOREIGN KEY (codigo_propietario)
        REFERENCES propietario(codigo_propietario)
        ON DELETE CASCADE
        ON UPDATE CASCADE,

    CONSTRAINT fk_contrato_inquilino
        FOREIGN KEY (codigo_inquilino)
        REFERENCES cliente(codigo_cliente)
        ON DELETE CASCADE
        ON UPDATE CASCADE
);

CREATE TABLE campania_marketing (
    codigo_campania INT PRIMARY KEY AUTO_INCREMENT,
    descripcion_promocional TEXT,
    caracteristicas_destacadas TEXT,
    fotografias TEXT,
    videos TEXT,
    planos TEXT,
    duracion INT,
    inversion_realizada DECIMAL(15,2),
    resultados_obtenidos TEXT
);

CREATE TABLE propiedad_campania (
    codigo_propiedad INT NOT NULL,
    codigo_campania INT NOT NULL,
    canales_utilizados VARCHAR(250),

    PRIMARY KEY (codigo_propiedad, codigo_campania),

    CONSTRAINT fk_propiedad_campania_propiedad
        FOREIGN KEY (codigo_propiedad)
        REFERENCES propiedad(codigo_propiedad)
        ON DELETE CASCADE
        ON UPDATE CASCADE,

    CONSTRAINT fk_propiedad_campania_campania
        FOREIGN KEY (codigo_campania)
        REFERENCES campania_marketing(codigo_campania)
        ON DELETE CASCADE
        ON UPDATE CASCADE
);

CREATE TABLE tecnico (
    codigo_tecnico INT PRIMARY KEY AUTO_INCREMENT,
    nombres VARCHAR(100) NOT NULL,
    apellidos VARCHAR(100) NOT NULL,
    documento_identidad VARCHAR(30) UNIQUE,
    especialidad VARCHAR(150),
    telefono VARCHAR(30),
    correo VARCHAR(150)
);

CREATE TABLE inspeccion_tecnica (
    numero_informe INT PRIMARY KEY AUTO_INCREMENT,
    fecha DATE NOT NULL,
    tipo_inspeccion ENUM('GENERAL', 'ESPECIFICA') NOT NULL,
    elementos_revisados TEXT,
    hallazgos TEXT,
    recomendaciones TEXT,
    presupuesto_reparaciones DECIMAL(15,2),
    documentacion_grafica TEXT,
    conclusion_general TEXT,

    codigo_propiedad INT NOT NULL,
    codigo_tecnico INT NOT NULL,

    CONSTRAINT fk_inspeccion_propiedad
        FOREIGN KEY (codigo_propiedad)
        REFERENCES propiedad(codigo_propiedad)
        ON DELETE CASCADE
        ON UPDATE CASCADE,

    CONSTRAINT fk_inspeccion_tecnico
        FOREIGN KEY (codigo_tecnico)
        REFERENCES tecnico(codigo_tecnico)
        ON DELETE CASCADE
        ON UPDATE CASCADE
);

CREATE TABLE documento (
    codigo_documento INT PRIMARY KEY AUTO_INCREMENT,
    tipo ENUM('ESCRITURA', 'CONTRATO', 'CERTIFICADO', 'PLANO') NOT NULL,
    fecha_emision DATE,
    entidad_emisora VARCHAR(150),
    estado_vigencia VARCHAR(50),
    ubicacion_fisica_original VARCHAR(250),
    version_digitalizada VARCHAR(300),
    observaciones_legales TEXT,

    codigo_propiedad INT NOT NULL,

    CONSTRAINT fk_documento_propiedad
        FOREIGN KEY (codigo_propiedad)
        REFERENCES propiedad(codigo_propiedad)
        ON DELETE CASCADE
        ON UPDATE CASCADE
);

CREATE TABLE seguimiento (
    codigo_seguimiento INT PRIMARY KEY AUTO_INCREMENT,
    fecha DATETIME NOT NULL,
    medio_contacto VARCHAR(50),
    descripcion TEXT,
    resultado TEXT,
    proxima_accion TEXT,

    codigo_cliente INT NOT NULL,
    codigo_empleado INT NOT NULL,

    CONSTRAINT fk_seguimiento_cliente
        FOREIGN KEY (codigo_cliente)
        REFERENCES cliente(codigo_cliente)
        ON DELETE CASCADE
        ON UPDATE CASCADE,

    CONSTRAINT fk_seguimiento_agente
        FOREIGN KEY (codigo_empleado)
        REFERENCES agente(codigo_empleado)
        ON DELETE CASCADE
        ON UPDATE CASCADE
);

CREATE TABLE asignacion_propiedad (
    codigo_empleado INT NOT NULL,
    codigo_propiedad INT NOT NULL,
    fecha_asignacion DATE NOT NULL,
    fecha_fin DATE,
    estado_asignacion VARCHAR(50),

    PRIMARY KEY (codigo_empleado, codigo_propiedad),

    CONSTRAINT fk_asignacion_agente
        FOREIGN KEY (codigo_empleado)
        REFERENCES agente(codigo_empleado)
        ON DELETE CASCADE
        ON UPDATE CASCADE,

    CONSTRAINT fk_asignacion_propiedad
        FOREIGN KEY (codigo_propiedad)
        REFERENCES propiedad(codigo_propiedad)
        ON DELETE CASCADE
        ON UPDATE CASCADE
);
