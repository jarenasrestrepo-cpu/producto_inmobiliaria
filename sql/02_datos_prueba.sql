-- =====================================================================
-- 02_datos_prueba.sql
-- Datos de prueba para propiedades_ideales.
-- Ejecutar DESPUES de 01_crear_bd_y_tablas.sql
-- =====================================================================

SET NAMES utf8mb4;
USE propiedades_ideales;

-- 1. PROPIETARIO (10)
INSERT INTO propietario (tipo, nombres_razon_social, documento_ruc, direccion, telefono, correo, datos_bancarios, forma_contacto_preferida, observaciones) VALUES
('PERSONA_FISICA',  'Juan Pérez Gómez',               '80012345-1', 'Av. Libertador 1234, Asunción',        '+595981123456', 'juan.perez@email.com',           'Banco Itaú - CTA 12345678',         'Correo',   'Propietario puntual y cooperativo.'),
('PERSONA_JURIDICA','Inmobiliaria del Este S.A.',     '80098765-9', 'Mcal. López 567, Asunción',            '+595971987654', 'contacto@inmoeste.com.py',       'Banco Continental - CTA 98765432',  'Teléfono', 'Empresa constructora con múltiples unidades.'),
('PERSONA_FISICA',  'María Elena Benítez',            '4567890-2',  'San Martín 890, Fernando de la Mora',  '+595992345678', 'mbenitez@email.com',             'Banco GNB - CTA 45612378',          'WhatsApp', 'Prefiere llamadas por la tarde.'),
('PERSONA_JURIDICA','Constructora Horizonte S.R.L.',  '80045678-3', 'España 1200, Asunción',                '+595983456789', 'admin@horizonte.com.py',         'Vision Banco - CTA 11223344',       'Correo',   'Vende propiedades a estrenar.'),
('PERSONA_FISICA',  'Carlos Alberto Ruiz',            '1234567-5',  'Aviadores del Chaco 450, Asunción',    '+595972112233', 'carlos.ruiz@email.com',          'Banco Atlas - CTA 55667788',        'WhatsApp', 'Busca reinvertir en terrenos.'),
('PERSONA_FISICA',  'Silvana Duarte Ortega',          '3345678-4',  'Villa Morra, Asunción',                '+595981334455', 'silvana.duarte@email.com',       'Banco Itaú - CTA 22334455',         'Correo',   'Vende por traslado al exterior.'),
('PERSONA_JURIDICA','Grupo Inmobiliario Central S.A.','80055432-7', 'Palma 345, Asunción',                  '+595971445566', 'info@grupocentral.com.py',       'Banco Continental - CTA 33445566',  'Teléfono', 'Administra edificios de departamentos.'),
('PERSONA_FISICA',  'Ramón Escobar Villalba',         '2456789-0',  'Eusebio Ayala 2100, Asunción',         '+595992556677', 'ramon.escobar@email.com',        'Banco GNB - CTA 44556677',          'WhatsApp', 'Dueño de locales comerciales.'),
('PERSONA_JURIDICA','Parque Industrial Capiatá S.A.', '80061234-2', 'Ruta 2 Km 18, Capiatá',               '+595983667788', 'ventas@parqueindustrial.com.py', 'Vision Banco - CTA 55667799',       'Correo',   'Naves industriales y depósitos.'),
('PERSONA_FISICA',  'Gloria Ayala Rojas',             '1987654-3',  'Barrio Jara 560, Asunción',            '+595972778899', 'gloria.ayala@email.com',         'Banco Atlas - CTA 66778800',        'Teléfono', 'Heredó varios terrenos.');

