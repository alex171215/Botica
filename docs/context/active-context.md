# Contexto Activo — Sistema Botica

## Proyecto: Sistema Botica

## Objetivo de la Sesión Actual (COMPLETADO — PRODUCCIÓN)

Sistema completo desplegado en producción con auto-actualización vía GitHub Releases. Interfaz gráfica administrativa funcional (Fase 4) con login, búsqueda en vivo, edición multicampo, compra manual, sincronización Outlook, y trazabilidad ARCSA. Documentación de migración a web preparada para decisión futura.

---

## Estado Actual del Sistema

- **Base de datos (`botica.db`):** Inicializada y migrada al esquema avanzado con **8 tablas**: `Principios_Activos`, `Distribuidoras`, `Productos_Comerciales`, `Inventario_Precios`, `Historial_Compras_Facturas`, `Ventas_Detalle`, `Unidades_Medida`, `Usuarios`.
- **Backend completado:**
  - `inicializar_db.py`: Esquema SQL relacional de 8 tablas (agregada tabla `Usuarios`).
  - `cargar_datos_iniciales.py`: Migración exitosa desde CSV de Illarli y Markdown de genéricos.
  - `automatizar_facturas.py`: Conexión COM a Outlook funcional. Incluye **validación anti-duplicados (RF2.5)** y **extracción automática de IVA** desde campo `<tarifa>` en `<impuestos>` con código 2 del XML SRI.
  - `procesar_factura_xml.py`: Parseo de XML SRI funcional.
  - `controlador_admin.py`: Controlador lógico con **verificar_login()**, **trazabilidad de lotes (RF4.3)**, **actualizar_producto()** (edición multicampo en transacción única), y consulta con `COALESCE` para concentración y vencimiento.
  - `auditar_base_datos.py`: Script de verificación de integridad.
  - `actualizar_esquema_db.py`: Migración que agregó `Unidades_Medida`, `factor_conversion` y columna `porcentaje_iva` (REAL) en `Productos_Comerciales`.

- **Auto-actualización implementada:**
  - `actualizador.py`: Consulta GitHub API (`/releases/latest`), compara versión, descarga .exe, crea .bat que reemplaza y reinicia.
  - `version.txt`: Contiene versión actual (`v1.0.1`), empaquetado dentro del .exe.
  - `build.bat`: Construye `dist/Botica.exe` con PyInstaller (`--onefile --windowed --add-data version.txt;.`).
  - `.gitignore`: Ignora botica.db, dist/, build/, __pycache__, *.spec.
  - Repositorio GitHub configurado: `origin` → `github.com/alex171215/Botica` (branch `master`).
  - Tags creados: `v1.0.0`, `v1.0.1` (ambos subidos con releases).

