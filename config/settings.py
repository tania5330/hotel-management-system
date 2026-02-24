import os

# Cargar .env solo si existe (en producción Render/Streamlit Cloud usan variables de entorno)
_env_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '.env')
if os.path.isfile(_env_path):
    from dotenv import load_dotenv
    load_dotenv(_env_path)


def _normalize_database_url(url: str) -> str:
    """Render y otros proveedores suelen dar postgres://; SQLAlchemy requiere postgresql://."""
    if url and url.strip().startswith('postgres://'):
        return url.strip().replace('postgres://', 'postgresql://', 1)
    return url.strip() if url else ''


def _get_database_url() -> str:
    """Obtiene la URL de BD: DATABASE_URL (Render) o construida desde variables."""
    url = os.getenv('DATABASE_URL')
    if url:
        return _normalize_database_url(url)
    return (
        f"postgresql://{os.getenv('DB_USER', 'postgres')}:{os.getenv('DB_PASSWORD', 'postgres')}"
        f"@{os.getenv('DB_HOST', 'localhost')}:{os.getenv('DB_PORT', '5432')}/{os.getenv('DB_NAME', 'hotel_management')}"
    )


class Settings:
    # Database (compatible con Render PostgreSQL y local)
    DATABASE_URL = _get_database_url()

    # App
    APP_NAME = os.getenv('APP_NAME', 'Hotel Management System')
    APP_VERSION = os.getenv('APP_VERSION', '1.0.0')
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key')
    SESSION_TIMEOUT = int(os.getenv('SESSION_TIMEOUT', '3600'))

    # Paths
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    REPORTS_DIR = os.path.join(BASE_DIR, 'reports')


settings = Settings()
