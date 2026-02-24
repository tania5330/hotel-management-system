#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Sistema de Gestión Hotelera
Punto de entrada principal de la aplicación
"""

import streamlit as st
from config.settings import settings as app_settings
from services.database_service import DatabaseService
import sys
import os
import logging

# Configuración inicial de la página
st.set_page_config(
    page_title=app_settings.APP_NAME,
    page_icon="🏨",
    layout="wide",
    initial_sidebar_state="auto"
)

# Configuración global de logging
logs_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logs")
try:
    os.makedirs(logs_dir, exist_ok=True)
except:
    pass
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    handlers=[
        logging.FileHandler(os.path.join(logs_dir, "app.log"), encoding="utf-8"),
        logging.StreamHandler(sys.stdout)
    ]
)

# Inicializar base de datos si es necesario
@st.cache_resource
def init_database():
    """Inicializar base de datos (solo una vez)"""
    try:
        # Primero verificar conexión
        if not DatabaseService.check_connection():
            st.error("""
            ❌ **No se puede conectar a PostgreSQL**
            
            Por favor, verifica:
            1. Que PostgreSQL esté instalado
            2. Que el servicio esté corriendo (services.msc)
            3. Que las credenciales en .env sean correctas
            """)
            return False
        
        # Luego inicializar
        return DatabaseService.init_database()
        
    except Exception as e:
        st.error(f"Error inicializando la base de datos: {e}")
        return False

# Verificar e inicializar BD
db_initialized = init_database()

if not db_initialized:
    st.warning("""
    ⚠️ **La aplicación funcionará con funcionalidad limitada**
    
    Algunas características requieren conexión a base de datos.
    Puedes:
    1. Verificar la instalación de PostgreSQL
    2. Ejecutar manualmente: `python scripts/setup_db.py`
    3. Continuar igualmente (modo lectura)
    """)
    
    if st.button("🔄 Reintentar conexión"):
        st.rerun()

# Importar vistas después de la inicialización
from views.login_view import show_login
from views.dashboard_view import show_dashboard
from views.clientes_view import show_clientes
from views.habitaciones_view import show_habitaciones
from views.reservas_view import show_reservas
from views.checkin_checkout_view import show_checkin_checkout
from views.consumos_view import show_consumos
from views.pagos_view import show_pagos
from views.estadisticas_view import show_estadisticas
from views.reportes_view import show_reportes

def main():
    """Función principal de la aplicación"""
    
    # Inicializar estado de sesión
    if 'page' not in st.session_state:
        st.session_state['page'] = 'login'
    
    # Sidebar - Solo visible si está autenticado
    if 'user' in st.session_state:
        with st.sidebar:
            try:
                st.image("img/logo.png")
            except:
                st.markdown("# 🏨")
            
            st.title(f"Hotel Management")
            st.markdown(f"👤 **Usuario:** {st.session_state['user']['nombre']}")
            st.markdown(f"🔰 **Rol:** {st.session_state['user']['rol']}")
            st.markdown("---")
            
            # Menú de navegación
            menu_options = {
                "📊 Dashboard": "dashboard",
                "👥 Clientes": "clientes",
                "🛏️ Habitaciones": "habitaciones",
                "📅 Reservas": "reservas",
                "✅ Check-in/out": "checkin",
                "🍽️ Consumos": "consumos",
                "💰 Pagos": "pagos",
                "📈 Estadísticas": "estadisticas",
                "📑 Reportes": "reportes"
            }
            
            for label, page in menu_options.items():
                if st.sidebar.button(label, use_container_width=True):
                    st.session_state['page'] = page
                    st.rerun()
            
            st.sidebar.markdown("---")
            if st.sidebar.button("🚪 Cerrar Sesión", use_container_width=True):
                from controllers.auth_controller import AuthController
                from config.database import get_db
                
                try:
                    db = next(get_db())
                    auth = AuthController(db)
                    auth.logout()
                except:
                    pass  # Si hay error de BD, igual cerramos sesión
                
                st.session_state['page'] = 'login'
                st.rerun()
    
    # Enrutamiento
    if st.session_state['page'] == 'login':
        show_login()
    elif st.session_state['page'] == 'dashboard':
        show_dashboard()
    elif st.session_state['page'] == 'clientes':
        show_clientes()
    elif st.session_state['page'] == 'habitaciones':
        show_habitaciones()
    elif st.session_state['page'] == 'reservas':
        show_reservas()
    elif st.session_state['page'] == 'checkin':
        show_checkin_checkout()
    elif st.session_state['page'] == 'consumos':
        show_consumos()
    elif st.session_state['page'] == 'pagos':
        show_pagos()
    elif st.session_state['page'] == 'estadisticas':
        show_estadisticas()
    elif st.session_state['page'] == 'reportes':
        show_reportes()
    else:
        st.error(f"Página no encontrada: {st.session_state['page']}")

if __name__ == "__main__":
    main()
