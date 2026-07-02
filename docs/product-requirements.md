# Requisitos del Producto — Sistema Botica

## ¿Qué es este proyecto?
Sistema de gestión de inventario farmacéutico y control de precios para una botica / centro médico. Automatiza la importación de facturas desde Outlook, calcula costos reales netos considerando bonificaciones y factores de conversión, y alerta sobre márgenes negativos para la toma de decisiones estratégicas de precios.

---

## Usuarios del Sistema

- **Administrador / Encargada de Botica**: Gestiona catálogos, precios, importa facturas, monitorea márgenes y toma decisiones de precios competitivos.
- **Farmacéutico / Asistente**: Consulta precios, principios activos y equivalentes genéricos para dispensar al paciente.

---

## Módulo 1: Configuración y Catálogos (CRUD Base)

Este módulo define las pantallas y funciones para que el administrador alimente el sistema mediante listas desplegables, evitando errores de tipeo.

### RF1.1 CRUD de Unidades de Medida
El sistema debe permitir crear, leer, actualizar y eliminar (lógicamente) tipos de unidades (ej. "Caja", "Docena", "Unidad", "Frasco", "Blíster", "Ampolla"). Estas alimentarán los menús desplegables.

### RF1.2 CRUD de Casas Comerciales (Distribuidoras)
El administrador debe poder registrar, editar, consultar y desactivar proveedores (ej. Leterago, Difare, Farmaenlace) incluyendo su RUC y correo de contacto.

### RF1.3 CRUD de Principios Activos (Genéricos)
El sistema permitirá gestionar la lista base de componentes (ej. "Paracetamol", "Diclofenaco") y sus concentraciones (ej. "500mg", "50mg"), unificándolos para evitar duplicados.

### RF1.4 CRUD de Productos Comerciales (Medicamentos)
El sistema debe permitir crear, modificar y dar de baja lógica (estado inactivo) a los productos comerciales.

- **Sub-RF1.4.1**: Al crear un producto, el administrador deberá seleccionar de listas desplegables: el Principio Activo y la Casa Comercial.
- **Sub-RF1.4.2 (Gestión de Unidades — Crucial)**: El formulario obligará a seleccionar una Unidad de Compra (ej. "Caja") y una Unidad de Venta (ej. "Unidad"), e ingresar un Factor de Conversión (ej. 30). Así el sistema sabrá que si la caja cuesta $3.00, cada unidad sale a $0.10.

---

## Módulo 2: Ingesta de Datos y Sincronización (Automatización Back-end)

Este módulo maneja la entrada automática de información financiera y de inventario.

### RF2.1 Sincronización de Stock Base (Illarli)
El sistema leerá el archivo CSV del sistema Illarli para actualizar las cantidades reales en percha y capturar códigos de barras nuevos de forma invisible.

### RF2.2 Extracción de Facturas de Correo
El sistema debe buscar en el correo electrónico las facturas en un rango de fechas determinado, extraer XML directos (Leterago), extraer XML dentro de archivos ZIP (Difare) y preparar el texto de correos planos (Farmaenlace).

### RF2.3 Cálculo de Costo Unitario Real Neto
Al procesar una factura, el sistema debe dividir el Total Neto Pagado entre la Cantidad Comprada + Cantidad Bonificada. Si el producto tiene factor de conversión (compra en cajas, venta en unidades), el sistema dividirá automáticamente ese costo para mostrar el valor unitario final.

### RF2.4 Ordenamiento Cronológico de Precios
El sistema debe priorizar siempre la factura más reciente. Si un medicamento costaba $6 hace un año y $7 ayer, el sistema actualizará el costo base con el valor de $7.

### RF2.5 Control de Duplicados en Re-sincronización
Si la encargada da clic al botón de sincronización de Outlook dos veces el mismo día, el script volvería a leer los mismos correos. El sistema debe validar si el `numero_factura` ya existe en el historial para no duplicar de forma errónea los registros financieros.

### RF2.6 Extracción Automática de IVA desde XML SRI
Al procesar facturas electrónicas SRI, el sistema debe leer el campo `<tarifa>` dentro de `<impuestos>` con código 2 y almacenarlo como `porcentaje_iva` (REAL) en `Productos_Comerciales`. Si el campo está NULL o en 0 y la factura indica IVA > 0, se actualiza automáticamente. Esto reemplaza el antiguo booleano `aplica_iva`.

---

## Módulo 3: Inteligencia de Negocios y Operatividad (Para la Encargada)

Herramientas que utilizará el personal para tomar decisiones y competir con las farmacias externas.

### RF3.1 Búsqueda Dual Inteligente
El buscador principal debe funcionar tanto escribiendo el Nombre Genérico como el Nombre Comercial (ej. buscar "Diclofenaco" o buscar "Berifen" y que arroje todos los equivalentes).

### RF3.2 Comparativa de Precios Transparente
La tabla de resultados debe mostrar claramente: Nombre de la Casa Comercial, PVP (Precio marcado), PVF (Precio de farmacia), Costo Unitario Real (ya calculado) y el Precio del Centro Médico.

