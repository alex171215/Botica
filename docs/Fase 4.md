ESPECIFICACIÓN TÉCNICA MAESTRA: INTERFAZ GRÁFICA ADMINISTRATIVA (FASE 4)

Este documento sirve como contexto vivo y guía técnica estricta para que las herramientas de IA locales (Antigravity IDE y Open Code) codifiquen la interfaz gráfica de usuario (vista_admin.py) usando la librería customtkinter en Python.

1. CONTEXTO OPERATIVO Y BASE DE DATOS (botica.db)

El sistema cuenta con una arquitectura de datos relacional y consistente, poblada con datos reales de la botica:

Productos_Comerciales e Inventario_Precios: 625 registros vivos. El stock se encuentra sincronizado con el reporte de Illarli.

Historial_Compras_Facturas: 392 registros históricos de compras. Almacena las transacciones cronológicas analizadas automáticamente desde Outlook Classic (facturas de Leterago y Difare).

Principios_Activos: 438 sustancias genéricas indexadas con su respectiva concentración.

Distribuidoras: Catálogo automatizado con el RUC de las casas comerciales emisoras.

Unidades_Medida: Catálogo maestro para el control de empaques (CAJA, UNIDAD, FRASCO, BLÍSTER, AMPOLLA, DOCENA).

2. ESQUEMA DE BASE DE DATOS VIGENTE (SQLITE)

La IA de desarrollo debe tener presente la estructura física de las tablas para comprender las relaciones de datos:

-- 1. Tabla de Unidades de Medida
CREATE TABLE Unidades_Medida (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre_unidad TEXT NOT NULL UNIQUE
);

-- 2. Tabla de Principios Activos
CREATE TABLE Principios_Activos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre_generico TEXT NOT NULL,
    concentracion TEXT NOT NULL
);

-- 3. Tabla de Distribuidoras (Casas Farmacéuticas)
CREATE TABLE Distribuidoras (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre_casa TEXT NOT NULL UNIQUE,
    ruc TEXT,
    correo_contacto TEXT DEFAULT 'N/A'
);

-- 4. Tabla de Productos Comerciales (Medicamentos)
CREATE TABLE Productos_Comerciales (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    codigo_barras TEXT UNIQUE,
    nombre_comercial TEXT NOT NULL,
    presentacion TEXT,
    principio_activo_id INTEGER,
    distribuidora_id INTEGER,
    aplica_iva BOOLEAN DEFAULT 0,
    unidad_compra_id INTEGER DEFAULT 1, -- FK a Unidades_Medida (Default: CAJA)
    unidad_venta_id INTEGER DEFAULT 2,  -- FK a Unidades_Medida (Default: UNIDAD)
    factor_conversion INTEGER DEFAULT 1, -- Cantidad de unidades por empaque
    FOREIGN KEY (principio_activo_id) REFERENCES Principios_Activos(id),
    FOREIGN KEY (distribuidora_id) REFERENCES Distribuidoras(id),
    FOREIGN KEY (unidad_compra_id) REFERENCES Unidades_Medida(id),
    FOREIGN KEY (unidad_venta_id) REFERENCES Unidades_Medida(id)
);

-- 5. Tabla de Inventario y Precios (Sincronizada con el CSV de Illarli)
CREATE TABLE Inventario_Precios (
    producto_comercial_id INTEGER PRIMARY KEY,
    stock_actual INTEGER DEFAULT 0,
    pvp_caja REAL,
    pvf_caja REAL,
    precio_centro_medico REAL,
    estado_logico INTEGER DEFAULT 1, -- 1 = Activo, 0 = Inactivo (Tachado/Eliminado Lógico)
    FOREIGN KEY (producto_comercial_id) REFERENCES Productos_Comerciales(id)
);

-- 6. Tabla de Historial de Compras (Auditoría Financiera y de Caducidad)
CREATE TABLE Historial_Compras_Facturas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    producto_comercial_id INTEGER,
    numero_factura TEXT,
    fecha_compra TEXT,
    lote TEXT,
    fecha_vencimiento TEXT,
    cantidad_facturada INTEGER NOT NULL,
    cantidad_bonificada INTEGER DEFAULT 0,
    porcentaje_descuento REAL DEFAULT 0.0,
    total_pagado_neto REAL NOT NULL,
    costo_unitario_real REAL NOT NULL, -- (total_pagado_neto) / ((cant_facturada + cant_bonificada) * factor_conversion)
    FOREIGN KEY (producto_comercial_id) REFERENCES Productos_Comerciales(id)
);


3. IDENTIDAD VISUAL Y HEURÍSTICAS (UI/UX ESTILO ILLARLI)