-- 2. AGENTE (10)
INSERT INTO agente (nombres, apellidos, documento_identidad, fecha_nacimiento, direccion, telefono, correo, licencia_profesional, especializacion, comision_pactada, evaluacion_desempeno) VALUES
('Ana Sofía',   'Martínez', '3456789', '1988-05-14', 'Sucre 210, Asunción',        '+595981111222', 'ana.martinez@propiedades.com',    'LIC-2021-001', 'Residencial Lujo',         3.50, 9.20),
('Luis Miguel', 'Acosta',   '4123456', '1990-11-20', 'Brasil 890, Asunción',       '+595971222333', 'luis.acosta@propiedades.com',     'LIC-2022-045', 'Comercial y Oficinas',     4.00, 8.80),
('Carmen Rosa', 'Dávalos',  '2890123', '1982-03-08', 'España 430, San Lorenzo',    '+595992333444', 'carmen.davalos@propiedades.com',  'LIC-2019-012', 'Terrenos y Lotes',         3.00, 9.50),
('Jorge David', 'Rojas',    '5234567', '1995-07-25', 'Artigas 1500, Asunción',     '+595983444555', 'jorge.rojas@propiedades.com',     'LIC-2023-089', 'Alquileres Urbanos',       5.00, 8.50),
('Valeria',     'Giménez',  '3987654', '1992-12-02', 'Aviadores 900, Asunción',    '+595972555666', 'valeria.gimenez@propiedades.com', 'LIC-2020-034', 'Industrial y Logística',   4.50, 9.00),
('Pablo César', 'Núñez',    '4456123', '1987-01-30', 'Tte. Fariña 780, Asunción',  '+595981666777', 'pablo.nunez@propiedades.com',     'LIC-2018-021', 'Residencial Medio',        3.50, 8.90),
('Lorena',      'Cabrera',  '4789012', '1993-09-17', 'Perú 320, Asunción',         '+595971777888', 'lorena.cabrera@propiedades.com',  'LIC-2022-067', 'Oficinas y Coworking',     4.00, 8.70),
('Ricardo',     'Insfrán',  '3654321', '1985-04-05', 'Mariscal Estigarribia 150',  '+595992888999', 'ricardo.insfran@propiedades.com', 'LIC-2017-009', 'Comercial',                4.00, 9.10),
('Daniela',     'Vera',     '5345678', '1996-06-12', 'Yegros 600, Asunción',       '+595983999000', 'daniela.vera@propiedades.com',    'LIC-2024-102', 'Alquileres Residenciales', 5.00, 8.30),
('Federico',    'Samudio',  '4234567', '1989-10-28', 'Iturbe 410, Luque',          '+595972000111', 'federico.samudio@propiedades.com','LIC-2021-055', 'Terrenos y Loteamientos',  3.00, 8.60);

