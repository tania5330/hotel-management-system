# 🏨 Sistema de Gestión Hotelera

Sistema completo para la gestión de hoteles desarrollado con Python, Streamlit y PostgreSQL.

## 📋 Características

- ✅ Gestión de clientes (altas, bajas, modificaciones)
- ✅ Gestión de habitaciones y tipos
- ✅ Sistema de reservas con verificación de disponibilidad
- ✅ Check-in / Check-out
- ✅ Registro de consumos durante la estancia
- ✅ Gestión de pagos
- ✅ Dashboard con KPIs en tiempo real
- ✅ Estadísticas descriptivas y gráficos
- ✅ Generación de reportes PDF
- ✅ Autenticación de usuarios

## 🚀 Requisitos Previos

- Python 3.9+
- PostgreSQL 12+
- pip (gestor de paquetes de Python)

## 🌐 Despliegue en Streamlit Cloud + Render (PostgreSQL)

1. **Crear base de datos en Render**
   - Entra en [Render](https://render.com) → New → PostgreSQL.
   - Copia la **Internal Database URL** (o External si conectas desde fuera de Render).

2. **Subir el proyecto a GitHub**
   - Crea un repositorio en GitHub y sube este código (ver sección Git más abajo).

3. **Desplegar en Streamlit Cloud**
   - Entra en [share.streamlit.io](https://share.streamlit.io) y conecta tu repositorio.
   - **Main file path:** `run.py`
   - En **Secrets** (Settings → Secrets) agrega:
   ```toml
   DATABASE_URL = "postgresql://usuario:contraseña@host:5432/nombre_bd"
   ```
   (Si Render te dio `postgres://`, Streamlit y la app lo convierten a `postgresql://` automáticamente.)

4. **Primera ejecución**
   - La app crea las tablas con SQLAlchemy y carga datos iniciales (usuario `admin` / `admin123`).

---

## 📦 Instalación local

1. **Clonar el repositorio**
```bash
git clone <url-del-repositorio>
cd hotel-management-system