# Despliegue en Streamlit Cloud + Render

## 1. Base de datos en Render

1. Entra en [Render](https://render.com) y crea una base de datos **PostgreSQL**.
2. En el panel de la BD, copia la **Internal Database URL** (o **External** si vas a conectar desde fuera de Render).
3. La URL suele ser tipo: `postgres://usuario:contraseña@host:5432/nombre_bd`. La app la convierte automáticamente a `postgresql://` si hace falta.

## 2. Subir el proyecto a GitHub

En la raíz del proyecto ya está inicializado Git con un commit. Solo falta crear el repo en GitHub y enlazarlo:

1. Crea un **repositorio nuevo** en GitHub (sin README, sin .gitignore).
2. En tu máquina, en la carpeta del proyecto, ejecuta (sustituye `TU_USUARIO` y `hotel-management-system` por tu usuario y nombre del repo):

```bash
git remote add origin https://github.com/TU_USUARIO/hotel-management-system.git
git branch -M main
git push -u origin main
```

Si usas SSH:

```bash
git remote add origin git@github.com:TU_USUARIO/hotel-management-system.git
git branch -M main
git push -u origin main
```

## 3. Desplegar en Streamlit Cloud

1. Entra en [share.streamlit.io](https://share.streamlit.io) e inicia sesión con GitHub.
2. **New app** → elige el repositorio `hotel-management-system`.
3. **Main file path:** `run.py`
4. En **Advanced settings** → **Secrets**, añade:

```toml
DATABASE_URL = "postgresql://usuario:contraseña@host:5432/nombre_bd"
```

(Pega la URL de Render; si es `postgres://`, puedes dejarla así y la app la normaliza.)

5. **Deploy**. La primera vez la app creará las tablas con SQLAlchemy y cargará datos iniciales.
6. Acceso: usuario **admin**, contraseña **admin123**.

## Variables de entorno (resumen)

| Variable       | Uso local (.env)     | Producción (Streamlit Secrets / Render) |
|----------------|----------------------|----------------------------------------|
| `DATABASE_URL` | Opcional             | **Requerida** (URL de Render)          |
| `SECRET_KEY`   | Opcional             | Recomendada en producción              |

Para desarrollo local sin Render puedes seguir usando `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD` en `.env` en lugar de `DATABASE_URL`.
