from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from config.settings import settings
import streamlit as st
import os
from pathlib import Path
import logging

class DatabaseService:
    """Servicio para inicializar y verificar la base de datos (local y Render/Streamlit Cloud)."""

    @staticmethod
    def init_database():
        """Inicializar la base de datos: crear tablas con SQLAlchemy y seed si está vacía."""
        try:
            if not DatabaseService.check_connection():
                st.error("No se puede conectar a PostgreSQL. Verifica DATABASE_URL o .env.")
                return False

            from sqlalchemy import inspect
            engine = create_engine(settings.DATABASE_URL)
            inspector = inspect(engine)
            tables = inspector.get_table_names()

            # Pocas tablas o vacía: crear tablas con SQLAlchemy y datos iniciales (despliegue Render/Streamlit)
            if len(tables) < 5:
                st.info("Base de datos vacía. Creando tablas con SQLAlchemy y datos iniciales...")
                return DatabaseService._init_with_sqlalchemy()
            else:
                logging.info("Base de datos ya inicializada")
                return True

        except Exception as e:
            st.error(f"Error inicializando base de datos: {e}")
            return False

    @staticmethod
    def _init_with_sqlalchemy():
        """Crear tablas con SQLAlchemy (init_db_tables) y ejecutar seed de datos iniciales."""
        try:
            from config.database import init_db_tables
            init_db_tables()

            # Seed: admin, tipos habitación, habitaciones, productos
            from scripts.seed_data import run_seed
            run_seed()

            st.success("Base de datos inicializada correctamente (tablas + datos iniciales)")
            return True
        except Exception as e:
            st.error(f"Error creando tablas o seed: {e}")
            return False
    
    @staticmethod
    def reset_database():
        """Reiniciar la base de datos completamente (solo uso local/desarrollo)."""
        try:
            engine = create_engine(settings.DATABASE_URL)
            with engine.connect() as conn:
                conn.execute(text("""
                    SELECT pg_terminate_backend(pid)
                    FROM pg_stat_activity
                    WHERE datname = current_database() AND pid <> pg_backend_pid()
                """))
                conn.commit()
                conn.execute(text("DROP SCHEMA public CASCADE"))
                conn.execute(text("CREATE SCHEMA public"))
                conn.commit()
            return DatabaseService._init_with_sqlalchemy()
        except Exception as e:
            st.error(f"Error reiniciando base de datos: {e}")
            return False
    
    @staticmethod
    def check_connection():
        """Verificar conexión a la base de datos"""
        try:
            engine = create_engine(settings.DATABASE_URL)
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            return True
        except Exception as e:
            st.error(f"Error de conexión a PostgreSQL: {e}")
            st.info("""
            📌 **Para solucionar:**
            1. Verifica que PostgreSQL esté instalado
            2. Verifica que el servicio esté corriendo (services.msc)
            3. Verifica las credenciales en el archivo .env
            """)
            return False
    
    @staticmethod
    def get_tables_info():
        """Obtener información de las tablas"""
        try:
            from sqlalchemy import inspect
            engine = create_engine(settings.DATABASE_URL)
            inspector = inspect(engine)
            
            tables = inspector.get_table_names()
            info = {}
            
            for table in tables:
                columns = inspector.get_columns(table)
                info[table] = {
                    'column_count': len(columns),
                    'columns': [c['name'] for c in columns]
                }
            
            return info
            
        except Exception as e:
            st.error(f"Error obteniendo información de tablas: {e}")
            return {}
