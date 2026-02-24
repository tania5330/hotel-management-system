import streamlit as st
from controllers.auth_controller import AuthController
from config.database import get_db
from services.database_service import DatabaseService

def show_login():
    """Mostrar pantalla de login"""
    
    # Centrar el contenido
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.title("🏨 Sistema de Gestión Hotelera")
        st.markdown("---")
        
        with st.form("login_form"):
            username = st.text_input("👤 Usuario")
            password = st.text_input("🔐 Contraseña", type="password")
            
            submitted = st.form_submit_button("Iniciar Sesión", use_container_width=True)
            
            if submitted:
                if not username or not password:
                    st.error("Por favor complete todos los campos")
                else:
                    # Obtener sesión de BD
                    db = next(get_db())
                    auth = AuthController(db)
                    
                    if auth.login(username, password):
                        st.success("¡Login exitoso!")
                        st.session_state['page'] = 'dashboard'
                        st.rerun()
                    else:
                        st.error("Usuario o contraseña incorrectos")
        
        st.markdown("---")
        st.caption(f"Versión 1.0.0 | Desarrollado para gestión hotelera")
        
        # Verificar conexión a BD
        if not DatabaseService.check_connection():
            st.error("⚠️ No se puede conectar a la base de datos")