-- 3. PROPIEDAD (10)
INSERT INTO propiedad (tipo, subtipo, direccion_completa, latitud, longitud, superficie_terreno, superficie_construida, anio_construccion, habitaciones, banos, caracteristicas_destacadas, estado_conservacion, situacion_legal, disponibilidad, precio_solicitado, comision_aplicable, foto, codigo_propietario) VALUES
('VIVIENDA',   'DEPARTAMENTO', 'Edificio Panorama, Piso 5, Asunción',  -25.28650000, -57.57590000, 120.00,  110.00, 2020, 3, 2, 'Piscina, balcón con vista panorámica, garaje doble',                 'Excelente', 'Al día, sin gravámenes',                'VENTA',    150000.00,  5250.00, 'imagenes/propiedades/prop_01.jpg', 1),
('COMERCIAL',  'LOCAL',        'Av. Mcal. López 2340, Asunción',       -25.29210000, -57.58120000, 250.00,  200.00, 2018, 0, 2, 'Zona comercial de alto tráfico, frente vidriado, garaje',             'Bueno',     'Escritura pública lista',               'ALQUILER',   2500.00,  1250.00, 'imagenes/propiedades/prop_02.jpg', 2),
('VIVIENDA',   'CASA',         'Barrio Las Lomas, Asunción',           -25.27540000, -57.56890000, 500.00,  350.00, 2015, 4, 5, 'Piscina, quincho, jardín amplio, terraza, garaje para 4 vehículos',   'Excelente', 'Hipotecada (en proceso de cancelación)','VENTA',    350000.00, 12250.00, 'imagenes/propiedades/prop_03.jpg', 3),
('TERRENO',    NULL,           'Fracción Los Laureles, Luque',         -25.26780000, -57.49120000, 1000.00,   0.00, NULL, 0, 0, 'Terreno plano, muralla perimetral, listo para construir',            'Nuevo',     'Títulos listos para transferir',        'VENTA',     45000.00,  1575.00, 'imagenes/propiedades/prop_04.jpg', 4),
('COMERCIAL',  'OFICINA',      'Torre Centro, Piso 10, Asunción',      -25.28200000, -57.63500000,  80.00,   80.00, 2022, 0, 1, 'Oficina amoblada, sala de reuniones, seguridad 24/7',                'Excelente', 'Al día',                                'ALQUILER',   1200.00,   600.00, 'imagenes/propiedades/prop_05.jpg', 5),
('VIVIENDA',   'CASA',         'Barrio Villa Morra, Asunción',         -25.29100000, -57.59300000, 400.00,  280.00, 2012, 4, 3, 'Jardín, terraza, garaje para 2 vehículos, cocina equipada',          'Muy bueno', 'Al día, sin gravámenes',                'VENTA',    220000.00,  7700.00, 'imagenes/propiedades/prop_06.jpg', 6),
('VIVIENDA',   'DEPARTAMENTO', 'Edificio Mburucuyá, Piso 8, Asunción', -25.28900000, -57.60100000,  90.00,   85.00, 2019, 2, 2, 'Balcón, gimnasio en el edificio, seguridad 24/7',                    'Excelente', 'Al día',                                'ALQUILER',    900.00,   450.00, 'imagenes/propiedades/prop_07.jpg', 7),
('COMERCIAL',  'LOCAL',        'Av. España 3100, Asunción',            -25.28000000, -57.60800000, 300.00,  260.00, 2016, 0, 3, 'Esquina estratégica, vidriera amplia, depósito, estacionamiento',    'Bueno',     'Escritura pública lista',               'AMBAS',    180000.00,  6300.00, 'imagenes/propiedades/prop_08.jpg', 8),
('INDUSTRIAL', NULL,           'Ruta 2 Km 18, Capiatá',                -25.35500000, -57.44500000, 5000.00, 3200.00, 2017, 0, 4, 'Nave industrial, grúa puente, acceso para camiones, oficinas',      'Bueno',     'Títulos al día',                        'VENTA',    480000.00, 16800.00, 'imagenes/propiedades/prop_09.jpg', 9),
('TERRENO',    NULL,           'Barrio Jara, Asunción',                -25.29500000, -57.62000000, 800.00,    0.00, NULL, 0, 0, 'Terreno en esquina, todos los servicios, apto para edificio',        'Nuevo',     'Títulos listos para transferir',        'VENTA',     95000.00,  3325.00, 'imagenes/propiedades/prop_10.jpg', 10);

