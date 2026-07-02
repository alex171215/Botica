# Contratos de Diseño — Sistema Botica

## Reglas de Capas

- **Capa Vista (`vista_admin.py`)** puede llamar a **Capa Controlador (`controlador_admin.py`)** únicamente.
- **Capa Controlador (`controlador_admin.py`)** puede llamar a **Capa de Datos (`botica.db` vía sqlite3)** y a utilerías estándar (re, datetime, csv, etc.).
- **Capa de Datos (`botica.db`)** no debe importar ni la Capa Vista ni la Capa Controlador.
- **Scripts de inicialización** (`inicializar_db.py`, `cargar_datos_iniciales.py`, `actualizar_esquema_db.py`) pueden acceder a la base de datos directamente, pero no deben contener lógica de negocio duplicada de `controlador_admin.py`.
- **Scripts de automatización** (`automatizar_facturas.py`, `procesar_factura_xml.py`) escriben directamente en la DB, pero no deben contener lógica de presentación ni de UI.

## Reglas de Dependencias

- `vista_admin.py` → `controlador_admin.py`, `automatizar_facturas.py`, `actualizador.py`, `tkcalendar`, `customtkinter`, `tkinter.ttk`
- `controlador_admin.py` → `sqlite3`, `datetime` (sin dependencia de UI)
- `automatizar_facturas.py` → `win32com`, `xml.etree.ElementTree`, `zipfile`, `dotenv`
- `cargar_datos_iniciales.py` → `csv`, `re`, `sqlite3`
- `actualizador.py` → `json`, `os`, `subprocess`, `sys`, `urllib.request`, `tkinter.messagebox`

## Reglas de Determinismo

- La composición de la aplicación se centraliza en **`controlador_admin.py`**.
- Las funciones del controlador deben ser **explícitas en parámetros y valores de retorno**. Sin efectos secundarios ocultos.
- Las funciones de la vista (`vista_admin.py`) no deben modificar estado global ni Cachear datos del controlador.
- Los cálculos financieros deben ser **determinísticos**: mismo input → mismo output. No deben depender de estado externo (hora actual, archivos temporales, etc.).

## Reglas de Cálculos Financieros

- **Costo Unitario Real Neto:**

```
costo_unitario_real = total_pagado_neto / ((cantidad_facturada + cantidad_bonificada) * factor_conversion)
```

- **Margen:**

```
margen = precio_venta - costo_unitario_real
```

- **Alerta de pérdida:** Si `precio_venta < costo_unitario_real`, el sistema debe alertar visualmente.
- **Orden cronológico:** Ante múltiples facturas del mismo producto, siempre se usa la más reciente (`fecha_compra`).

---

## Reglas de UI/UX (Interfaz Gráfica)

### Paleta de Colores

| Elemento | Color | Uso |
|----------|-------|-----|
| Fondo ventana | `#F5F6F8` | Gris claro neutro, fondo principal |
| Componentes | `#FFFFFF` | Frames, contenedores, diálogos |
| Botones y foco | `#008CEC` | Azul institucional primario |
| Alerta de pérdida | `#E74C3C` | Rojo cuando margen < 0 |
| Tipografía | Arial / Segoe UI | Tabla 11px, etiquetas 12px bold, títulos 14px bold |

### Accesibilidad con Lector de Código de Barras

- **Auto-foco al inicio:** `entry_buscar.focus_set()` al cargar MainFrame.
- **Comportamiento escáner:** El escáner inyecta código + Enter. La UI enlaza `<Return>` a `_realizar_busqueda()`.
- **Flujo manos libres:** Tras escanear, se muestran resultados, se limpia el entry y se re-enfoca para el siguiente escaneo.

### Prevención de Errores (RF3.7)

Al cambiar `precio_venta`, se compara contra `costo_unitario_real`. Si `precio_venta < costo_unitario_real`, se pinta label de alerta en rojo (`#E74C3C`).

### Sanitización de Entradas

Todo `CTkEntry` usa `validate="key"` con una de estas 3 funciones:

| Función | Permite | Campos típicos |
|---------|---------|----------------|
| `_validar_entero(d, P)` | Dígitos, signo `-`, vacío | Stock, Cantidad Facturada, Factor Conversión |
| `_validar_decimal(d, P)` | Dígitos, punto `.`, signo `-`, vacío | PVF, Precio Venta, Total Pagado, % IVA |
| `_validar_texto(d, P)` | Todo excepto `< > " ' \ ;` | Nombre, Código, Presentación, Búsqueda |

