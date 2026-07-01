# Golden Rules — Sistema Botica

Estas reglas son **NO NEGOCIABLES**. Protegen la integridad del proyecto y garantizan flujos de trabajo deterministas, corrección arquitectónica y reproducibilidad.

Si alguna regla es violada: **DETENER** la implementación y revisar los requisitos del proyecto.

---

## Meta-Reglas (Aplican a Todo Proyecto)

### Regla 1: Ejecutar `$prepare` al Inicio de Cada Sesión

Toda sesión de IA debe comenzar cargando el contexto del proyecto.

**Por qué existe:** Garantiza que la IA tenga las reglas, arquitectura y contexto activo más recientes. Previene decisiones basadas en información desactualizada.

**Obligatorio:**
- Ejecutar `$prepare` antes de cualquier cambio de código.
- Leer `context/active-context.md` para entender el estado actual.

### Regla 2: Mantener el Contexto Actualizado

El contexto vivo del proyecto debe reflejar el estado actual.

**Por qué existe:** Permite que cualquier IA retome el trabajo donde otra lo dejó. Previene trabajo duplicado y decisiones contradictorias.

**Obligatorio:**
- Actualizar `context/active-context.md` después de cambios significativos.
- Registrar las decisiones arquitectónicas y de diseño.

### Regla 3: Seguir la Arquitectura

Todo el código debe respetar la arquitectura definida en `docs/architecture/`.

**Por qué existe:** Previene entropía y mantiene la separación de responsabilidades. Garantiza consistencia en todo el código.

**Obligatorio:**
- Leer `docs/architecture/README.md` antes de diseñar o implementar.
- La vista NUNCA debe contener SQL ni lógica de negocio.

### Regla 4: Diseñar Antes de Implementar (Funcionalidades Complejas)

Las funcionalidades complejas requieren una sesión de diseño aprobada antes de escribir código.

**Por qué existe:** Previene retrabajo e implementaciones desalineadas.

**Obligatorio:**
- Ejecutar `$design-session <feature-name>` para funcionalidades complejas.
- Obtener aprobación del usuario antes de implementar.

### Regla 5: Ejecutar `$deliver` Antes de Completar el Trabajo

Antes de marcar el trabajo como completo, ejecutar el workflow de entrega para verificar calidad.

**Por qué existe:** Detecta problemas temprano. Garantiza que la Definición de Hecho se cumpla.

**Obligatorio:**
- Ejecutar `$deliver` al final de cada funcionalidad.
- Abordar todos los problemas encontrados por la revisión.

---

## Reglas del Proyecto (Sistema Botica)

### Regla 6: Windows-Only Runtime

El sistema depende de COM para la integración con Outlook. No asumir compatibilidad con Linux o macOS. No usar bibliotecas que requieran compilación nativa no disponible en Windows.

### Regla 7: Respetar el Esquema de Base de Datos Existente

No modificar nombres de tablas, columnas o tipos de datos sin crear un ADR primero. Usar el esquema definido en `inicializar_db.py` y `actualizar_esquema_db.py`.

### Regla 8: Cálculos Financieros Correctos

El Costo Real Neto debe calcularse como:

```
costo_unitario_real = total_pagado_neto / ((cantidad_facturada + cantidad_bonificada) * factor_conversion)
```

El margen se calcula como: `margen = precio_venta - costo_unitario_real`.
Si `precio_venta < costo_unitario_real`, el sistema debe alertar visualmente.

### Regla 9: Interfaz en Español

Toda la interfaz de usuario, mensajes y documentación deben estar en español. Los nombres de variables, funciones y tablas pueden estar en inglés o español, pero los textos visibles al usuario siempre en español.

### Regla 10: Sin Duplicados Financieros

El sistema debe validar que `numero_factura` no exista ya en `Historial_Compras_Facturas` antes de insertar un nuevo registro. Esto previene duplicación en re-sincronizaciones de Outlook.

### Regla 11: Eliminación Lógica Siempre

Nunca usar `DELETE FROM` en tablas de negocio. Usar `estado_logico = 0` en `Inventario_Precios` para desactivar productos. Esto preserva el historial de compras para contabilidad.

### Regla 12: Trazabilidad ARCSA

Para cumplir con inspecciones de ARCSA (Ecuador), el sistema debe mostrar el lote y fecha de vencimiento activos en la interfaz de búsqueda para evitar dispensar medicina caducada.

---

## Principio Final

Preferir lo explícito sobre lo mágico, la simplicidad sobre la complejidad, y los procesos deterministas sobre la improvisación. Cada cambio DEBE mejorar la claridad, mantenibilidad y corrección.
