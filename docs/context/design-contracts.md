# Contratos de Diseño — Sistema Botica

## Reglas de Capas

- **Capa Vista (`vista_admin.py`)** puede llamar a **Capa Controlador (`controlador_admin.py`)** únicamente.
- **Capa Controlador (`controlador_admin.py`)** puede llamar a **Capa de Datos (`botica.db` vía sqlite3)** y a utilerías estándar (re, datetime, csv, etc.).
- **Capa de Datos (`botica.db`)** no debe importar ni la Capa Vista ni la Capa Controlador.
- **Scripts de inicialización** (`inicializar_db.py`, `cargar_datos_iniciales.py`, `actualizar_esquema_db.py`) pueden acceder a la base de datos directamente, pero no deben contener lógica de negocio duplicada de `controlador_admin.py`.
- **Scripts de automatización** (`automatizar_facturas.py`, `procesar_factura_xml.py`) escriben directamente en la DB, pero no deben contener lógica de presentación ni de UI.

## Reglas de Dependencias

- `vista_admin.py` → `controlador_admin.py` (única dependencia permitida para la vista)
- `controlador_admin.py` → `sqlite3`, `datetime` (sin dependencia de UI)
- `automatizar_facturas.py` → `win32com`, `xml.etree.ElementTree`, `zipfile`, `dotenv`
- `cargar_datos_iniciales.py` → `csv`, `re`, `sqlite3`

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