### Auto-búsqueda en Combos

Todos los combos de filtro usan `command=lambda c: self._realizar_busqueda()`. No se usa `<<ComboboxSelected>>` porque es incompatible con `CTkComboBox`.

---

## Contratos de Integración (Funciones del Controlador)

### Contrato 1: Búsqueda Dual, Filtros y Ordenamiento

**Disparadores (cualquiera ejecuta `_realizar_busqueda()`):**
- KeyRelease en `entry_buscar` → debounce 300ms (`after_cancel` + `after`)
- Cambio en `combo_casas`, `combo_bonif`, `combo_ordenar_por`, `combo_direccion` → `command=`
- Enter en `entry_buscar` → `<Return>` binding

```python
def consultar_medicamentos_avanzado(
    termino="",                    # Búsqueda por nombre comercial o genérico
    casa_id=None,                  # ID de distribuidora (None = todas)
    solo_bonificados=False,        # Solo productos con bonificación
    orden_campo=None,              # "PVF" | "Precio CM" | "Costo Real Neto" | "Stock" | None
    orden_direccion=None           # "ASC" | "DESC" | None
) -> list[tuple]:
```

**Llamada desde la vista:**

```python
termino = entry_buscar.get().strip()
casa_texto = combo_casas.get()
casa_id = casas_dict.get(casa_texto, None) if casa_texto != "TODAS" else None
solo_bonif = (combo_bonif.get() == "SOLO CON BONIFICACION")
orden_campo = combo_ordenar_por.get()
if orden_campo == "Por defecto":
    orden_campo = None; orden_direccion = None
else:
    orden_direccion = "ASC" if combo_direccion.get() == "Ascendente" else "DESC"

resultados = ctrl.consultar_medicamentos_avanzado(
    termino=termino, casa_id=casa_id,
    solo_bonificados=solo_bonif,
    orden_campo=orden_campo, orden_direccion=orden_direccion
)
```

**Retorna** 18 columnas (índices 0-17):

| Índice | Columna | Origen SQL | Visible? |
|--------|---------|------------|----------|
| 0 | id | p.id | No (PK interno) |
| 1 | codigo_barras | p.codigo_barras | Treeview #1 |
| 2 | nombre_comercial | p.nombre_comercial | Treeview #2 |
| 3 | nombre_generico | gen.nombre_generico | Treeview #3 |
| 4 | concentracion | `COALESCE(inv.concentracion_producto, gen.concentracion)` | Treeview #4 |
| 5 | nombre_casa | d.nombre_casa | Treeview #5 |
| 6 | stock_actual | inv.stock_actual | Treeview #6 |
| 7 | pvp_caja | inv.pvp_caja | Treeview #7 |
| 8 | pvf_caja | inv.pvf_caja | Treeview #10 |
| 9 | precio_centro_medico | inv.precio_centro_medico | Treeview #12 (Precio Venta) |
| 10 | unidad_compra | u_compra.nombre_unidad | Treeview #8 |
| 11 | unidad_venta | u_venta.nombre_unidad | Treeview #9 |
| 12 | factor_conversion | p.factor_conversion | No (cálculo interno) |
| 13 | ultima_bonificacion | Subquery: `SÍ` si cantidad_bonificada > 0 | Treeview #13 |
| 14 | costo_real_neto | Subquery: último costo_unitario_real | Treeview #11 |
| 15 | ultimo_lote | Subquery: último lote de compra | Treeview #14 |
| 16 | vencimiento_mostrar | `COALESCE(inv.fecha_vencimiento, subquery vencimiento)` | Treeview #15 |
| 17 | porcentaje_iva | p.porcentaje_iva | No (en EditarProductoDialog) |

**Ordenamiento dinámico:** Usa `MAPA_CAMPOS = {"PVF": "inv.pvf_caja", "Precio CM": "inv.precio_centro_medico", "Costo Real Neto": "costo_real_neto", "Stock": "inv.stock_actual"}`. Si `orden_campo` es None, ordena por `p.nombre_comercial ASC`. El combo de dirección se deshabilita cuando "Por defecto".

**Filtro SQL adicional:** `WHERE inv.estado_logico = 1` (solo activos). Búsqueda dual con `LIKE %termino%` sobre `nombre_comercial` y `nombre_generico`.

---

### Contrato 2: Edición Multicampo de Producto (EditarProductoDialog)

Se abre al presionar "Editar Producto" en el frame inferior. Es un `CTkToplevel` con `CTkScrollableFrame`.

