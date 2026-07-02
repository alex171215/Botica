# Migración a Entorno Web / Nube

Este documento resume las opciones para migrar el Sistema Botica desde la aplicación de escritorio (customtkinter + SQLite) a un entorno en la nube con acceso multiusuario, auto-actualización vía navegador y disponibilidad remota.

**Importante:** El proyecto actual (`Proyecto_Botica`) sigue funcionando en paralelo. Se recomienda crear un repositorio nuevo (ej. `Botica-Web`) para estos cambios sin afectar el sistema en producción.

---

## Comparativa de Servicios Gratuitos

| Servicio | DB Gratis | Almacenamiento | Usuarios | Ideal para |
|----------|-----------|----------------|----------|------------|
| **Supabase** | PostgreSQL 500 MB | 1 GB | 50,000 MAU | Opción B (backend completo) |
| **Neon** | PostgreSQL 500 MB | Ilimitado | — | Opción A (solo DB) |
| **Render** | PostgreSQL 1 GB | — | — | Opción C (Flask + DB) |
| **Railway** | PostgreSQL 250 MB | 1 GB | — | Opción C |

Costo estimado mensual: **$0** (todos tienen tier gratuito suficiente para este proyecto).

---

## Opción A: Desktop + PostgreSQL en la nube (mínimo cambio)

Conserva la aplicación de escritorio actual pero conecta a una base de datos PostgreSQL en la nube en vez de SQLite local.

```
PC Centro Médico 1 ─┐
PC Centro Médico 2 ─┼── Internet ─── PostgreSQL en Neon/Render
PC Centro Médico 3 ─┘
```

### Cambios necesarios

| Archivo | Cambio |
|---------|--------|
| `controlador_admin.py` | `conectar_db()` → psycopg2 en vez de sqlite3 |
| `automatizar_facturas.py` | Cambiar `?` a `%s` en queries |
| Todos los .py con SQL | 67 consultas: `AUTOINCREMENT` → `SERIAL`, `INSERT OR IGNORE` → `ON CONFLICT DO NOTHING`, `lastrowid` → `RETURNING id` |
| Nuevo | `requirements.txt` con `psycopg2-binary` |

### Tiempo estimado: 1-2 días

### Ventajas
- No reescribe la UI
- Datos compartidos entre PCs
- Outlook sync sigue funcionando (en Windows)

### Desventajas
- Cada PC necesita instalar el .exe
- No accesible desde celular/web
- Sin auto-update real (sigue siendo .exe)

---

## Opción B: App web con Supabase (backend completo)

Supabase proporciona PostgreSQL + API REST + Autenticación + Almacenamiento. El frontend se construye como página web.

```
                    ┌── Browser PC 1 ──┐
Supabase (nube) ────┼── Browser PC 2 ──┼── Sin instalación
                    └── Browser Cel ───┘
```

### Componentes

| Capa | Tecnología |
|------|-----------|
| Base de datos | Supabase PostgreSQL (500 MB gratis) |
| API | Supabase REST API (auto-generada desde esquema) |
| Autenticación | Supabase Auth (email/contraseña o magic link) |
| Backend lógico | Supabase Edge Functions (Deno) o Python backend separado |
| Frontend | **Opción A:** Flet (Python → Flutter web, reusa ~70% del código actual) |
| | **Opción B:** Flask + Jinja2 (HTML tradicional, más control) |
| | **Opción C:** React/Next.js (más moderno, más complejo) |

### Tiempo estimado

| Sub-opción | Tiempo |
|-----------|--------|
| Con **Flet** (Python puro, similar a customtkinter) | 1-2 semanas |
| Con **Flask** (HTML + Jinja2) | 2-3 semanas |
| Con **React** | 3-4 semanas |

### Ventajas
- Cero instalación en PCs (solo navegador)
- Acceso desde celular
- Actualizaciones instantáneas (solo recargar página)
- Multi-usuario nativo

### Desventajas
- Requiere reescribir la UI completa
- Outlook sync no funciona en servidor (hay que cambiar a subida manual de XML)
- Más complejidad de despliegue

---

## Opción C: Flask + PostgreSQL (full control)

Backend Python completo con Flask/FastAPI, frontend web, y PostgreSQL. Más control que Supabase pero más trabajo manual.

```
Cliente (browser) ←→ Flask API + Jinja2 ←→ PostgreSQL (Render/Neon)
```

### Tiempo estimado: 3-4 semanas

### Ventajas
- Control total del backend
- Puede reutilizar `controlador_admin.py` casi completo
- Se despliega en Render gratis

### Desventajas
- Más código boilerplate (auth, API, sesiones)
- Render gratis duerme el servicio a los 15 min de inactividad

---

## Plan Sugerido (orden recomendado)

### Fase 1 — Inmediato (lo que ya tienen funcionando)

```
✅ App escritorio + SQLite local + auto-actualización vía GitHub Releases
```

### Fase 2 — Próximo paso (1-2 días)

```
Migrar BD a PostgreSQL en la nube (Opción A)
→ Mismos .exe, pero datos compartidos entre PCs
```

### Fase 3 — Mediano plazo (1-2 semanas)

```
Construir frontend web con Flet + Supabase backend (Opción B con Flet)
→ Navegador, cero instalación, auto-update real
```

### Fase 4 — Futuro

```
App web completa con React/Next.js si se necesita más escalabilidad
```

---

## Preguntas para decidir

1. **¿Necesitan 2+ personas usando el sistema al mismo tiempo desde distintos PCs?**
   - Sí → Migrar a web o al menos PostgreSQL en la nube
   - No → El escritorio actual basta

2. **¿Necesitan acceder desde celular o desde casa?**
   - Sí → Web obligatorio
   - No → Escritorio suficiente

3. **¿El personal técnico del centro médico puede instalar un .exe en cada PC?**
   - Sí → Desktop + PostgreSQL nube es viable
   - No → Web es mejor

4. **¿Cuánto tiempo pueden esperar por la migración?**
   - Días → Opción A (solo BD en nube)
   - Semanas → Opción B con Flet
   - Indiferente → Opción C completa