-- 4. CLIENTE (10)
INSERT INTO cliente (nombres, telefono, correo, presupuesto_aproximado, zona_interes, tipo_propiedad_buscada, caracteristicas_deseadas, urgencia_busqueda, origen_contacto, codigo_empleado) VALUES
('Roberto Sosa',             '+595981999888', 'roberto.sosa@email.com',        160000.00, 'Asunción - Centro',         'DEPARTAMENTO', 'Con cochera y balcón',               'Alta',  'Redes Sociales',       1),
('Patricia Mendoza',         '+595971888777', 'patricia.mendoza@email.com',      3000.00, 'Asunción - Villa Morra',    'LOCAL',        'Sobre avenida principal',            'Media', 'Referido',             2),
('Esteban Galeano',          '+595992777666', 'esteban.galeano@email.com',     370000.00, 'Las Lomas / Carmelitas',    'CASA',         'Con piscina y seguridad',            'Alta',  'Sitio Web',            1),
('Claudia Ferreira',         '+595983666555', 'claudia.ferreira@email.com',     50000.00, 'Luque / San Lorenzo',       'TERRENO',      'Zona residencial tranquila',         'Baja',  'Cartel en calle',      3),
('Fernando Torres',          '+595972555444', 'fernando.torres@email.com',       1300.00, 'Asunción - Centro',         'OFICINA',      'Amoblada y con estacionamiento',     'Alta',  'Campaña Publicitaria', 4),
('Lucía Benítez',            '+595981444333', 'lucia.benitez@email.com',       230000.00, 'Villa Morra',               'CASA',         'Jardín y garaje doble',              'Media', 'Referido',             6),
('Diego Ayala',              '+595971333222', 'diego.ayala@email.com',           1000.00, 'Asunción - Centro',         'DEPARTAMENTO', 'Con gimnasio y seguridad',           'Alta',  'Redes Sociales',       9),
('Marta Cabrera',            '+595992222111', 'marta.cabrera@email.com',       190000.00, 'Av. España',                'LOCAL',        'Esquina con vidriera',               'Media', 'Sitio Web',            8),
('Industrias Paraguay S.A.', '+595983111000', 'compras@industriaspy.com.py',    500000.00, 'Capiatá / Ruta 2',          'INDUSTRIAL',   'Nave con grúa y acceso a camiones',  'Alta',  'Referido',             5),
('Andrés Ortiz',             '+595972000999', 'andres.ortiz@email.com',         100000.00, 'Barrio Jara',              'TERRENO',      'Esquina y con servicios',            'Baja',  'Cartel en calle',      NULL);

-- 5. VISITA (10)
INSERT INTO visita (fecha, hora, duracion, interes_mostrado, observaciones_cliente, proximos_pasos_acordados, seguimiento_posterior, codigo_propiedad, codigo_cliente, codigo_empleado) VALUES
('2025-03-10', '10:00:00', 45, 'Alto',  'Le encantó la vista y los acabados del departamento.',        'Enviar propuesta económica formal',          'Llamar el jueves para confirmar',          1,  1,  1),
('2025-03-12', '15:30:00', 60, 'Medio', 'Consulta por disponibilidad de estacionamiento adicional.',   'Verificar con la administración del edificio','Enviar correo con detalles de cocheras',  2,  2,  2),
('2025-03-15', '11:00:00', 90, 'Alto',  'Muy interesado en la zona y las dimensiones del jardín.',     'Coordinar reunión con el propietario',       'Llamar el lunes próximo',                  3,  3,  1),
('2025-03-18', '09:00:00', 30, 'Bajo',  'Prefiere un terreno con mayor superficie verde.',             'Ofrecer opciones alternativas en San Lorenzo','Enviar catálogo por WhatsApp',            4,  4,  3),
('2025-03-20', '14:00:00', 45, 'Alto',  'La oficina cumple con todas las necesidades corporativas.',   'Presentar oferta de alquiler',               'Revisar condiciones con el locador',       5,  5,  4),
('2025-03-22', '10:30:00', 60, 'Alto',  'Le gustó el jardín y la cocina equipada.',                    'Preparar oferta de compra',                  'Llamar para confirmar oferta',             6,  6,  6),
('2025-03-25', '16:00:00', 40, 'Medio', 'Pregunta si se aceptan mascotas pequeñas.',                   'Consultar reglamento del edificio',          'Enviar reglamento por correo',             7,  7,  9),
('2025-03-28', '09:30:00', 50, 'Alto',  'La esquina y la vidriera son ideales para su negocio.',       'Solicitar tasación del local',               'Coordinar con técnico de tasación',        8,  8,  2),
('2025-04-02', '11:00:00', 120,'Alto',  'Recorrió la nave y verificó el funcionamiento de la grúa.',   'Negociar precio y forma de pago',            'Reunión con el propietario la próxima semana', 9, 9, 5),
('2025-04-05', '15:00:00', 35, 'Bajo',  'Le preocupa el tamaño del terreno.',                          'Ofrecer otros terrenos en la zona',          NULL,                                       10, 10, 3);

