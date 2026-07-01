# Guía para Gemini — Estructura del Directorio `docs/`

Este documento explica **qué hace cada archivo** dentro del directorio `docs/` del proyecto **Proyecto_Botica**. Está pensado para que Gemini (o cualquier IA) entienda rápidamente la función de cada pieza, cómo se relacionan y cómo debe usarlas durante una sesión de desarrollo.

> **Origen:** El directorio `docs/` está basado en una **plantilla de documentación para desarrollo asistido por IA** (AI-Assisted Development Template). No es documentación terminada del proyecto; es un **conjunto de archivos plantilla** que deben ser completados (inicializados) con la información específica del proyecto.

---

## Tabla de Contenido

1. [Archivos raíz (`docs/`)](#1-archivos-raíz-docs)
   - [README.md](#readmemd)
   - [golden-rules.md](#golden-rulesmd)
   - [product-requirements.md](#product-requirementsmd)
   - [technical-requirements.md](#technical-requirementsmd)
   - [GUIA-PARA-GEMINI.md](#guia-para-geminimd)
2. [`docs/context/` — Contexto vivo del proyecto](#2-docscontext--contexto-vivo-del-proyecto)
   - [README.md](#context-readmemd)
   - [active-context.md](#active-contextmd)
   - [ai-constraints.md](#ai-constraintsmd)
   - [design-contracts.md](#design-contractsmd)
3. [`docs/architecture/` — Arquitectura y decisiones](#3-docsarchitecture--arquitectura-y-decisiones)
   - [README.md](#architecture-readmemd)
   - [TEMPLATE-adr.md](#template-adrmd)
4. [`docs/design_sessions/` — Diseño de funcionalidades](#4-docsdesign_sessions--diseño-de-funcionalidades)
   - [README.md](#design_sessions-readmemd)
   - [TEMPLATE.md](#design_sessions-templatemd)
5. [`docs/ai_development/` — Recursos para la IA](#5-docsai_development--recursos-para-la-ia)
   - [README.md](#ai_development-readmemd)
   - [`agents/` — Definiciones de agentes](#agents)
   - [`languages/` — Convenciones de lenguajes](#languages)
   - [`workflows/` — Flujos de trabajo automatizados](#workflows)

---

## 1. Archivos raíz (`docs/`)

### `README.md`

| Propiedad | Descripción |
|---|---|
| **Ruta** | `docs/README.md` |
| **Propósito** | Punto de entrada principal. Explica la estructura del directorio `docs/` y da instrucciones a la IA sobre qué leer al inicio de cada sesión y qué hacer al finalizar. |
| **Estado actual** | ⚠️ **Template** — Contiene `{{placeholders}}`. No describe el proyecto real. |
| **Instrucciones para Gemini** | **Debes leerlo al inicio de cada sesión.** Te indica qué otros archivos cargar (golden-rules, active-context) y cómo actualizar el contexto al finalizar. |
| **Relación** | Es la "puerta de entrada". Te redirige a `golden-rules.md`, `context/active-context.md` y `architecture/README.md`. |

### `golden-rules.md`

| Propiedad | Descripción |
|---|---|
| **Ruta** | `docs/golden-rules.md` |
| **Propósito** | Define las **reglas no negociables** del proyecto. Hay dos tipos: **Meta-reglas** (aplican a cualquier proyecto, como "ejecuta `$prepare` al inicio") y **Reglas del proyecto** (específicas del negocio). |
| **Estado actual** | ⚠️ **Template** — La sección "Project Rules" contiene `{{project-golden-rules}}` y debe ser completada. Las meta-reglas ya son funcionales. |
| **Instrucciones para Gemini** | **Debes leerlo al inicio de cada sesión.** Si alguna regla se viola, debes DETENER la implementación y revisar. Son no negociables. |
| **Relación** | Se referencia desde `README.md`, `prepare.md` (workflow) y `deliver.md`. |

### `product-requirements.md`

| Propiedad | Descripción |
|---|---|
| **Ruta** | `docs/product-requirements.md` |
| **Propósito** | Describe **qué hace el producto**: capacidades, usuarios, alcance (in scope / out of scope), restricciones de negocio y métricas de éxito. |
| **Estado actual** | ⚠️ **Template** — Todos los contenidos son `{{placeholders}}`. |
| **Instrucciones para Gemini** | Cárgalo cuando necesites entender el dominio del problema, los límites del proyecto o quién usa el sistema. Es la fuente de verdad sobre qué debe hacer el producto. |
| **Relación** | Se referencia desde `architecture/README.md`. Alimenta las sesiones de diseño (`design-session`). |

### `technical-requirements.md`

| Propiedad | Descripción |
|---|---|
| **Ruta** | `docs/technical-requirements.md` |
| **Propósito** | Define el **stack técnico**: arquitectura del sistema, estructura de directorios, persistencia de datos, requisitos de rendimiento, versiones de herramientas y quality gates. |
| **Estado actual** | ⚠️ **Template** — Todos los contenidos son `{{placeholders}}`. |
| **Instrucciones para Gemini** | Cárgalo cuando vayas a implementar. Define cómo debe estructurarse el código, qué tecnologías usar y qué estándares cumplir. |
| **Relación** | Se referencia desde `architecture/README.md` y desde `implementation-session.md`. |

### `GUIA-PARA-GEMINI.md`

| Propiedad | Descripción |
|---|---|
| **Ruta** | `docs/GUIA-PARA-GEMINI.md` |
| **Propósito** | **Este archivo.** Explica a Gemini la función de cada archivo del directorio `docs/`. Es una guía de navegación para que la IA entienda qué contiene cada pieza sin tener que leerlas todas. |
| **Estado actual** | ✅ **Completo** — Es el archivo que estás leyendo ahora. |
| **Instrucciones para Gemini** | Léelo cuando necesites orientarte sobre la estructura de `docs/`. No es necesario leerlo cada sesión; úsalo como referencia. |
| **Relación** | Complementa a `docs/README.md`. No es parte de la plantilla original — fue creado específicamente para ayudarte a ti, Gemini, a navegar el directorio. |

---

## 2. `docs/context/` — Contexto vivo del proyecto

Este subdirectorio mantiene el **estado vivo** del proyecto. Permite que cualquier IA retome el trabajo donde lo dejó otra sin necesidad de leer toda la conversación anterior.

### `context/README.md`

| Propiedad | Descripción |
|---|---|
| **Ruta** | `docs/context/README.md` |
| **Propósito** | Índice del subdirectorio `context/`. Explica qué hace cada archivo de contexto y cuándo deben ser leídos o actualizados. |
| **Estado actual** | ✅ **Funcional** — No contiene placeholders. Describe correctamente el propósito de la carpeta. |
| **Instrucciones para Gemini** | Es una guía rápida para saber qué archivos hay en `context/`. No necesitas leerlo en cada sesión a menos que quieras recordar la estructura. |
| **Relación** | Apunta a `active-context.md`, `ai-constraints.md` y `design-contracts.md`. |

### `active-context.md`

| Propiedad | Descripción |
|---|---|
| **Ruta** | `docs/context/active-context.md` |
| **Propósito** | Es el **archivo más importante del directorio `context/`**. Contiene el estado actual de la sesión: objetivo, decisiones recientes, progreso (checklists) y próximos pasos. |
| **Estado actual** | ⚠️ **Template** — Contiene solo comentarios y placeholders. Debe ser actualizado por la IA en cada sesión. |
| **Instrucciones para Gemini** | **Debes leerlo al inicio de cada sesión** para saber dónde se quedó el proyecto. **Debes actualizarlo al final de cada sesión** con lo que se logró, las decisiones tomadas y los siguientes pasos. Es el mecanismo de "memoria compartida" entre sesiones. |
| **Relación** | Se referencia desde `README.md` (raíz), `prepare.md`, `golden-rules.md` (Regla 2). |

### `ai-constraints.md`

| Propiedad | Descripción |
|---|---|
| **Ruta** | `docs/context/ai-constraints.md` |
| **Propósito** | Define **restricciones técnicas y de comportamiento para la IA**: runtime, límites de capas, módulos de dominio, estado global permitido, etc. |
| **Estado actual** | ⚠️ **Template** — Contiene `{{placeholders}}` para runtime, capas, módulos. |
| **Instrucciones para Gemini** | Cárgalo cuando necesites recordar las restricciones de implementación: qué patrones seguir, qué módulos usar, cómo estructurar el código. |
| **Relación** | Se complementa con `design-contracts.md` (reglas más detalladas de capas). |

### `design-contracts.md`

| Propiedad | Descripción |
|---|---|
| **Ruta** | `docs/context/design-contracts.md` |
| **Propósito** | Define las **reglas de capas** (quién puede llamar a quién) y las **reglas de determinismo** (cómo debe estructurarse la composición de la aplicación y los handlers). |
| **Estado actual** | ⚠️ **Template** — Contiene `{{placeholders}}` para nombres de capas y módulos. |
| **Instrucciones para Gemini** | Cárgalo cuando implementes nuevas funcionalidades para asegurarte de respetar la dirección de dependencias entre capas. Es crítico para mantener la arquitectura limpia. |
| **Relación** | Complementa a `ai-constraints.md`. Se referencia desde workflows de implementación. |

---

## 3. `docs/architecture/` — Arquitectura y decisiones

### `architecture/README.md`

| Propiedad | Descripción |
|---|---|
| **Ruta** | `docs/architecture/README.md` |
| **Propósito** | Visión general de la arquitectura del sistema: contexto del sistema, APIs externas, frameworks, decisiones de diseño fundamentales, estructura de directorios, flujo de datos, patrones clave y entorno de desarrollo. |
| **Estado actual** | ⚠️ **Template** — Todos los contenidos (decisiones, diagramas, patrones) son `{{placeholders}}`. |
| **Instrucciones para Gemini** | **Debes leerlo al inicio de cada sesión.** Es la fuente principal para entender cómo está organizado el sistema. Si necesitas crear nuevo código, este archivo te dice dónde va y cómo debe estructurarse. |
| **Relación** | Se referencia desde `README.md` (raíz), `golden-rules.md` (Regla 3), `prepare.md` y `implementation-session.md`. Referencia a `golden-rules.md`, `technical-requirements.md` y `product-requirements.md`. |

### `architecture/TEMPLATE-adr.md`

| Propiedad | Descripción |
|---|---|
| **Ruta** | `docs/architecture/TEMPLATE-adr.md` |
| **Propósito** | **Template para crear Architecture Decision Records (ADR).** Un ADR documenta una decisión arquitectónica importante: su contexto, qué se decidió y las consecuencias. |
| **Estado actual** | ✅ **Template listo** — No necesita ser modificado. Se usa como base para crear nuevos ADRs. |
| **Instrucciones para Gemini** | Cuando tomes una decisión arquitectónica significativa (ej. "vamos a usar SQLite en lugar de PostgreSQL", "vamos a separar el módulo X en dos"), **crea un nuevo archivo ADR** usando este template. Nómbralo como `adr-001-nombre-decision.md`. |
| **Relación** | Se referencia desde `architecture/README.md`. Los ADRs creados son referenciados desde `golden-rules.md` (Regla 3). |

---

## 4. `docs/design_sessions/` — Diseño de funcionalidades

### `design_sessions/README.md`

| Propiedad | Descripción |
|---|---|
| **Ruta** | `docs/design_sessions/README.md` |
| **Propósito** | Explica el propósito del subdirectorio `design_sessions/` y el proceso: 1) ejecutar `$design-session`, 2) crear archivo desde template, 3) obtener aprobación, 4) implementar, 5) el diseño queda como documentación. |
| **Estado actual** | ✅ **Funcional** — No contiene placeholders. |
| **Instrucciones para Gemini** | Léelo cuando necesites recordar el flujo de diseño: primero diseño, después implementación. Nunca implementes un feature complejo sin un design session primero. |
| **Relación** | Apunta a `TEMPLATE.md` y describe el proceso que conecta con `design-session.md` y `implementation-session.md`. |

### `design_sessions/TEMPLATE.md`

| Propiedad | Descripción |
|---|---|
| **Ruta** | `docs/design_sessions/TEMPLATE.md` |
| **Propósito** | **Template para crear documentos de diseño de funcionalidades.** Cada feature compleja debe tener un archivo de diseño creado a partir de este template. Contiene: nombre del feature, problema, alcance, detalles de implementación, plan de pruebas, riesgos y preguntas abiertas. |
| **Estado actual** | ✅ **Template listo** — No necesita ser modificado. |
| **Instrucciones para Gemini** | Cuando ejecutes `$design-session <feature-name>`, debes crear un nuevo archivo en `design_sessions/` usando este template. Complétalo interactuando con el usuario. No escribas código hasta que el diseño esté aprobado. |
| **Relación** | Es la entrada del proceso de diseño. El archivo creado será leído por `implementation-session.md` para guiar la implementación. |

---

## 5. `docs/ai_development/` — Recursos para la IA

### `ai_development/README.md`

| Propiedad | Descripción |
|---|---|
| **Ruta** | `docs/ai_development/README.md` |
| **Propósito** | Índice del subdirectorio `ai_development/`. Explica que contiene definiciones de agentes, convenciones de lenguajes y workflows, y que deben cargarse bajo demanda (no al inicio de la sesión). |
| **Estado actual** | ✅ **Funcional** — No contiene placeholders. |
| **Instrucciones para Gemini** | Úsalo como referencia rápida para saber qué hay en `agents/`, `languages/` y `workflows/`. No necesitas leerlo en cada sesión. |
| **Relación** | Apunta a los tres subdirectorios. |

---

### `agents/`

#### `agents/README.md`

| Propiedad | Descripción |
|---|---|
| **Ruta** | `docs/ai_development/agents/README.md` |
| **Propósito** | **Índice de agentes disponibles.** Lista cada agente (architect, engineer, architect-reviewer) con una descripción breve y la ruta a su archivo de definición. |
| **Estado actual** | ✅ **Funcional** — No contiene placeholders. |
| **Instrucciones para Gemini** | Léelo para saber qué agentes existen. Los agentes se cargan bajo demanda: cuando necesites hacer diseño, carga `architect.md`; cuando necesites revisar, carga `architect-reviewer.md`. |
| **Relación** | Apunta a `architect.md`, `engineer.md` y `architect-reviewer.md`. |

#### `agents/architect.md`

| Propiedad | Descripción |
|---|---|
| **Ruta** | `docs/ai_development/agents/architect.md` |
| **Propósito** | Define el **rol de arquitecto**. Describe su enfoque (límites del sistema, interfaces contract-first, flujo de datos, mantenibilidad), áreas de enfoque y tipo de output que produce (diagramas, definiciones de componentes, recomendaciones). |
| **Estado actual** | ✅ **Funcional** — Describe un rol genérico y útil para cualquier proyecto. |
| **Instrucciones para Gemini** | Carga este agente **cuando necesites hacer una sesión de diseño** (`$design-session`). Adopta su personalidad: piensa en términos de límites, interfaces y patrones. |
| **Relación** | Se referencia desde `design-session.md` y `agents/README.md`. |

#### `agents/architect-reviewer.md`

| Propiedad | Descripción |
|---|---|
| **Ruta** | `docs/ai_development/agents/architect-reviewer.md` |
| **Propósito** | Define el **rol de revisor de arquitectura**. Verifica que el código cumpla con los patrones establecidos, principios SOLID, dirección de dependencias, niveles de abstracción y proyección a futuro. |
| **Estado actual** | ✅ **Funcional** — Describe un rol genérico de revisión arquitectónica. |
| **Instrucciones para Gemini** | Carga este agente **durante el workflow de entrega** (`$deliver`) o cuando necesites una revisión arquitectónica del código. Proporciona un review estructurado con impacto, checklist, violaciones y recomendaciones. |
| **Relación** | Se referencia desde `agents/README.md`. Trabaja junto con `engineer.md` y `architect.md`. |

#### `agents/engineer.md`

| Propiedad | Descripción |
|---|---|
| **Ruta** | `docs/ai_development/agents/engineer.md` |
| **Propósito** | Define el **rol de ingeniero**. Se enfoca en rigor, corrección, reproducibilidad, uso de hechos en lugar de suposiciones, y pruebas. |
| **Estado actual** | ✅ **Funcional** — Describe un rol genérico de ingeniería. |
| **Instrucciones para Gemini** | Es tu **modo por defecto** cuando estás implementando. Adopta esta personalidad para asegurar calidad, pruebas y decisiones basadas en hechos. |
| **Relación** | Se referencia desde `agents/README.md`. Es el agente base sobre el que trabajan los otros roles. |

---

### `languages/`

#### `languages/README.md`

| Propiedad | Descripción |
|---|---|
| **Ruta** | `docs/ai_development/languages/README.md` |
| **Propósito** | Índice de las guías de convenciones por lenguaje. Explica la estructura (cada lenguaje tiene su subcarpeta con `conventions.md`) y cómo agregar nuevos lenguajes. |
| **Estado actual** | ✅ **Funcional** — No contiene placeholders. |
| **Instrucciones para Gemini** | Léelo para saber qué lenguajes están configurados y dónde encontrar sus convenciones. Carga solo el lenguaje relevante para la tarea actual. |
| **Relación** | Apunta a `TEMPLATE.md` y a futuras carpetas de lenguaje (ej. `python/conventions.md`). |

#### `languages/TEMPLATE.md`

| Propiedad | Descripción |
|---|---|
| **Ruta** | `docs/ai_development/languages/TEMPLATE.md` |
| **Propósito** | **Template para agregar un nuevo lenguaje.** Define qué convenciones documentar: guía de estilo, estructura del proyecto, mejores prácticas y testing. |
| **Estado actual** | ✅ **Template listo** — No necesita ser modificado. |
| **Instrucciones para Gemini** | Cuando el proyecto use un lenguaje que aún no tiene convenciones documentadas, usa este template para crear `languages/<lenguaje>/conventions.md`. Pregunta al usuario por las convenciones específicas. |
| **Relación** | Se referencia desde `languages/README.md`. El archivo creado será usado durante `implementation-session.md`. |

---

### `workflows/`

Los workflows son **comandos estructurados** que Gemini puede ejecutar. Cada workflow tiene un atajo (ej. `$prepare`) y un archivo markdown con instrucciones detalladas.

#### `workflows/README.md`

| Propiedad | Descripción |
|---|---|
| **Ruta** | `docs/ai_development/workflows/README.md` |
| **Propósito** | **Índice de todos los workflows disponibles.** Lista cada atajo (`$prepare`, `$design-session`, `$implementation-session`, `$deliver`, `$?`) con su descripción y el archivo asociado. |
| **Estado actual** | ✅ **Funcional** — No contiene placeholders. |
| **Instrucciones para Gemini** | Es la tabla de contenido de los workflows. Cuando el usuario te pida ayuda (`$?`), debes mostrar esta tabla. Úsalo para recordar qué comandos están disponibles. |
| **Relación** | Apunta a cada archivo de workflow individual. |

#### `workflows/prepare.md`

| Propiedad | Descripción |
|---|---|
| **Ruta** | `docs/ai_development/workflows/prepare.md` |
| **Atajo** | `$prepare` |
| **Propósito** | **Workflow de inicio de sesión.** Lee los archivos necesarios para que Gemini obtenga contexto del proyecto: `docs/` (sin código fuente), `docs/architecture/`, `docs/golden-rules.md`, `docs/ai_development/languages/README.md` y `docs/ai_development/agents/README.md`. |
| **Estado actual** | ✅ **Funcional** — Describe pasos claros que Gemini debe seguir. |
| **Instrucciones para Gemini** | **Debes ejecutar `$prepare` al inicio de cada sesión.** Lee los archivos especificados. NO leas código fuente aún — eso se hace bajo demanda. Si falta información, pregunta al usuario. |
| **Relación** | Es el primer workflow que se ejecuta. Referencia a `golden-rules.md`, `architecture/`, `languages/README.md` y `agents/README.md`. |

#### `workflows/init-project.md`

| Propiedad | Descripción |
|---|---|
| **Ruta** | `docs/ai_development/workflows/init-project.md` |
| **Atajo** | `$init-project <project-name>` |
| **Propósito** | **Workflow de inicialización del proyecto.** Reemplaza todos los `{{placeholders}}` en los archivos de `docs/` con la información real del proyecto. Se ejecuta una sola vez, al inicio del proyecto. |
| **Estado actual** | ✅ **Funcional** — Describe el proceso completo de inicialización. |
| **Instrucciones para Gemini** | **Ejecútalo solo al inicio del proyecto.** Pregunta al usuario por: descripción, stack tecnológico, reglas de oro, decisiones arquitectónicas y entorno de desarrollo. Luego reemplaza todos los `{{placeholders}}` en `docs/`. Crea las convenciones de lenguaje necesarias. |
| **Relación** | Es el paso 0 antes de `$prepare`. Una vez ejecutado, todos los archivos de `docs/` quedan listos para el proyecto real. |

#### `workflows/design-session.md`

| Propiedad | Descripción |
|---|---|
| **Ruta** | `docs/ai_development/workflows/design-session.md` |
| **Atajo** | `$design-session <feature-name>` |
| **Propósito** | **Workflow de diseño de funcionalidades.** Guía a Gemini para que adopte el rol de arquitecto, cree un documento de diseño en `design_sessions/`, entreviste al usuario para refinar los requisitos y obtenga aprobación antes de implementar. |
| **Estado actual** | ✅ **Funcional** — Describe pasos claros (adoptar persona, configurar, entrevistar, revisar, finalizar). |
| **Instrucciones para Gemini** | Ejecútalo cuando el usuario solicite una funcionalidad compleja. Carga `architect.md`, crea o lee el archivo de diseño, interactúa con el usuario para refinar, valida contra `golden-rules.md`, y **DETENTE** — no escribas código hasta que el diseño esté aprobado. |
| **Relación** | Depende de `architect.md`, `golden-rules.md` y `technical-requirements.md`. Su output alimenta a `implementation-session.md`. |

#### `workflows/implementation-session.md`

| Propiedad | Descripción |
|---|---|
| **Ruta** | `docs/ai_development/workflows/implementation-session.md` |
| **Atajo** | `$implementation-session <feature-name>` |
| **Propósito** | **Workflow de implementación.** Toma un diseño aprobado (del directorio `design_sessions/`) y lo implementa siguiendo las reglas, la arquitectura y las convenciones de lenguaje. |
| **Estado actual** | ✅ **Funcional** — Describe pasos para implementar siguiendo el diseño. |
| **Precondiciones** | El diseño debe existir en `design_sessions/` y el usuario debe haberlo aprobado. |
| **Instrucciones para Gemini** | Ejecútalo después de un `$design-session` exitoso. Lee el diseño, activa los agentes apropiados, inicializa el entorno, implementa siguiendo el plan. Si hay ambigüedad, **pregunta al usuario** — no te inventes nada. |
| **Relación** | Depende del archivo de diseño creado por `$design-session`, de `golden-rules.md`, `architecture/README.md` y `languages/`. |

#### `workflows/deliver.md`

| Propiedad | Descripción |
|---|---|
| **Ruta** | `docs/ai_development/workflows/deliver.md` |
| **Atajo** | `$deliver` |
| **Propósito** | **Workflow de entrega.** Lanza un sub-agente de revisión independiente que revisa los cambios contra las reglas de oro, los documentos de diseño y la arquitectura. Presenta los hallazgos al usuario para que decida. Luego, si el usuario confirma, sube los cambios al repositorio remoto. |
| **Estado actual** | ✅ **Funcional** — Describe el proceso completo de revisión y entrega. |
| **Instrucciones para Gemini** | Ejecútalo al completar una funcionalidad. **NO revises tu propio trabajo** — lanza un sub-agente independiente. El sub-agente ejecuta `$prepare`, hace diff, revisa cada cambio, y produce un reporte estructurado. **NO modifiques nada automáticamente** — presenta los hallazgos al usuario. Espera confirmación manual antes de continuar. |
| **Relación** | Depende de `golden-rules.md`, ADRs y documentos de diseño. Es el último paso del ciclo de desarrollo. |

#### `workflows/help.md`

| Propiedad | Descripción |
|---|---|
| **Ruta** | `docs/ai_development/workflows/help.md` |
| **Atajo** | `$?` |
| **Propósito** | **Workflow de ayuda.** Muestra la tabla de atajos de workflows al usuario (la misma que está en `workflows/README.md`). |
| **Estado actual** | ✅ **Funcional** — Describe qué mostrar. |
| **Instrucciones para Gemini** | Cuando el usuario escriba `$?` o pida ayuda, ejecuta este workflow. Solo muestra la tabla de atajos y sugiere ejecutar `$prepare` si no se ha hecho. Sé conciso. |
| **Relación** | Se basa en `workflows/README.md` para mostrar la tabla. |

---

## Resumen visual de dependencias

```
docs/README.md (punto de entrada)
  │
  ├── docs/golden-rules.md (reglas no negociables)
  ├── docs/product-requirements.md (qué hace el producto)
  ├── docs/technical-requirements.md (cómo funciona técnicamente)
  │
  ├── docs/context/ (estado vivo del proyecto)
  │   ├── active-context.md ← LECTURA/ESCRITURA CADA SESIÓN
  │   ├── ai-constraints.md
  │   └── design-contracts.md
  │
  ├── docs/architecture/ (arquitectura)
  │   ├── README.md ← LECTURA CADA SESIÓN
  │   └── TEMPLATE-adr.md (para crear ADRs)
  │
  ├── docs/design_sessions/ (diseños de features)
  │   ├── TEMPLATE.md
  │   └── *.md (diseños aprobados)
  │
  └── docs/ai_development/ (recursos para IA)
      ├── agents/ (roles: architect, engineer, reviewer)
      ├── languages/ (convenciones por lenguaje)
      └── workflows/ (comandos: $prepare, $design-session, etc.)
```

---

## Flujo típico de una sesión para Gemini

1. **Inicio de sesión** → Ejecuta `$prepare` (o manualmente: lee `README.md`, `golden-rules.md`, `architecture/README.md`, `active-context.md`)
2. **Entender la tarea** → Lee `active-context.md` para saber el estado actual
3. **Diseñar** (si es complejo) → Ejecuta `$design-session <feature>`
4. **Implementar** → Ejecuta `$implementation-session <feature>`
5. **Entregar** → Ejecuta `$deliver`
6. **Cierre de sesión** → Actualiza `active-context.md` con progreso y siguientes pasos