**Campos del formulario:**
- Stock → `_validar_entero`
- Concentración (producto) → `_validar_texto`
- PVF → `_validar_decimal`
- Precio Venta → `_validar_decimal`
- Fecha Vencimiento → `DateEntry` (tkcalendar, `date_pattern="yyyy-mm-dd"`)
- % IVA → `_validar_decimal`
- Unidad de Compra → `CTkComboBox` (catálogo)
- Unidad de Venta → `CTkComboBox` (catálogo)

```python
def actualizar_producto(
    producto_id,                   # ID del producto
    stock=None,                    # int
    concentracion=None,            # str (override por producto, columna concentracion_producto)
    u_compra_id=None,              # FK a Unidades_Medida
    u_venta_id=None,               # FK a Unidades_Medida
    pvf=None,                      # float (PVF, columna pvf_caja)
    precio_cm=None,                # float → delega a modificar_precio_centro_medico()
    fecha_vencimiento=None,        # str "YYYY-MM-DD" (columna fecha_vencimiento)
    porcentaje_iva=None,           # float (columna porcentaje_iva en Productos_Comerciales)
) -> bool:
```

**Llamada desde EditarProductoDialog:**

```python
ctrl.actualizar_producto(
    producto_id=self.producto_id,
    stock=stock_int,
    concentracion=concentracion_str,
    u_compra_id=u_compra_id,
    u_venta_id=u_venta_id,
    pvf=pvf_float,
    precio_cm=precio_venta_float,     # delega a modificar_precio_centro_medico()
    fecha_vencimiento=fecha_str,
    porcentaje_iva=iva_float,
)
```

**Internamente:**
1. Prepara `UPDATE Inventario_Precios SET ... WHERE producto_comercial_id = ?` para campos: stock, concentracion, pvf, fecha_vencimiento.
2. Prepara `UPDATE Productos_Comerciales SET ... WHERE id = ?` para campos: unidad_compra, unidad_venta, porcentaje_iva.
3. Solo incluye campos no-None. Ejecuta en una transacción (commit al final).
4. Si `precio_cm` no es None, delega en `modificar_precio_centro_medico()` que valida margen contra `costo_unitario_real` (RF3.7) y retorna `alerta_perdida`. La vista pinta el label de alerta en rojo `#E74C3C`.

---

### Contrato 3: Eliminación Lógica

```python
def dar_de_baja_logica(producto_id) -> None:
```

Cambia `Inventario_Precios.estado_logico = 0`. Nunca hace DELETE.

---

### Contrato 4: Compra Manual (CompraManualForm)

Se abre al presionar "Compra Manual". `CTkToplevel` con `CTkScrollableFrame`.

**Campos del formulario:**
- Código de Barras, Nombre Comercial, Presentación, N° Factura → `_validar_texto`
- Total Pagado Neto, % IVA → `_validar_decimal`
- Cantidad Facturada, Cantidad Bonificada, Factor Conversión → `_validar_entero`
- Principio Activo → `ttk.Combobox` con `height=15` (scroll nativo para 438 opciones)
- Distribuidora, Unidad Compra, Unidad Venta → `CTkComboBox`

**Catálogos:**

```python
casas = ctrl.obtener_cataligo_casas()       # → list[tuple(id, nombre_casa)]
genericos = ctrl.obtener_cataligo_genericos() # → list[tuple(id, nombre_generico_concentracion)]
unidades = ctrl.obtener_cataligo_unidades()   # → list[tuple(id, nombre_unidad)]
```

```python
def registrar_compra_manual(
    codigo_barras, nombre, presentacion,
    generico_id, casa_id, u_compra_id, u_venta_id, factor,
    total_pagado, cant_facturada, cant_bonificada, num_factura,
    aplica_iva=0,                  # 1 si porcentaje_iva > 0 (derivado, legacy)
    porcentaje_iva=0               # REAL, default 0%
) -> None:
```

**Llamada desde CompraManualForm:**

```python
ctrl.registrar_compra_manual(
    codigo_barras=get_text("entry_codigo"),
    nombre=get_text("entry_nombre"),
    presentacion=get_text("entry_presentacion"),
    generico_id=self.genericos.get(combo_generico.get(), 1),
    casa_id=self.casas.get(combo_casa.get(), 1),
    u_compra_id=self.unidades.get(combo_u_compra.get(), 1),
    u_venta_id=self.unidades.get(combo_u_venta.get(), 1),
    factor=int(get_text("entry_factor") or 1),
    total_pagado=float(get_text("entry_total") or 0),
    cant_facturada=int(get_text("entry_cant_fac") or 0),
    cant_bonificada=int(get_text("entry_cant_bon") or 0),
    num_factura=get_text("entry_num_factura"),
    aplica_iva=1 if porcentaje_iva > 0 else 0,
    porcentaje_iva=porcentaje_iva,
)
```

