# Contexto Activo — Sistema Botica

## Proyecto: Sistema Botica

## Objetivo de la Sesión Actual (COMPLETADO)

Desarrollar la capa de interfaz gráfica de usuario (GUI) en `vista_admin.py` utilizando customtkinter, conectada directamente a las funciones expuestas en `controlador_admin.py`.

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

- **Frontend completado (Fase 4):**
  - `vista_admin.py`: Interfaz gráfica completa con customtkinter.
    - Pantalla de login con validación contra tabla `Usuarios`.
    - Pantalla principal con 3 frames (búsqueda, tabla, acciones).
    - Treeview con **16 columnas** incluyendo Lote, Vencimiento y %IVA.
    - **Búsqueda en vivo (live search)**: debounce 300ms en KeyRelease del campo de búsqueda (`_on_key_release`).
    - **EditarProductoDialog**: modal de edición multicampo con stock, concentración_producto, unidades, PVF, Precio CM, fecha_vencimiento, %IVA. Reemplaza al antiguo botón "Cambiar Precio CM".
    - **CompraManualForm**: incluye campo "% IVA (desde factura)".
    - **Scroll en diálogos**: uso de `CTkScrollableFrame` en todos los diálogos.
    - 5 contratos de integración implementados (búsqueda, precio, baja, compra manual, sincro Outlook).
    - Sincronización Outlook en hilo separado para no congelar la GUI.
    - Auto-focus para lector de código de barras.
    - Alerta visual de margen negativo (color rojo #E74C3C).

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
- [x] EditarProductoDialog: edición multicampo con stock, concentración, unidades, PVF, Precio CM, vencimiento, %IVA
- [x] Búsqueda en vivo con debounce 300ms
- [ ] Módulo de ventas (Ventas_Detalle)
- [ ] Pruebas de usuario final con la GUI
- [ ] Primera Release en GitHub (pasos descritos en sección "Auto-actualización" abajo)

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

1. Hacer cambios en el código (yo o usted)
2. `git add . && git commit -m "descripción del cambio"`
3. `git tag v1.0.X` (incrementar según semver: patch, minor, major)
4. `git push && git push --tags`
5. Ejecutar `build.bat` (genera `dist/Botica.exe`)
6. Ir a GitHub → Releases → "Create a new release"
7. Elegir el tag, adjuntar `dist/Botica.exe`, publicar
8. El usuario abre la app → detecta nueva versión → pregunta si actualizar → descarga y reemplaza solo el .exe

### Reglas importantes

- **`botica.db` NUNCA se toca** al actualizar. Solo se reemplaza el ejecutable.
- **La versión se lee del `version.txt`** empaquetado dentro del .exe. Para cambiar la versión hay que actualizar ese archivo antes de construir.
- **`actualizador.py` solo se ejecuta** cuando la app corre como .exe empaquetado (`sys.frozen == True`). En desarrollo (python vista_admin.py) se salta la verificación.
- **La consulta a GitHub** usa la API pública sin autenticación (limitada a 60 req/hora por IP, más que suficiente para este uso).

---

## Siguientes Pasos

1. Pruebas de integración: ejecutar `vista_admin.py` y verificar flujo completo.
2. Validar que la sincronización Outlook desde la GUI funcione correctamente.
3. Probar el lector de código de barras con un escáner físico.
4. Evaluar necesidad del módulo de ventas (Ventas_Detalle).
5. Considerar respaldo automático de la base de datos.
6. **Primera Release en GitHub**:
   - `build.bat` → `dist/Botica.exe`
   - GitHub → Releases → tag `v1.0.0` → adjuntar .exe → Publicar
   - Usuario descarga el .exe una sola vez (de ahí en adelante se actualiza solo)