- **Frontend completado (Fase 4):**
  - `vista_admin.py` (614 líneas): Interfaz gráfica completa con customtkinter.
    - **Arquitectura de ventana única**: `App(ctk.CTk)` con conmutación entre `LoginFrame` y `MainFrame`. Elimina error "after callback" de versiones anteriores.
    - Pantalla de login con validación contra tabla `Usuarios`, sanitización de inputs (`validate="key"`).
    - Pantalla principal con 3 frames (búsqueda, tabla, acciones).
    - Treeview con **15 columnas**: Codigo, Producto Comercial, Principio Activo, Concentracion, Distribuidora, Stock, **PVP**, Unid. Compra, Unid. Venta, PVF, Costo Real Neto, **Precio Venta** (renombrado), Bonif., Lote, Vencimiento. Columna **"Factor Conv." eliminada** (cálculo interno).
    - **Búsqueda en vivo (live search)**: debounce 300ms en KeyRelease via `after_cancel`/`after`.
    - **Auto-búsqueda en combos**: todos los combos usan `command=` en lugar de `<<ComboboxSelected>>` (incompatible con CTkComboBox).
    - **Orden por campo + dirección (2 combos)**: "Por defecto | PVF | Precio CM | Costo Real Neto | Stock" + "Ascendente | Descendente". Dirección se deshabilita si "Por defecto".
    - **EditarProductoDialog**: modal de edición multicampo con stock, concentracion_producto, PVF, Precio Venta, fecha_vencimiento (DateEntry de tkcalendar), %IVA, unidades de compra/venta. Reemplaza al antiguo botón "Cambiar Precio CM".
    - **CompraManualForm**: incluye campo "% IVA (desde factura)" numérico. **Checkbox "Aplica IVA" eliminado** — el IVA se deriva de `porcentaje_iva > 0`.
    - **Combo de Principio Activo scrollable**: usa `ttk.Combobox` con `height=15` en lugar de `CTkComboBox` (para los 438 registros).
    - **Sanitización de inputs**: 3 funciones validadoras (`_validar_entero`, `_validar_decimal`, `_validar_texto`) aplicadas con `validate="key"` en todos los CTkEntry.
    - 6 contratos de integración implementados (búsqueda, edición producto, baja, compra manual, sincro Outlook, auto-actualización).
    - Sincronización Outlook en hilo separado (daemon=True) para no congelar la GUI.
    - Auto-focus para lector de código de barras (`entry_buscar.focus_set()`).
    - Alerta visual de margen negativo (color rojo #E74C3C).
    - Scroll en diálogos: `CTkScrollableFrame` en EditarProductoDialog y CompraManualForm.

## Estadísticas Actuales en Base de Datos

| Elemento | Cantidad |
|---|---|
| Productos Comerciales | 625 registros |
| Principios Activos | 438 sustancias |
| Historial de Compras de Facturas | 370 registros |
| Distribuidoras | 2 (Leterago, Difare) |
| Unidades de Medida | 6 (Caja, Unidad, Frasco, Blister, Ampolla, Docena) |
| Usuarios | 1 (admin) |
| Ventas Detalle | 0 (módulo pendiente) |

---

## Decisiones Recientes

- Se adoptó arquitectura en 3 capas (Vista → Controlador → Datos).
- Se implementó factor de conversión entre unidad de compra y unidad de venta.
- Se implementó cálculo de costo real neto: `total_pagado_neto / ((cantidad_facturada + cantidad_bonificada) * factor_conversion)`.
- Se usa baja lógica (`estado_logico`) en lugar de eliminación física.
- Se implementó customtkinter como biblioteca de GUI.
- Se agregó tabla `Usuarios` para autenticación.
- Se agregó trazabilidad de lotes (RF4.3) a la consulta principal.
- Se agregó control de duplicados en sincronización Outlook (RF2.5).
- Se agregó columna `porcentaje_iva` (REAL) en `Productos_Comerciales`, extraída automáticamente desde XML SRI (campo `<tarifa>` en `<impuestos>` con código 2) y visible/editable en UI.
- Se implementó `EditarProductoDialog` como modal de edición multicampo (stock, concentración, unidades, PVF, Precio CM, fecha_vencimiento, %IVA) en lugar del antiguo botón puntual "Cambiar Precio CM".
- Se adoptó búsqueda en vivo con debounce de 300ms vía `after_cancel`/`after` en KeyRelease.
- Se usa `COALESCE` en la consulta principal para concentración (`inv.concentracion_producto` vs `gen.concentracion`) y vencimiento (`inv.fecha_vencimiento` vs última compra en `Historial_Compras_Facturas`).
- Se usa `CTkScrollableFrame` en todos los diálogos para soportar scroll.
- Se reestructuró a **ventana única**: `App(ctk.CTk)` con conmutación `LoginFrame` ↔ `MainFrame` para eliminar error "after callback".
- Se adoptó **auto-búsqueda en combos** via `command=` en lugar de `<<ComboboxSelected>>` (incompatible con CTkComboBox).
- Se reemplazó el combo único de orden por **2 combos separados**: campo (`orden_campo`) + dirección (`orden_direccion`).
- Se implementó **sanitización de inputs** con `validate="key"` y 3 funciones validadoras en todos los CTkEntry.
- Se reemplazó `CTkComboBox` por `ttk.Combobox` con `height=15` para el combo de Principio Activo (438 registros) para scroll nativo.
- Se agregó columna **PVP** (inv.pvp_caja), se eliminó columna **Factor Conv.** (cálculo interno), se renombró **"Precio CM"** → **"Precio Venta"**.
- Se cambió `registrar_compra_manual()` para aceptar `porcentaje_iva` (REAL) en lugar del booleano `aplica_iva`. El campo "% IVA" reemplazó al checkbox.
- Se implementó **auto-actualización vía GitHub Releases**: `actualizador.py` consulta API, descarga .exe, reemplaza con .bat y reinicia. `botica.db` nunca se modifica.
- Se creó **`build.bat`** para construir el .exe con PyInstaller (`--onefile --windowed`). `version.txt` se empaqueta dentro del .exe.

---

## Progreso

- [x] Creación de base de datos y esquema SQL (8 tablas)
- [x] Migración de datos desde Illarli (CSV)
- [x] Mapeo de principios activos desde Markdown
- [x] Procesamiento de facturas XML SRI
- [x] Automatización de extracción desde Outlook
- [x] Controlador lógico con búsqueda dual, filtros, alertas
- [x] Auditoría e integridad de datos
- [x] Esquema de unidades de medida y factor de conversión
- [x] **Interfaz gráfica de usuario (vista_admin.py) — COMPLETADO**
- [x] Pantalla de login con autenticación
- [x] Trazabilidad de lotes activos visible en UI (RF4.3)
- [x] Control de duplicados en re-sincronización (RF2.5)
- [x] Extracción automática de IVA desde XML SRI y columna `porcentaje_iva` en UI
- [x] EditarProductoDialog: edición multicampo con DateEntry, %IVA, unidades
- [x] Búsqueda en vivo con debounce 300ms
- [x] Auto-búsqueda en combos via `command=`
- [x] Orden por campo + dirección (2 combos separados)
- [x] Sanitización de inputs (3 validatecommands en todos los Entry)
- [x] ttk.Combobox scrollable para principio activo (438 opciones)
- [x] Columna PVP agregada, "Factor Conv." eliminada, "Precio CM" → "Precio Venta"
- [x] **Auto-actualización vía GitHub Releases** (actualizador.py + version.txt + build.bat + .gitignore)
- [x] Primera Release en GitHub (tags v1.0.0 y v1.0.1 publicados con .exe adjunto)
- [x] Documentación de migración a web (docs/migracion-web.md)
- [ ] Módulo de ventas (Ventas_Detalle)
- [ ] Pruebas de usuario final con la GUI

---

## Auto-actualización vía GitHub Releases

### Arquitectura

```
USTED (desarrollador)                          USUARIO (centro médico)
┌──────────────────────────┐                   ┌──────────────────────────┐
│  Modifica código         │                   │  Abre Botica.exe         │
│  git commit + tag v1.0.X │                   │  actualizador.py consulta│
│  git push --tags         │──Internet──▶     │  GitHub API /releases/   │
│  build.bat → .exe        │                   │  ¿tag > version_actual?  │
│  Subir .exe a Release    │                   │  Sí → msgbox + descarga  │
└──────────────────────────┘                   │  .bat reemplaza .exe     │
                                               │  Reinicia automático     │
                                               └──────────────────────────┘
```

### Archivos del sistema de actualización

| Archivo | Propósito |
|---------|-----------|
| `actualizador.py` | Consulta GitHub API (`/releases/latest`), compara versión, descarga .exe, crea .bat que reemplaza y reinicia |
| `version.txt` | Contiene la versión actual local (ej. `v1.0.0`). Se empaqueta DENTRO del .exe vía `--add-data` |
| `build.bat` | Construye `dist/Botica.exe` con PyInstaller (`--onefile --windowed --add-data "version.txt;."`) |
| `.gitignore` | Ignora `botica.db`, `dist/`, `build/`, `*.spec`, `__pycache__/` |

### Flujo completo para nuevas versiones

1. Hacer cambios en el código
2. `git add . && git commit -m "descripción del cambio"`
3. Actualizar `version.txt` con el nuevo número de versión (ej. `v1.0.2`)
4. `git add . && git commit -m "bump version a v1.0.2"`
5. `git tag v1.0.X` (incrementar según semver: patch, minor, major)
6. `git push && git push --tags`
7. Ejecutar `build.bat` (genera `dist/Botica.exe`)
8. Ir a GitHub → Releases → "Create a new release"
9. Elegir el tag, adjuntar `dist/Botica.exe`, publicar
10. El usuario abre la app → detecta nueva versión → pregunta si actualizar → descarga y reemplaza solo el .exe

### Versiones publicadas

| Versión | Estado |
|---------|--------|
| v1.0.0 | Release inicial con auto-actualización |
| v1.0.1 | Release actual (Julio 2026) |

### Reglas importantes

- **`botica.db` NUNCA se toca** al actualizar. Solo se reemplaza el ejecutable.
- **La versión se lee del `version.txt`** empaquetado dentro del .exe. Para cambiar la versión hay que actualizar ese archivo antes de construir.
- **`actualizador.py` solo se ejecuta** cuando la app corre como .exe empaquetado (`sys.frozen == True`). En desarrollo (python vista_admin.py) se salta la verificación.
- **La consulta a GitHub** usa la API pública sin autenticación (limitada a 60 req/hora por IP, más que suficiente para este uso).

---

## Siguientes Pasos

1. Usuario final descarga `Botica.exe` desde GitHub Releases (v1.0.1) y prueba en centro médico.
2. Probar el lector de código de barras con un escáner físico (auto-focus + Enter ya implementados).
3. Reportar errores o ajustes que surjan del testing real.
4. Evaluar necesidad del módulo de ventas (Ventas_Detalle).
5. Considerar respaldo automático de la base de datos.
6. Decidir si migrar a web o mantener desktop + PostgreSQL nube (ver `docs/migracion-web.md`).