-- 6. VENTA (10)
INSERT INTO venta (fecha, precio_final_acordado, forma_pago, reserva_recibida, condiciones_especiales, fecha_estimada_escrituracion, comisiones_generadas, estado_actual, codigo_propiedad, codigo_vendedor, codigo_comprador) VALUES
('2025-03-25', 145000.00, 'Contado',                                   10000.00, 'Gastos de transferencia a partes iguales',          '2025-04-25',  5075.00, 'Anulada',            1,  1,  1),
('2025-03-28', 340000.00, 'Financiado - 50% contado, 50% en cuotas',   25000.00, 'Entrega de posesión contra primer pago',            '2025-05-15', 11900.00, 'Anulada',            3,  3,  3),
('2025-04-02',  43000.00, 'Contado',                                    3000.00, 'Ninguna',                                           '2025-04-30',  1505.00, 'Completada',         4,  4,  4),
('2025-04-05', 150000.00, 'Contado',                                   10000.00, 'Incluye muebles empotrados',                        '2025-05-10',  5250.00, 'En proceso',         1,  1,  1),
('2025-04-10', 350000.00, 'Crédito Bancario',                          20000.00, 'Sujeto a aprobación de crédito del comprador',      '2025-06-01', 12250.00, 'Pendiente de firma', 3,  3,  3),
('2025-04-12', 210000.00, 'Contado',                                   15000.00, 'Entrega inmediata de llaves',                       '2025-05-12',  7350.00, 'Completada',         6,  6,  6),
('2025-04-15', 175000.00, 'Financiado - 70% contado, 30% en cuotas',   12000.00, 'Incluye mobiliario comercial',                      '2025-06-15',  6125.00, 'En proceso',         8,  8,  8),
('2025-04-18', 460000.00, 'Crédito Bancario',                          30000.00, 'Sujeto a inspección técnica final',                 '2025-07-01', 16100.00, 'Pendiente de firma', 9,  9,  9),
('2025-04-20',  92000.00, 'Contado',                                    6000.00, 'Ninguna',                                           '2025-05-20',  3220.00, 'Completada',         10, 10, 10),
('2025-02-20',  41000.00, 'Contado',                                    2000.00, 'Comprador desistió antes de firmar',                '2025-03-20',  1435.00, 'Anulada',            4,  4,  10);

-- 7. DETALLE_VENTA (20)
INSERT INTO detalle_venta (numero_referencia, concepto, cantidad, valor_unitario) VALUES
(1,  'Departamento Edificio Panorama',                     1, 140000.00),
(1,  'Mobiliario incluido',                                1,   5000.00),
(2,  'Casa Barrio Las Lomas',                              1, 330000.00),
(2,  'Equipamiento de quincho',                            1,  10000.00),
(3,  'Terreno Fracción Los Laureles',                      1,  42000.00),
(3,  'Muralla perimetral',                                 1,   1000.00),
(4,  'Departamento Edificio Panorama',                     1, 143000.00),
(4,  'Muebles empotrados',                                 1,   7000.00),
(5,  'Casa Barrio Las Lomas',                              1, 340000.00),
(5,  'Equipamiento de piscina y quincho',                  1,  10000.00),
(6,  'Casa Barrio Villa Morra',                            1, 205000.00),
(6,  'Aires acondicionados',                               5,   1000.00),
(7,  'Local Av. España 3100',                              1, 170000.00),
(7,  'Mobiliario comercial',                               1,   5000.00),
(8,  'Nave industrial Ruta 2 Km 18',                       1, 450000.00),
(8,  'Grúa puente instalada',                              1,  10000.00),
(9,  'Terreno Barrio Jara',                                1,  90000.00),
(9,  'Cerramiento perimetral',                             1,   2000.00),
(10, 'Terreno Fracción Los Laureles',                      1,  40000.00),
(10, 'Gastos de mensura',                                  1,   1000.00);

