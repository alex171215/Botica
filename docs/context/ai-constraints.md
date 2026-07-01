# Restricciones para la IA — Sistema Botica

- El runtime principal es **Windows** (dependencia COM para integración con Outlook).
- Mantener los **handlers de la vista (`vista_admin.py`) delgados** y sin lógica de negocio. Solo deben llamar funciones de `controlador_admin.py`.
- Toda la **lógica de dominio** (cálculos de costos, búsqueda, validaciones) pertenece a **`controlador_admin.py`**.
- La base de datos (`botica.db`) solo debe accederse desde **`controlador_admin.py`** o desde **scripts de inicialización/migración** (`inicializar_db.py`, `cargar_datos_iniciales.py`, `actualizar_esquema_db.py`). La vista **nunca** debe contener SQL.
- Preferir **imports explícitos** y límites de módulos estables.
- Evitar estado global oculto fuera de la conexión DB singleton (`conectar_db()` en `controlador_admin.py`).
- Todos los **cálculos financieros** deben considerar el `factor_conversion` del producto.
- Los nombres de tablas, columnas y tipos de datos existentes **no deben modificarse** sin crear un ADR primero.
- La interfaz de usuario debe estar en **español**. Los nombres de variables, funciones y tablas pueden estar en inglés o español.
