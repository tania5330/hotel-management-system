import streamlit as st
from sqlalchemy.orm import Session
from models.usuario import Usuario
from datetime import datetime

class AuthController:
    def __init__(self, db: Session):
        self.db = db
    
    def login(self, username: str, password: str) -> bool:
        """Autenticar usuario"""
        usuario = self.db.query(Usuario).filter(
            Usuario.username == username,
            Usuario.activo == True
        ).first()
        
        if usuario and usuario.check_password(password):
            # Actualizar último login
            usuario.last_login = datetime.now()
            self.db.commit()
            
            # Guardar en sesión
            st.session_state['user'] = {
                'id': usuario.id,
                'username': usuario.username,
                'nombre': usuario.nombre_completo,
                'rol': usuario.rol
            }
            return True
        return False
    
    def logout(self):
        """Cerrar sesión"""
        if 'user' in st.session_state:
            del st.session_state['user']
    
    def check_auth(self):
        """Verificar si hay sesión activa"""
        return 'user' in st.session_state
    
    def get_current_user(self):
        """Obtener usuario actual"""
        return st.session_state.get('user')