-- 8. CONTRATO_ALQUILER (10)
INSERT INTO contrato_alquiler (fecha, duracion, fecha_inicio, fecha_fin, renta_mensual, dia_pago, deposito_garantia, servicios_incluidos, clausulas_especificas, seguros_asociados, inventario, estado, codigo_propiedad, codigo_propietario, codigo_inquilino) VALUES
('2024-03-01', 12, '2024-03-01', '2025-02-28', 2400.00, 5,  4800.00, 'Agua y expensas comunes',            'No se permiten mascotas de gran tamaño',  'Seguro contra incendios',          'Aire acondicionado (2), luces LED',        'Vencido', 2, 2, 2),
('2025-03-01', 24, '2025-03-01', '2027-02-28', 2500.00, 5,  5000.00, 'Agua y expensas comunes',            'Ajuste anual según IPC',                  'Seguro contra incendios',          'Aire acondicionado (2), luces LED',        'Vigente', 2, 2, 2),
('2023-04-01', 12, '2023-04-01', '2024-03-31', 1100.00, 10, 2200.00, 'Seguridad 24/7 y mantenimiento',    'Uso exclusivo para oficinas comerciales', 'Póliza de caución',                'Escritorios (3), sillas ergonómicas (6)',  'Vencido', 5, 5, 5),
('2025-03-15', 24, '2025-04-01', '2027-03-31', 1200.00, 10, 2400.00, 'Seguridad 24/7 y mantenimiento',    'Uso exclusivo para oficinas comerciales', 'Póliza de caución',                'Escritorios (4), sillas ergonómicas (8)',  'Vigente', 5, 5, 5),
('2024-05-01', 12, '2024-05-01', '2025-04-30',  850.00, 5,  1700.00, 'Expensas',                           'Prohibido subarrendar',                   'Seguro de alquiler',               'Cocina empotrada, horno',                  'Vencido', 7, 7, 9),
('2025-05-01', 12, '2025-05-01', '2026-04-30',  900.00, 5,  1800.00, 'Expensas',                           'Ajuste anual según IPC',                  'Seguro de alquiler',               'Cocina empotrada, horno',                  'Vencido', 7, 7, 7),
('2026-05-01', 24, '2026-05-01', '2028-04-30',  950.00, 5,  1900.00, 'Expensas y mantenimiento',           'Ajuste anual según IPC',                  'Seguro de alquiler',               'Cocina empotrada, horno, cortinas',        'Vigente', 7, 7, 7),
('2024-06-01', 12, '2024-06-01', '2025-05-31', 1700.00, 1,  3400.00, 'Ninguno',                            'Pago puntual los primeros 5 días',        'Seguro de responsabilidad civil',  'Vidriera y depósito',                      'Vencido', 8, 8, 10),
('2025-06-01', 12, '2025-06-01', '2026-05-31', 1800.00, 1,  3600.00, 'Ninguno',                            'Pago puntual los primeros 5 días',        'Seguro de responsabilidad civil',  'Vidriera y depósito',                      'Vencido', 8, 8, 8),
('2026-06-15', 24, '2026-07-01', '2028-06-30', 1900.00, 1,  3800.00, 'Mantenimiento de áreas comunes',     'Prohibido subarrendar',                   'Seguro de responsabilidad civil',  'Vidriera, depósito y letrero luminoso',    'Vigente', 8, 8, 8);

