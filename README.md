# Logging Service

API REST para centralizar eventos de la aplicación (errores HTTP, acciones de usuario, eventos de sistema). Construida con FastAPI + Beanie + MongoDB.

## Stack

- **FastAPI** — framework HTTP
- **Beanie** — ODM async para MongoDB (Pydantic + Motor)
- **MongoDB** — base de datos
- **Supabase** — autenticación JWT (ES256)

## Endpoints

```
POST /api/v1/events/   Crear evento
GET  /api/v1/events/   Listar eventos (filtros: type, level, module, http_method, limit)
```

Todos los endpoints requieren `Authorization: Bearer <access_token>` con un token válido de Supabase.

## Puesta en marcha

### 1. Requisitos previos

- Python 3.10+
- MongoDB corriendo en `localhost:27017`
- Proyecto Supabase existente

### 2. Entorno virtual

```sh
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 3. Variables de entorno

Crea un fichero `.env` en la raíz del proyecto:

```env
MONGODB_URL=mongodb://localhost:27017
MONGODB_DB=logging_db
ENV=local
SUPABASE_URL=https://xxxxxx.supabase.co
```

> **`SUPABASE_URL`** — URL base de tu proyecto Supabase. La encuentras en:
> Supabase → Settings → General → Project URL
> Ejemplo: `https://nypigmqjgxeeckwuqdzz.supabase.co`

### 4. Arrancar el servidor

```sh
uvicorn app.main:app --reload
```

Swagger UI disponible en `http://localhost:8000/docs` (solo en `ENV=local`).

## Autenticación en Swagger

1. Obtén el `access_token` desde el frontend (o desde Supabase Auth directamente).
2. En Swagger UI, haz clic en **Authorize** (candado).
3. Introduce el token en el campo `HTTPBearer`.

## Estructura del proyecto

```
app/
├── main.py                     # Entry point + lifespan
├── core/
│   ├── config.py               # Settings (.env)
│   ├── database.py             # Conexión MongoDB + Beanie
│   ├── auth.py                 # Validación JWT Supabase (JWKS)
│   └── middleware.py           # Auto-log de errores HTTP 4xx/5xx
└── modules/events/
    ├── model.py                # Documento Beanie (colección "events")
    ├── schema.py               # EventCreate / EventResponse / EventFilter
    ├── repository.py           # Queries MongoDB
    ├── factory.py              # Construcción de eventos
    ├── service.py              # Lógica de negocio
    └── router.py               # Endpoints FastAPI
```