**Cambio importante:** El parámetro `aplica_iva` (booleano legacy) se conserva para compatibilidad, pero el valor se deriva de `porcentaje_iva > 0`. El checkbox "Aplica IVA" fue eliminado de la UI, reemplazado por campo numérico "% IVA (desde factura)" con default 0.

**Internamente (`controlador_admin.py`):**
1. Busca producto por `codigo_barras`; si existe actualiza, si no inserta en `Productos_Comerciales`.
2. Inserta o actualiza en `Inventario_Precios` (stock, pvp, pvf, precio_centro_medico).
3. Inserta en `Historial_Compras_Facturas` con `costo_unitario_real` calculado.

---

### Contrato 5: Sincronización Outlook

Se ejecuta desde el botón "Sincronizar Correo" en un hilo separado (`daemon=True`) para no congelar la GUI.

```python
import threading
import automatizar_facturas

def tarea():
    btn_sincronizar.configure(state="disabled", text="Sincronizando...")
    label_alerta.configure(text="Escaneando Outlook...")
    try:
        automatizar_facturas.ejecutar_automatizacion()
        after(0, lambda: label_alerta.configure(text="Sincronizacion completada"))
    except Exception as e:
        after(0, lambda: label_alerta.configure(text=f"Error: {e}"))
    after(0, lambda: btn_sincronizar.configure(state="normal", text="Sincronizar Correo"))
    after(0, refrescar_busqueda)

hilo = threading.Thread(target=tarea, daemon=True)
hilo.start()
```

```python
# En automatizar_facturas.py:
def ejecutar_automatizacion() -> None:
```

**Control de duplicados (RF2.5):** Verifica `numero_factura` + `producto_comercial_id` antes de insertar en `Historial_Compras_Facturas`. Si ya existe, omite.

**Extracción de IVA (RF2.6):** Lee `<tarifa>` de `<impuestos>` código 2 en XML SRI. Si el valor es > 0 y `Productos_Comerciales.porcentaje_iva` es NULL o 0, actualiza automáticamente.

---

### Contrato 6: Auto-actualización

Se dispara automáticamente en `App.__init__()` solo cuando la app corre como .exe empaquetado:

```python
if getattr(sys, 'frozen', False):
    self.after(500, actualizador.verificar_actualizacion)
```

```python
# En actualizador.py:
def verificar_actualizacion() -> None:
```

**Flujo completo:**
1. Lee versión local desde `version.txt` (empaquetado en .exe vía `--add-data`). Si falla, asume `v0.0.0`.
2. Consulta `https://api.github.com/repos/alex171215/Botica/releases/latest` con `User-Agent: Botica/1.0`.
3. Compara versiones con `_comparar_versiones()` que parsea `vX.Y.Z` como tupla de enteros.
4. Si remota > local → `messagebox.askyesno()` preguntando al usuario.
5. Si acepta → descarga `.exe` desde el primer asset de la release a `%TEMP%/botica_nuevo_{pid}.exe`.
6. Crea script `.bat` en `%TEMP%` que:
   - `ping 127.0.0.1 -n 3` (espera 3s a que la app se cierre)
   - `copy /Y "{temp}" "{actual}"` (reemplaza el .exe)
   - `del /F "{temp}"` (limpia temporal)
   - `start "" "{actual}"` (reinicia)
   - `del /F "%~f0"` (se autodestruye)
7. `sys.exit(0)` para cerrar la app actual.

**Reglas importantes:**
- `botica.db` NUNCA se toca — solo se reemplaza el .exe.
- API pública de GitHub (60 req/hora por IP, suficiente para este uso).
- En desarrollo (`python vista_admin.py`) se salta la verificación.
- `build.bat` construye con: `pyinstaller --onefile --windowed --add-data "version.txt;." vista_admin.py`
- `version.txt` debe actualizarse manualmente antes de cada build.

---

## Anexo: Esquema de Base de Datos (DDL)