-- 9. TECNICO
INSERT INTO tecnico (nombres, apellidos, documento_identidad, especialidad, telefono, correo) VALUES
('Marcos',  'Villalba', '4512345', 'Estructuras y Construcción',  '+595981234567', 'marcos.villalba@tecnicos.com'),
('Elena',   'Vázquez',  '3890123', 'Instalaciones Eléctricas',    '+595971345678', 'elena.vazquez@tecnicos.com'),
('Gustavo', 'Benítez',  '5123456', 'Plomería y Saneamiento',      '+595992456789', 'gustavo.benitez@tecnicos.com'),
('Silvia',  'Duarte',   '2987654', 'Tasación y Avalúos',          '+595983567890', 'silvia.duarte@tecnicos.com'),
('Hugo',    'Ramírez',  '4321098', 'Arquitectura y Licencias',    '+595972678901', 'hugo.ramirez@tecnicos.com');

-- 10. CAMPANIA_MARKETING
INSERT INTO campania_marketing (descripcion_promocional, caracteristicas_destacadas, fotografias, videos, planos, duracion, inversion_realizada, resultados_obtenidos) VALUES
('Gran lanzamiento de Departamentos Panorama con vistas exclusivas.',     'Vistas panorámicas, diseño moderno',       'foto1.jpg, foto2.jpg',          'video_pano.mp4',  'plano_edificio.pdf', 30, 1500.00, '15 leads calificados, 3 visitas concretadas'),
('Locales comerciales ideales para tu negocio sobre Av. Mcal. López.',    'Alto tráfico vehicular y peatonal',        'local1.jpg, local2.jpg',        'video_local.mp4', 'plano_local.pdf',    45, 2000.00, '8 interesados, 2 contratos en negociación'),
('Casas de lujo en Las Lomas: comodidad y elegancia.',                    'Piscina, seguridad, amplios espacios',     'casa1.jpg, casa2.jpg, casa3.jpg','video_casa.mp4','plano_casa.pdf',     60, 3500.00, '25 leads, 5 visitas programadas'),
('Lotes listos para construir en zona de expansión en Luque.',            'Zona alta, titulación inmediata',          'lote1.jpg',                     'video_lote.mp4',  'plano_lote.pdf',    30,  800.00, '12 interesados, 4 reservas'),
('Oficinas corporativas en Torre Centro totalmente amobladas.',           'Seguridad 24/7, conectividad',             'oficina1.jpg, oficina2.jpg',    'video_ofi.mp4',   'plano_ofi.pdf',     30, 1200.00, '10 leads, 4 visitas realizadas');

-- 11. PROPIEDAD_CAMPANIA
INSERT INTO propiedad_campania (codigo_propiedad, codigo_campania, canales_utilizados) VALUES
(1, 1, 'Instagram, Facebook, Portal Inmobiliario'),
(2, 2, 'Google Ads, LinkedIn, Email Marketing'),
(3, 3, 'Facebook Ads, Revista Local, WhatsApp Business'),
(4, 4, 'Cartel en vía pública, Facebook Marketplace'),
(5, 5, 'LinkedIn, Google Search, Redes Sociales');

-- 12. INSPECCION_TECNICA
INSERT INTO inspeccion_tecnica (fecha, tipo_inspeccion, elementos_revisados, hallazgos, recomendaciones, presupuesto_reparaciones, documentacion_grafica, conclusion_general, codigo_propiedad, codigo_tecnico) VALUES
('2025-02-15', 'GENERAL',    'Instalación eléctrica, sanitaria y estructural',        'Todo en orden, pequeños detalles de pintura',               'Pintar una pared en la sala principal',     250.00, 'fotos_inspeccion_1.pdf',   'Propiedad en excelente estado general',        1, 1),
('2025-02-18', 'ESPECIFICA', 'Tablero eléctrico y tomas de corriente',                'Cableado antiguo en zona trasera',                          'Actualizar llaves termomagnéticas',         600.00, 'fotos_electrica_2.pdf',    'Requiere actualización antes de ocupar',       2, 2),
('2025-02-20', 'GENERAL',    'Estructura, techos, piscina y desagües',                'Filtración menor en una esquina del techo de la galería',   'Impermeabilizar sección afectada',         1200.00, 'fotos_casa_3.pdf',         'Estructura sólida, humedad menor reparable',   3, 3),
('2025-02-22', 'ESPECIFICA', 'Delimitación de mojones y nivelación de suelo',         'Terreno completamente plano y libre de ocupantes',          'Ninguna',                                     0.00, 'plano_topografico_4.pdf',  'Apto para construcción inmediata',             4, 4),
('2025-02-25', 'GENERAL',    'Sistemas de climatización, red y accesos',              'Funcionamiento correcto de aires acondicionados',           'Mantenimiento preventivo anual',            150.00, 'fotos_ofi_5.pdf',          'Listo para uso corporativo',                   5, 5);

