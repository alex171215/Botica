# Arquitectura del Sistema — Sistema Botica

## Propósito

Este documento describe la arquitectura del Sistema Botica, las decisiones de diseño fundamentales y las reglas operativas para modificar el código de forma segura.

---

## Contexto del Sistema

```
+------------------+       +------------------+       +------------------+
|   Outlook (COM)  |       |  Illarli (CSV)   |       |   SRI (XML)      |
|  Facturas por    | ----> |  Stock inicial   | ----> |  Facturas        |
|  correo          |       |  de productos    |       |  electrónicas    |
+------------------+       +------------------+       +------------------+
        |                         |                         |
        v                         v                         v
+-------------------------------------------------------------------+
|                      SISTEMA BOTICA                               |
|  +----------------+  +------------------+  +------------------+   |
|  | automatizar_   |  | cargar_datos_    |  | procesar_factura_|   |
|  | facturas.py    |  | iniciales.py     |  | xml.py           |   |
|  +----------------+  +------------------+  +------------------+   |
|         |                      |                     |            |
|         v                      v                     v            |
|  +-----------------------------------------------------------+   |
|  |                   botica.db (SQLite)                      |   |
|  +-----------------------------------------------------------+   |
|                             |                                     |
|                             v                                     |
|  +-----------------------------------------------------------+   |
|  |              controlador_admin.py (API)                   |   |
|  +-----------------------------------------------------------+   |
|                             |                                     |
|                             v                                     |
|  +-----------------------------------------------------------+   |
|  |              vista_admin.py (customtkinter)                |   |
|  +-----------------------------------------------------------+   |
+-------------------------------------------------------------------+
```

**APIs externas:** Outlook COM (pywin32)
**Frameworks:** customtkinter (GUI)
**Dependencias Backend:** sqlite3, pywin32, python-dotenv

---

## Decisiones de Diseño Fundamentales

### Decisión 1: SQLite como motor de base de datos

**Contexto:** Sistema de escritorio monousuario sin necesidad de concurrencia ni servidor de base de datos.
**Decisión:** Usar SQLite embebido en lugar de PostgreSQL, MySQL o SQL Server.
**Racional:** Cero configuración, embebido en Python, suficiente para 600+ productos y operaciones diarias de una botica.
**Consecuencias:** No soporta concurrencia pesada ni replicación. La DB debe respaldarse manualmente.

### Decisión 2: Arquitectura en 3 capas (Vista → Controlador → Datos)

**Contexto:** Necesidad de separar la lógica de negocio de la interfaz para mantener testabilidad y permitir cambios de UI.
**Decisión:** Capa de Vista (customtkinter) solo llama a Controlador; Controlador contiene toda la lógica de negocio; Capa de Datos solo expone SQL.
**Racional:** Si en el futuro se cambia de customtkinter a web o a otra biblioteca, la lógica de negocio no se modifica.
**Consecuencias:** La vista nunca debe contener consultas SQL ni lógica de precios.

### Decisión 3: Cálculo de costo con factor de conversión

**Contexto:** Los productos se compran en empaques (cajas, frascos) pero se venden en unidades sueltas.
**Decisión:** Almacenar unidad_compra, unidad_venta y factor_conversion en cada producto. El costo unitario real se calcula como: `total_pagado_neto / ((cantidad_facturada + cantidad_bonificada) * factor_conversion)`.
**Racional:** Refleja la realidad operativa de la botica y permite precios unitarios precisos.
**Consecuencias:** Todos los cálculos financieros deben considerar el factor de conversión.

### Decisión 4: Eliminación lógica en lugar de física

**Contexto:** Los productos inactivos no deben aparecer en búsquedas, pero su historial de compras debe conservarse para contabilidad.
**Decisión:** Usar columna `estado_logico` en `Inventario_Precios` (1=activo, 0=inactivo).
**Racional:** Preserva la integridad referencial del historial de compras y permite reactivar productos.
**Consecuencias:** Todas las consultas de búsqueda deben filtrar por `estado_logico = 1`.

---

## Flujo de Datos

```
CSV Illarli ──> cargar_datos_iniciales.py ──> SQLite (Productos + Precios)
Outlook ──> automatizar_facturas.py ──> XML SRI ──> SQLite (Historial)
Usuario ──> vista_admin.py ──> controlador_admin.py ──> SQLite (CRUD + precios)
```

---

## Patrones Clave

### Patrón 1: Controlador como API

**Ubicación:** `controlador_admin.py`
**Implementación:** Funciones independientes que reciben parámetros explícitos y retornan tuplas/listas. No hay clases ni estado interno. Conexión DB mediante función singleton `conectar_db()`.

### Patrón 2: Búsqueda Dual Inteligente

**Ubicación:** `controlador_admin.py::consultar_medicamentos_avanzado()`
**Implementación:** Búsqueda por ILIKE en `nombre_comercial` o en `nombre_generico` del principio activo, con JOIN a 6 tablas. Filtros opcionales por casa comercial, bonificación, orden de precio.

### Patrón 3: Factor de Conversión

**Ubicación:** Tabla `Productos_Comerciales` (columnas `unidad_compra_id`, `unidad_venta_id`, `factor_conversion`)
**Implementación:** Cada producto define su unidad de compra, unidad de venta y el factor numérico que las relaciona. Todos los cálculos de costo unitario usan este factor.

---

## Entorno de Desarrollo

**Prerrequisitos:**
- Windows 10/11
- Python 3.10+
- Microsoft Outlook configurado con cuenta corporativa
- Acceso a carpeta de descargas para XML temporales

**Setup:**
1. Clonar repositorio
2. Crear archivo `.env` con credenciales de email
3. Ejecutar `python inicializar_db.py`
4. Ejecutar `python cargar_datos_iniciales.py`
5. Ejecutar `python auditar_base_datos.py` para verificar integridad
6. `python vista_admin.py` (cuando esté implementada)

---

## Lecturas Complementarias

- `../golden-rules.md`
- `../technical-requirements.md`
- `../product-requirements.md`
- `../context/design-contracts.md`