```sql
-- 1. Tabla de Unidades de Medida
CREATE TABLE Unidades_Medida (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre_unidad TEXT NOT NULL UNIQUE
);

-- 2. Tabla de Principios Activos (Genéricos)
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
    unidad_compra_id INTEGER DEFAULT 1,   -- FK → Unidades_Medida (Default: CAJA)
    unidad_venta_id INTEGER DEFAULT 2,    -- FK → Unidades_Medida (Default: UNIDAD)
    factor_conversion INTEGER DEFAULT 1,
    porcentaje_iva REAL DEFAULT 0,        -- % IVA extraído de XML SRI o manual (RF2.6)
    FOREIGN KEY (principio_activo_id) REFERENCES Principios_Activos(id),
    FOREIGN KEY (distribuidora_id) REFERENCES Distribuidoras(id),
    FOREIGN KEY (unidad_compra_id) REFERENCES Unidades_Medida(id),
    FOREIGN KEY (unidad_venta_id) REFERENCES Unidades_Medida(id)
);

-- 5. Tabla de Inventario y Precios (sincronizada con CSV Illarli)
CREATE TABLE Inventario_Precios (
    producto_comercial_id INTEGER PRIMARY KEY,
    stock_actual INTEGER DEFAULT 0,
    pvp_caja REAL,
    pvf_caja REAL,
    precio_centro_medico REAL,
    estado_logico INTEGER DEFAULT 1,       -- 1=Activo, 0=Baja lógica
    concentracion_producto TEXT,           -- Override de concentración por producto
    fecha_vencimiento TEXT,                -- Vencimiento override (COALESCE con subquery)
    FOREIGN KEY (producto_comercial_id) REFERENCES Productos_Comerciales(id)
);

-- 6. Tabla de Historial de Compras (auditoría financiera)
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
    costo_unitario_real REAL NOT NULL,     -- total_pagado_neto / ((cant_facturada + cant_bonificada) * factor_conversion)
    FOREIGN KEY (producto_comercial_id) REFERENCES Productos_Comerciales(id)
);

-- 7. Tabla de Usuarios (autenticación)
CREATE TABLE Usuarios (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    usuario TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    nombre_mostrar TEXT NOT NULL,
    activo INTEGER DEFAULT 1
);
```

---

## Anexo: Maquetación Visual de la Ventana

La interfaz se divide en 3 zonas usando `CTkFrame`:

```
+──────────────────────────────────────────────────────────────────────────────────────────+
|  FRAME SUPERIOR: BARRA DE BÚSQUEDA Y FILTROS INTERACTIVOS                                 |
|  Buscar: [ Escriba genérico o nombre comercial...     ] [🔍 Buscar]                       |
|  Distribuidora: [Todos v]  Bonif: [Todos v]  Ordenar por: [Por defecto v]  [Ascendente v] |
+──────────────────────────────────────────────────────────────────────────────────────────+
|  FRAME CENTRAL: TABLA COMPARATIVA (ttk.Treeview con scroll)                               |
|  Código | Producto | Genérico | Conc. | Dist. | Stock | PVP | U.Compra | U.Venta | PVF    |
|  ───────┼──────────┼──────────┼───────┼───────┼───────┼─────┼──────────┼─────────┼────────|
|  43368  | KETOROL. | ALTROM   | 500mg | DIFARE| 40    | 5.0 | CAJA     | UNIDAD  | 4.1    |
+──────────────────────────────────────────────────────────────────────────────────────────+
|  FRAME INFERIOR: CONTROLES ADMINISTRATIVOS                                                 |
|  [⚡ Sincronizar Correo]  [✏️ Editar Producto]  [❌ Desactivar Producto]  [➕ Compra Manual] |
+──────────────────────────────────────────────────────────────────────────────────────────+
```

### Mapeo Treeview → Columnas SQL

| # | Columna Visible  | Índice SQL | Origen DB                              |
|---|-----------------|------------|----------------------------------------|
| 1 | Codigo          | row[1]     | p.codigo_barras                        |
| 2 | Producto Comercial | row[2]  | p.nombre_comercial                     |
| 3 | Principio Activo   | row[3]  | gen.nombre_generico                    |
| 4 | Concentracion   | row[4]     | `COALESCE(inv.concentracion_producto, gen.concentracion)` |
| 5 | Distribuidora   | row[5]     | d.nombre_casa                          |
| 6 | Stock           | row[6]     | inv.stock_actual                       |
| 7 | PVP             | row[7]     | inv.pvp_caja                           |
| 8 | Unid. Compra    | row[10]    | u_compra.nombre_unidad                 |
| 9 | Unid. Venta     | row[11]    | u_venta.nombre_unidad                  |
| 10 | PVF            | row[8]     | inv.pvf_caja                           |
| 11 | Costo Real Neto | row[14]   | Subquery: último costo_unitario_real   |
| 12 | Precio Venta    | row[9]    | inv.precio_centro_medico               |
| 13 | Bonif.         | row[13]    | Subquery: `SÍ` si cantidad_bonificada > 0 |
| 14 | Lote           | row[15]    | Subquery: último lote de compra        |
| 15 | Vencimiento    | row[16]    | `COALESCE(inv.fecha_vencimiento, subquery)` |