-- 13. DOCUMENTO
INSERT INTO documento (tipo, fecha_emision, entidad_emisora, estado_vigencia, ubicacion_fisica_original, version_digitalizada, observaciones_legales, codigo_propiedad) VALUES
('ESCRITURA',   '2020-05-10', 'Escribanía Pública Central',                  'Vigente', 'Archivo Central - Caja 12',   '/digital/docs/escritura_prop_1.pdf',    'Libre de gravámenes e inhibiciones',    1),
('CONTRATO',    '2018-03-15', 'Municipalidad de Asunción',                   'Vigente', 'Oficina Legal - Carpeta 3',   '/digital/docs/contrato_local_2.pdf',    'Habilitación comercial al día',         2),
('CERTIFICADO', '2015-08-20', 'Registro General de Inmuebles',               'Vigente', 'Caja de Seguridad 4',         '/digital/docs/certificado_casa_3.pdf',  'Hipoteca en proceso de cancelación',    3),
('PLANO',       '2023-01-10', 'Dirección de Obras Municipales',              'Vigente', 'Archivo Técnico',             '/digital/docs/plano_lote_4.pdf',        'Aprobado sin observaciones',            4),
('CERTIFICADO', '2022-11-05', 'Dirección General de los Registros Públicos', 'Vigente', 'Legajo Corporativo 5',        '/digital/docs/certificado_ofi_5.pdf',   'Inscrito correctamente',                5);

-- 14. SEGUIMIENTO
INSERT INTO seguimiento (fecha, medio_contacto, descripcion, resultado, proxima_accion, codigo_cliente, codigo_empleado) VALUES
('2025-03-02 10:30:00', 'WhatsApp',           'Consulta inicial sobre disponibilidad de departamentos en el centro.', 'Interesado, se agendó visita',      'Realizar visita el 10 de marzo',                        1, 1),
('2025-03-05 14:15:00', 'Llamada telefónica', 'Preguntó por requisitos para alquiler de local comercial.',            'Dudas aclaradas',                  'Enviar PDF con requisitos detallados',                  2, 2),
('2025-03-08 11:00:00', 'Correo electrónico', 'Envío de opciones de casas en zona residencial.',                      'Solicitó agendar visita',          'Coordinar visita para el 15 de marzo',                  3, 1),
('2025-03-12 16:45:00', 'WhatsApp',           'Consulta sobre terrenos en Luque.',                                    'Busca financiamiento propio',      'Contactar con propietario para opciones de financiación',4, 3),
('2025-03-15 09:30:00', 'Visita presencial',  'Reunión en oficina para ver planos de oficinas corporativas.',         'Muy receptivo',                    'Enviar propuesta comercial formal',                     5, 4);

-- 15. ASIGNACION_PROPIEDAD
INSERT INTO asignacion_propiedad (codigo_empleado, codigo_propiedad, fecha_asignacion, fecha_fin, estado_asignacion) VALUES
(1, 1, '2025-01-10', NULL, 'Activa'),
(2, 2, '2025-01-15', NULL, 'Activa'),
(1, 3, '2025-01-20', NULL, 'Activa'),
(3, 4, '2025-02-01', NULL, 'Activa'),
(4, 5, '2025-02-05', NULL, 'Activa');