Para reducir la curva de aprendizaje y la fatiga cognitiva del personal de farmacia, la interfaz debe imitar el entorno de Illarli, aplicando estrictamente las heurísticas de Nielsen y principios de accesibilidad:

Paleta de Colores y Estilo

Fondo de la Ventana: Gris claro neutro (#F5F6F8) que transmite orden y limpieza médica.

Componentes y Contenedores: Blanco brillante (#FFFFFF) con bordes redondeados sutiles.

Botones Principales y Enfoque: Azul institucional de Illarli (#008CEC).

Indicadores de Alerta / Margen Negativo: Rojo/Naranja de advertencia (#E74C3C).

Tipografía: Sans-serif limpia (ej. Arial, Segoe UI o Helvetica). Datos de tabla a 12px, controles y etiquetas a 13px o 14px en negrita para facilitar la lectura.

Accesibilidad con Lector de Código de Barras (Obligatorio)

Auto-Foco al Inicio: Al abrir la aplicación, el widget de entrada de búsqueda principal debe recibir el foco de entrada automáticamente (entry_busqueda.focus_set()).

Comportamiento del Escáner: El escáner físico de códigos de barras inyecta el código como texto ultra-rápido y envía una tecla de retorno (Enter). La UI debe enlazar el evento <Return> a la caja de texto.

Flujo Manos Libres: Cuando el usuario pasa un producto por el lector, la UI debe capturar el código, llamar al controlador, renderizar el Treeview con los datos de ese producto, borrar el contenido del entry de búsqueda y re-enfocar la caja para que el usuario pueda escanear de inmediato el siguiente medicamento sin tocar el ratón.

Heurística 5: Prevención de Errores (Validación de Margen)

Al cambiar el precio de venta del Centro Médico, el sistema debe contrastar el nuevo valor con el Costo Real Neto Unitario calculado de ese producto. Si el nuevo precio estratégico genera pérdidas (es menor o igual al costo unitario real), la interfaz debe alertar visualmente (pintar el label de advertencia en color rojo #E74C3C o mostrar un messagebox de advertencia) para evitar que la botica trabaje a pérdida de forma accidental.

4. MAQUETACIÓN VISUAL DE LA VENTANA (vista_admin.py)

La interfaz debe dividirse limpiamente en tres zonas visuales usando frames (CTkFrame):

+──────────────────────────────────────────────────────────────────────────────────────────+
|  [FRAME SUPERIOR: BARRA DE BÚSQUEDA Y FILTROS INTERACTIVOS]                             |
|  Buscar: [ Escriba genérico o nombre comercial...     ] [🔍 Buscar]                      |
|  Distribuidora: [Todos           v]  Bonificaciones: [Todos           v]  Orden: [P. CM v]|
+──────────────────────────────────────────────────────────────────────────────────────────+
|  [FRAME CENTRAL: TABLA COMPARATIVA DE PRECIOS Y COSTOS REALES (ttk.Treeview con scroll)] |
|  Código | Producto | Genérico | Stock | Unidad | PVP | PVF | Costo Neto | Precio CM | Bon. |
|  ───────┼──────────┼──────────┼───────┼────────┼─────┼─────┼────────────┼───────────┼──────|
|  43368  | KETOROL. | ALTROM   | 40    | UNIDAD | 5.0 | 4.1 | 3.7500     | 4.20      | SÍ   |
|         |          |          |       |        |     |     |            |           |      |
+──────────────────────────────────────────────────────────────────────────────────────────+
|  [FRAME INFERIOR/LATERAL: CONTROLES CRUD ADMINISTRATIVOS]                                 |
|  [⚡ Sincronizar Correo]   [✏️ Cambiar Precio CM]   [❌ Desactivar Producto]   [➕ Compra Manual] |
+──────────────────────────────────────────────────────────────────────────────────────────+


Columnas Exactas del Treeview

El componente de grilla debe renderizar las siguientes columnas:

Código: codigo_barras

Producto Comercial: nombre_comercial

Principio Activo: nombre_generico

Concentración: concentracion

Distribuidora: nombre_casa

Stock Actual: stock_actual (proviene de Illarli)

Unidad Compra: unidad_compra

Unidad Venta: unidad_venta

Factor Conv.: factor_conversion

Última Compra Costo (PVF): pvf_caja

Costo Unitario Real Neto: El costo promediado neto de la última compra de factura.

Precio Centro Médico: precio_centro_medico (el precio de venta asignado)

Última Bonif.: SÍ o NO

5. CONTRATO DE INTEGRACIÓN CON EL BACKEND (controlador_admin.py)

La vista no debe contener ninguna consulta SQL directa. Toda interacción con la base de datos se realizará importando y consumiendo el archivo controlador_admin.py mediante los siguientes métodos y firmas de funciones:

Contrato 1: Búsqueda Dual, Filtros y Ordenamiento Dinámico

Al presionar "Buscar" o modificar un filtro, la UI debe vaciar el Treeview y repoblarlo invocando:

import controlador_admin

# Captura los valores de los widgets CTk
termino_busqueda = entry_buscar.get().strip()
casa_seleccionada = combo_casas.get() # Debe mapear el ID de la distribuidora
solo_con_bonif = (combo_bonif.get() == "SOLO CON BONIFICACIÓN")

# Valor para el ordenamiento de precios ("ASC", "DESC" o None)
orden_precio = None
if combo_orden.get() == "Precio: Bajo a Alto":
    orden_precio = "ASC"
elif combo_orden.get() == "Precio: Alto a Bajo":
    orden_precio = "DESC"

# Ejecutar la consulta avanzada
medicamentos = controlador_admin.consultar_medicamentos_avanzado(
    termino=termino_busqueda,
    casa_id=id_casa_mapeado,      # Pasar None si selecciona "TODAS"
    solo_bonificados=solo_con_bonif,
    orden_precio=orden_precio
)

# Estructura del array retornado 'medicamentos':
# row[0]: id, row[1]: codigo_barras, row[2]: nombre_comercial, row[3]: nombre_generico, 
# row[4]: concentracion, row[5]: nombre_casa, row[6]: stock_actual, row[7]: pvp_caja, 
# row[8]: pvf_caja, row[9]: precio_centro_medico, row[10]: unidad_compra, row[11]: unidad_venta, 
# row[12]: factor_conversion, row[13]: ultima_bonificacion, row[14]: costo_real_neto


Contrato 2: Ajuste Manual de Precio y Alerta de Pérdida

Cuando el usuario seleccione una fila del Treeview y presione "Cambiar Precio CM", debe abrirse una ventana emergente (CTkInputDialog) para digitar el nuevo valor decimal y llamar a:

producto_id = seleccion_id  # ID de la fila seleccionada
nuevo_precio = float(input_dialog.get_input())

exito, alerta_perdida = controlador_admin.modificar_precio_centro_medico(producto_id, nuevo_precio)

if exito:
    if alerta_perdida:
        # PINTAR ALERTA VISUAL: Mostrar advertencia en rojo / label de alerta
        # "Atención: El precio asignado no genera margen de ganancia."
        pass
    else:
        # Operación normal limpia
        pass


Contrato 3: Eliminación Lógica (Dar de Baja)

Al seleccionar un ítem y dar clic en "Desactivar Producto", el sistema debe pedir confirmación y llamar a:

confirmado = messagebox.askyesno("Confirmar", "¿Está seguro de desactivar este producto de la percha activa?")
if confirmado:
    controlador_admin.dar_de_baja_logica(producto_id_seleccionado)
    # Volver a ejecutar la búsqueda para refrescar y ocultar el ítem


Contrato 4: Inyección Manual de Compras (Farmaenlace / Emergencias)

Cuando se dé clic en "Compra Manual", se debe desplegar un formulario (CTkToplevel) para digitar la compra. Los desplegables de Principios Activos, Distribuidoras y Unidades deben poblarse dinámicamente con las siguientes funciones:

controlador_admin.obtener_cataligo_casas() -> Retorna lista de tuplas (id, nombre_casa)

controlador_admin.obtener_cataligo_genericos() -> Retorna lista de tuplas (id, nombre_generico_concentracion)

controlador_admin.obtener_cataligo_unidades() -> Retorna lista de tuplas (id, nombre_unidad)

Al rellenar el formulario, se debe invocar a:

controlador_admin.registrar_compra_manual(
    codigo_barras=entry_codigo.get(),
    nombre=entry_nombre.get(),
    presentacion=entry_presentacion.get(),
    generico_id=int(combo_genericos.get_id()),
    casa_id=int(combo_casas.get_id()),
    u_compra_id=int(combo_u_compra.get_id()),
    u_venta_id=int(combo_u_venta.get_id()),
    factor=int(entry_factor.get()),
    total_pagado=float(entry_total.get()),
    cant_facturada=int(entry_cant_fac.get()),
    cant_bonificada=int(entry_cant_bon.get()),
    num_factura=entry_num_factura.get(),
    aplica_iva=1 if chk_iva.get() else 0
)


Contrato 5: Ejecución de la Sincronización Automática de Outlook

El botón "Sincronizar Correo" de la UI debe ejecutar en un hilo secundario (para no congelar la GUI principal) la automatización que programamos:

import threading
import automatizar_facturas

def ejecutar_sincro_hilo():
    # Deshabilitar botón de la UI y cambiar texto a "Sincronizando..."
    btn_sincronizar.configure(state="disabled", text="Sincronizando...")
    
    # Ejecutar la automatización de Outlook Classic
    automatizar_facturas.ejecutar_automatizacion()
    
    # Habilitar botón nuevamente y refrescar la búsqueda actual de la pantalla
    btn_sincronizar.configure(state="normal", text="⚡ Sincronizar Correo")
    refrescar_tabla_grilla()

# Enlazar la acción al botón mediante un hilo
btn_sincronizar.configure(command=lambda: threading.Thread(target=ejecutar_sincro_hilo).start())


6. EXTENSIONES IMPLEMENTADAS DURANTE EL DESARROLLO

### 6.1 Pantalla de Login (RF4.x)

Se implementó una pantalla de inicio de sesión que valida credenciales contra la tabla `Usuarios` en la base de datos. La tabla fue agregada a `inicializar_db.py` con los campos:

```sql
CREATE TABLE Usuarios (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    usuario TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    nombre_mostrar TEXT NOT NULL,
    activo INTEGER DEFAULT 1
);
```

Usuario por defecto: `admin` / `admin`.

### 6.2 Trazabilidad de Lotes Activos (RF4.3)

Se modificó `consultar_medicamentos_avanzado()` en `controlador_admin.py` para retornar 2 columnas adicionales:

- `row[15]`: `ultimo_lote` — Lote activo de la última compra registrada.
- `row[16]`: `ultimo_vencimiento` — Fecha de vencimiento del lote activo.

El Treeview ahora incluye las columnas **Lote** y **Vencimiento** (15 columnas totales).

### 6.3 Control de Duplicados en Re-sincronización (RF2.5)

En `automatizar_facturas.py`, antes de insertar en `Historial_Compras_Facturas`, se verifica si ya existe un registro con el mismo `numero_factura` y `producto_comercial_id`. Si existe, se omite el duplicado.

### 6.4 Columnas Reales del Treeview (vista_admin.py)

Las 15 columnas implementadas en el componente visual son:

| # | Columna | Índice en consulta |
|---|---------|--------------------|
| 1 | Código | row[1] |
| 2 | Producto Comercial | row[2] |
| 3 | Principio Activo | row[3] |
| 4 | Concentración | row[4] |
| 5 | Distribuidora | row[5] |
| 6 | Stock | row[6] |
| 7 | Unid. Compra | row[10] |
| 8 | Unid. Venta | row[11] |
| 9 | Factor Conv. | row[12] |
| 10 | PVF | row[8] |
| 11 | Costo Real Neto | row[14] |
| 12 | Precio CM | row[9] |
| 13 | Bonif. | row[13] |
| 14 | Lote | row[15] |
| 15 | Vencimiento | row[16] |

### 6.5 Arquitectura Actual de la GUI

```
vista_admin.py
├── LoginApp (CTk)
│   ├── Campos: usuario, password
│   ├── Validación contra controlador_admin.verificar_login()
│   └── Transición a MainApp al éxito
├── MainApp (CTk)
│   ├── Frame Superior: entry_buscar + combo_casas + combo_bonif + combo_orden + btn_buscar
│   ├── Frame Central: ttk.Treeview con 15 columnas + scrollbars
│   ├── Frame Inferior: btn_sincronizar + btn_precio + btn_desactivar + btn_compra + label_alerta
│   ├── Contrato 1: Búsqueda → controlador_admin.consultar_medicamentos_avanzado()
│   ├── Contrato 2: Precio → CambiarPrecioDialog → controlador_admin.modificar_precio_centro_medico()
│   ├── Contrato 3: Baja → messagebox + controlador_admin.dar_de_baja_logica()
│   ├── Contrato 4: Compra → CompraManualForm → controlador_admin.registrar_compra_manual()
│   └── Contrato 5: Sincro → threading.Thread → automatizar_facturas.ejecutar_automatizacion()
├── CambiarPrecioDialog (CTkToplevel)
│   ├── Entry precio + alerta de margen negativo
│   └── Llamada a modificar_precio_centro_medico()
└── CompraManualForm (CTkToplevel)
    ├── Formulario con entries + comboboxes dinámicos
    └── Llamada a registrar_compra_manual()
```

Fin de la Especificación Técnica. Versión implementada con login, 15 columnas, trazabilidad de lotes, control de duplicados y los 5 contratos de integración.