# Sistema Inmobiliario — Propiedades Ideales S.A.

Aplicación de escritorio en Python (Tkinter + patrón MVC + MySQL con procedimientos almacenados) para la gestión integral de ventas inmobiliarias.

## Características Implementadas

1. **Operación Maestro-Detalle Transaccional (`venta` + `detalle_venta` + `propiedad.vendida` + `auditoria`)**:
   - Encabezado de venta con selección de propiedad, vendedor automático, comprador, fecha, forma de pago, reserva y condiciones.
   - Líneas de detalle dinámicas (propiedad y conceptos adicionales desde `concepto_venta`).
   - Los valores unitarios se consultan siempre desde la base de datos (no se digitan).
   - Subtotal, impuestos (si aplican) y total calculados en el Modelo (`VentaModel.calcular_totales`).
   - Transacción atómica controlada desde `DatabaseConnection.ejecutar_transaccion` (sin transacciones anidadas en los procedimientos internos) con `COMMIT` al finalizar o `ROLLBACK` automático ante cualquier error.
2. **Consulta de Operaciones**:
   - Listado filtrado por rango de fechas (`sp_ListarVentasPorRangoFechas`).
   - Visualización de líneas de detalle al seleccionar cualquier venta.
3. **Exportación PDF y Excel**:
   - Comprobante PDF profesional con logotipo (`assets/logo_empresa.png`), datos de la empresa, operación, tabla de detalle y totales (`ReportLab`).
   - Reporte Excel (`.xlsx`) filtrado por fechas con encabezados en negrita, columnas en formato moneda y fila de total con fórmula `=SUM(...)` (`OpenPyXL`).
   - Selección de ruta de guardado mediante `filedialog.asksaveasfilename`.
4. **Usuarios, Contraseñas Seguras y Roles**:
   - Contraseñas cifradas con `hashlib.pbkdf2_hmac('sha256', ...)` con sal aleatoria de 16 bytes (`os.urandom(16)`) y 310,000 iteraciones.
   - Pantalla de inicio de sesión previa a la ventana principal.
   - Control de acceso estricto por roles (`ADMINISTRADOR` y `OPERADOR`): los módulos o botones no permitidos no se muestran al usuario.

## Usuarios de Prueba (en `sql/07_producto_final.sql`)

| Usuario | Contraseña | Rol | Permisos |
| :--- | :--- | :--- | :--- |
| `admin` | `Admin123*` | `ADMINISTRADOR` | Acceso total (Ventas, Consulta, Reportes, Anular, Propiedades, Clientes, Agentes, Usuarios, Precios, Auditoría) |
| `operador` | `Operador123*` | `OPERADOR` | Panel General, Nueva Venta (Maestro-Detalle), Consulta de Ventas y Exportación PDF/Excel |

## Despliegue de la Base de Datos

1. Configure `.env` con sus credenciales de MySQL (puede usar `.env.example` como base).
2. Ejecute los scripts de la carpeta `sql/` en orden (`01` a `08`), o ejecute directamente:

```bash
.venv\Scripts\python.exe -m utils.inicializar_bd
```

## Ejecución de la Aplicación y Pruebas

```bash
# Iniciar la aplicación
.venv\Scripts\python.exe main.py

# Ejecutar pruebas
.venv\Scripts\python.exe -m unittest discover -s tests -v
```