**Columnas SQL sin representación visual:**
- `row[0]`: id (PK, selección interna)
- `row[12]`: factor_conversion (cálculo interno)
- `row[17]`: porcentaje_iva (visible solo en EditarProductoDialog)

---

## Anexo: Arquitectura de la GUI (vista_admin.py)

```
vista_admin.py (614 líneas)
├── Funciones de validación
│   ├── _validar_entero(d, P)       → solo dígitos + signo
│   ├── _validar_decimal(d, P)      → dígitos + punto + signo
│   ├── _validar_texto(d, P)        → rechaza < > " ' \ ; |
│   └── _registrar_validacion(widget_master, fn) → (cmd, '%d', '%P')
│
├── LoginFrame (CTkFrame)
│   ├── entry_usuario + entry_password (validate="key", _validar_texto)
│   ├── Enter → verificar_login()
│   └── Éxito → callback on_success(nombre)
│
├── MainFrame (CTkFrame)
│   ├── Frame Superior (búsqueda + filtros)
│   │   ├── entry_buscar + btn_buscar
│   │   ├── combo_casas (CTkComboBox, command=_realizar_busqueda)
│   │   ├── combo_bonif (CTkComboBox, command=_realizar_busqueda)
│   │   ├── combo_ordenar_por (CTkComboBox: Por defecto/PVF/Precio CM/Costo Real Neto/Stock)
│   │   └── combo_direccion (CTkComboBox: Ascendente/Descendente, disabled si "Por defecto")
│   ├── Frame Central (Treeview)
│   │   ├── ttk.Treeview con 15 columnas
│   │   ├── scrollbars vertical + horizontal
│   │   └── <ButtonRelease-1> → _seleccionar_fila (guarda id_seleccionado)
│   ├── Frame Inferior (acciones)
│   │   ├── btn_sincronizar → threading → automatizar_facturas
│   │   ├── btn_editar → EditarProductoDialog
│   │   ├── btn_desactivar → messagebox + ctrl.dar_de_baja_logica
│   │   ├── btn_compra → CompraManualForm
│   │   └── label_alerta (rojo si margen negativo, azul si éxito)
│   ├── Live search: KeyRelease → after_cancel + after(300ms) → _realizar_busqueda()
│   └── Enter en entry_buscar → _realizar_busqueda()
│
├── EditarProductoDialog (CTkToplevel, 480x520)
│   ├── CTkScrollableFrame
│   ├── Stock (entero) | Concentración (texto) | PVF (decimal) | Precio Venta (decimal)
│   ├── Fecha Vencimiento (DateEntry tkcalendar) | % IVA (decimal)
│   ├── Unidad Compra | Unidad Venta (CTkComboBox)
│   ├── Label alerta rojo | Botón Guardar | Botón Cancelar
│   └── Guardar → ctrl.actualizar_producto() + refrescar
│
├── CompraManualForm (CTkToplevel, 500x600)
│   ├── CTkScrollableFrame
│   ├── Entries: Código, Nombre, Presentación, Factura, Total, Cant Fac, Cant Bonif, Factor
│   ├── Principio Activo (ttk.Combobox height=15) ← scrollable para 438 registros
│   ├── Distribuidora | Unid Compra | Unid Venta (CTkComboBox)
│   ├── % IVA (decimal, default 0)
│   └── Guardar → ctrl.registrar_compra_manual() + refrescar
│
└── App (ctk.CTk) — VENTANA ÚNICA
    ├── Título: "Sistema Botica - Inicio de Sesion" (380x320, no redimensionable)
    ├── Contiene LoginFrame al inicio
    ├── Si frozen → after(500) → actualizador.verificar_actualizacion()
    ├── _on_login_success: destruye LoginFrame, crea MainFrame (1400x750, redimensionable)
    └── mainloop()
```