### RF3.3 Indicador Visual de Bonificaciones
Una columna o icono que indique con un "Sí / No" si ese producto específico recibió bonificación (regalo) en su última compra.

### RF3.4 Edición Multicampo de Producto
Un botón "Editar Producto" que abre un diálogo modal permitiendo al administrador modificar: stock, concentración por producto, PVF, Precio Venta, fecha de vencimiento, % IVA, y unidades de compra/venta. Al cambiar el Precio Venta, se valida contra el costo real neto (RF3.7).

### RF3.5 Filtros y Ordenamiento Dinámico
La tabla de resultados debe permitir ordenar los productos de "Mayor a Menor precio" (y viceversa), y filtrar para ver solo los productos de una Casa Comercial específica o solo los que tienen bonificación.

### RF3.6 Ingreso Manual de Compras
Una pantalla donde el administrador pueda ingresar los datos de una factura que no se pudo automatizar (como las de Farmaenlace). Deberá usar selectores desplegables para elegir el producto, la casa, la unidad de compra y tipear el valor pagado y la cantidad de regalo.

### RF3.7 Alerta de Margen Negativo o Nulo
Al permitir el RF3.4 (Ajuste Manual de Precio de Venta), la encargada podría digitalizar por error un precio menor al Costo Unitario Real Neto. El sistema debe impedir o alertar visualmente si el precio de venta estratégico genera pérdidas para la botica.

---

## Módulo 4: Seguridad y Auditoría

### RF4.0 Autenticación de Usuarios
El sistema debe contar con una pantalla de inicio de sesión que valide usuario y contraseña contra una tabla `Usuarios` en la base de datos. Solo los usuarios autenticados pueden acceder a la interfaz administrativa.



### RF4.1 Eliminación Lógica (No destructiva)
Cuando un medicamento (como los tachados en el documento de Word de la Dra.) ya no se vaya a usar por caro o no tener rotación, el sistema cambiará su estado a "Inactivo" para que desaparezca de las búsquedas, pero conservará su historial de facturas pasadas para no dañar la contabilidad.

### RF4.2 Registro de Historial de Compras
Toda modificación de inventario mediante facturas debe quedar registrada con su fecha, número de comprobante, lote, caducidad y descuento porcentual informativo para futuras auditorías.

### RF4.3 Trazabilidad de Lotes Activos
Las facturas automáticas inyectan lotes y caducidades en el historial. Para cumplir con las inspecciones de la ARCSA en Ecuador, el buscador operativo de la encargada debe mostrar cuál es el lote y la fecha de vencimiento que está actualmente en percha para evitar dispensar medicina caducada.

### RF4.4 Auto-actualización vía GitHub Releases
El sistema debe poder actualizarse automáticamente cuando el desarrollador publique una nueva versión en GitHub. Al iniciar la aplicación como .exe empaquetado, debe consultar la API pública de GitHub, comparar versiones, y si hay una más reciente, descargar y reemplazar el ejecutable. La base de datos (`botica.db`) nunca debe ser modificada durante la actualización.

---

## Restricciones de Negocio

- El sistema debe funcionar en **Windows** (dependencia COM para Outlook).
- Debe importar datos desde exportaciones **CSV de Illarli** (formato existente).
- Debe procesar **facturas electrónicas SRI** (formato XML ecuatoriano).
- Los costos deben calcularse considerando **bonificaciones (regalos)** y **factores de conversión**.
- Debe cumplir con estándares de **ARCSA** para trazabilidad de lotes y caducidades.

---

## Alcance

### In Scope
- CRUD de unidades de medida, casas comerciales, principios activos y productos comerciales.
- Importación automática de facturas desde Outlook.
- Procesamiento de XML de facturas electrónicas SRI.
- Extracción automática de IVA desde XML SRI (campo `<tarifa>`).
- Control de precios y alertas de margen negativo.
- Búsqueda dual inteligente con filtros dinámicos y ordenamiento por campo+dirección.
- Ingreso manual de compras no automatizadas (con % IVA configurable).
- Trazabilidad de lotes y caducidades (ARCSA).
- Edición multicampo de productos (stock, concentración, PVF, Precio Venta, vencimiento, %IVA, unidades).
- Auto-actualización vía GitHub Releases.

### Out of Scope
- Ventas al público / POS / facturación al cliente.
- Contabilidad general / libros contables.
- Nómina / RRHH.
- E-commerce / tienda online.
- Módulo de recetas médicas.

---

## Métricas de Éxito

- Base de datos con 600+ productos correctamente migrados desde Illarli.
- Costo real neto calculado automáticamente en cada factura procesada.
- Alertas de margen negativo operativas y visuales.
- Sincronización de facturas desde Outlook en menos de 30 segundos.
- Sin duplicados financieros tras re-sincronizaciones.
- Búsqueda dual que retorna resultados en menos de 1 segundo.
- IVA extraído automáticamente desde XML SRI con actualización de `porcentaje_iva` en productos.
- Actualización automática desde GitHub Releases sin intervención manual del usuario ni pérdida de datos.
