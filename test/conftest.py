import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from config.settings import settings
from sqlalchemy import text

# Crear engine y fábrica de sesiones para pruebas
engine = create_engine(settings.DATABASE_URL)
TestSession = sessionmaker(bind=engine, autocommit=False, autoflush=False)

@pytest.fixture
def db_session():
    """Fixture de sesión de BD para pruebas"""
    # Corrección de esquema para pruebas: asegurar columna updated_at en reservas_habitaciones
    with engine.connect() as conn:
        res = conn.execute(text("""
            SELECT EXISTS (
                SELECT 1 FROM information_schema.columns 
                WHERE table_name='reservas_habitaciones' AND column_name='updated_at'
            )
        """))
        exists = res.scalar()
        if not exists:
            conn.execute(text("ALTER TABLE reservas_habitaciones ADD COLUMN updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP"))
            conn.execute(text("""
                CREATE OR REPLACE FUNCTION update_updated_at_column()
                RETURNS TRIGGER AS $$
                BEGIN
                    NEW.updated_at = CURRENT_TIMESTAMP;
                    RETURN NEW;
                END;
                $$ LANGUAGE plpgsql;
            """))
            conn.execute(text("""
                DROP TRIGGER IF EXISTS update_reservas_habitaciones_updated_at ON reservas_habitaciones;
            """))
            conn.execute(text("""
                CREATE TRIGGER update_reservas_habitaciones_updated_at 
                BEFORE UPDATE ON reservas_habitaciones
                FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
            """))
            conn.commit()
        # Correcciones para consumos y pagos
        for tabla in ['consumos', 'pagos']:
            res = conn.execute(text(f"""
                SELECT EXISTS (
                    SELECT 1 FROM information_schema.columns 
                    WHERE table_name='{tabla}' AND column_name='updated_at'
                )
            """))
            exists = res.scalar()
            if not exists:
                conn.execute(text(f"ALTER TABLE {tabla} ADD COLUMN updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP"))
                conn.execute(text(f"DROP TRIGGER IF EXISTS update_{tabla}_updated_at ON {tabla};"))
                conn.execute(text(f"""
                    CREATE TRIGGER update_{tabla}_updated_at 
                    BEFORE UPDATE ON {tabla}
                    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
                """))
                conn.commit()
    session = TestSession()
    try:
        yield session
    finally:
        # Cerrar sesión sin manipular transacciones para evitar conflictos con controladores
        session.close()
