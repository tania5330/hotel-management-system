from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from .settings import settings

# Crear engine de base de datos (compatible con Render PostgreSQL)
engine = create_engine(
    settings.DATABASE_URL,
    pool_size=5,
    max_overflow=10,
    pool_pre_ping=True,
    pool_recycle=300,  # Renovar conexiones para Render/cloud
)

# Crear fábrica de sesiones
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def init_db_tables():
    """Crea todas las tablas en la BD según los modelos SQLAlchemy (despliegue Render/Streamlit Cloud)."""
    # Importar todos los modelos para que se registren en la metadata
    import models.cliente  # noqa: F401
    import models.habitacion  # noqa: F401
    import models.reserva  # noqa: F401
    import models.estancia  # noqa: F401
    import models.consumo  # noqa: F401
    import models.pago  # noqa: F401
    import models.usuario  # noqa: F401
    from models.base import BaseModel
    BaseModel.metadata.create_all(bind=engine)


# Dependencia para obtener sesión de BD
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()