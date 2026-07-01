# Requisitos Técnicos — Sistema Botica

## Visión General del Sistema

Aplicación de escritorio para gestión de inventario farmacéutico. El runtime es **Windows** (dependencia COM para integración con Microsoft Outlook). El sistema debe mantenerse completamente funcional dentro de este entorno.

---

## Arquitectura del Sistema

### Arquitectura en 3 Capas

```
+-------------------------------------------------------------------+
|                        VISTA (GUI)                                |
|                  vista_admin.py (customtkinter)                    |
|              Interfaz gráfica de usuario (Fase 4)                 |
+-------------------------------------------------------------------+
        |  Solo llama a funciones del Controlador  |
        v                                        v
+-------------------------------------------------------------------+
|                     CONTROLADOR (Lógica)                          |
|                  controlador_admin.py                             |
|      Búsqueda dual, cálculos de costos, alertas, CRUD            |
+-------------------------------------------------------------------+
        |  Solo accede a la DB y utilerías         |
        v                                        v
+-------------------------------------------------------------------+
|                    DATOS (Persistencia)                           |
|  inicializar_db.py  |  botica.db (SQLite)  |  cargar_datos_*.py  |
|  automatizar_facturas.py | procesar_factura_xml.py               |
+-------------------------------------------------------------------+
```

### Responsabilidades por Capa

**Capa de Datos:**
- `inicializar_db.py`: Definición del esquema SQL (7 tablas) y creación de la base de datos.
- `cargar_datos_iniciales.py`: Migración desde CSV de Illarli y Markdown de genéricos.
- `automatizar_facturas.py`: Extracción de facturas desde Outlook, parseo de XML SRI, inyección en DB.
- `procesar_factura_xml.py`: Parseo de archivos XML de facturas electrónicas SRI.
- `auditar_base_datos.py`: Validación de integridad de datos (bonificaciones, fechas, stock).
- `actualizar_esquema_db.py`: Migraciones de esquema (unidades de medida, factores de conversión).

**Capa de Control:**
- `controlador_admin.py`: API de funciones para la GUI. Búsqueda dual, filtros, modificación de precios, alertas de pérdida, baja lógica, registro manual de compras, catálogos.

**Capa de Vista (Fase 4):**
- `vista_admin.py`: Interfaz gráfica con customtkinter. Consume exclusivamente funciones de `controlador_admin.py`.

---

## Stack Tecnológico

| Componente | Versión / Estándar |
|---|---|
| Python | 3.10+ |
| SQLite | 3.x (stdlib) |
| customtkinter | Última estable |
| pywin32 (win32com) | Última estable |
| python-dotenv | Última estable |

### Estructura de Directorios

```
Proyecto_Botica/
├── botica.db                      ← Base de datos SQLite
├── inicializar_db.py              ← Creación del esquema
├── cargar_datos_iniciales.py      ← Migración de datos iniciales
├── automatizar_facturas.py        ← Sincronización Outlook + XML
├── procesar_factura_xml.py        ← Parseo de XML SRI
├── controlador_admin.py           ← Lógica de negocio / API
├── vista_admin.py                 ← GUI (customtkinter) — PENDIENTE
├── auditar_base_datos.py          ← Script de auditoría
├── actualizar_esquema_db.py       ← Migraciones de esquema
├── .env                           ← Configuración de email
└── docs/                          ← Documentación del proyecto
```

---

## Integraciones Externas

| Integración | Tecnología | Propósito |
|---|---|---|
| Microsoft Outlook | COM (win32com) | Extracción de facturas desde bandeja de entrada |
| Facturación SRI | XML (ElementTree) | Procesamiento de facturas electrónicas ecuatorianas |
| Illarli | CSV (stdlib csv) | Migración inicial de stock y productos |

---

## Datos y Persistencia

**Motor:** SQLite (`botica.db`)

**Tablas (7):**
1. `Principios_Activos` — Catálogo de genéricos con concentración
2. `Distribuidoras` — Proveedores con RUC y correo
3. `Productos_Comerciales` — Medicamentos con códigos, presentación, unidades y factor de conversión
4. `Inventario_Precios` — Stock, PVP, PVF, precio centro médico, estado lógico
5. `Historial_Compras_Facturas` — Compras: factura, lote, caducidad, cantidades, costo real
6. `Ventas_Detalle` — Ventas (pendiente de implementación)
7. `Unidades_Medida` — Catálogo de unidades (Caja, Unidad, Frasco, etc.)

---

## Requisitos de Rendimiento

- Búsqueda dual (texto parcial en nombre comercial + principio activo) debe retornar resultados en < 1 segundo.
- Sincronización de bandeja de Outlook (procesamiento de 30-50 correos) debe completarse en < 30 segundos.
- La UI debe mantenerse responsiva durante operaciones de sincronización (hilos separados).

---

## Quality Gates

- Script `auditar_base_datos.py` debe ejecutarse sin errores después de cada migración.
- Validación matemática de bonificaciones: `costo_unitario_real = total_pagado_neto / ((cantidad_facturada + cantidad_bonificada) * factor_conversion)`.
- Verificación de que no existan productos con `PVP < Costo Real Neto` sin alerta registrada.
- No deben existir `numero_factura` duplicados en `Historial_Compras_Facturas`.
