from sqlalchemy import Column, Integer, String, Boolean, DateTime, DateTime
from sqlalchemy.orm import relationship
from .base import BaseModel
import bcrypt

class Usuario(BaseModel):
    __tablename__ = 'usuarios'
    
    id = Column(Integer, primary_key=True)
    username = Column(String(50), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    nombre_completo = Column(String(150), nullable=False)
    rol = Column(String(30), nullable=False, default='recepcionista')
    activo = Column(Boolean, default=True)
    last_login = Column(DateTime)
    
    def set_password(self, password):
        salt = bcrypt.gensalt()
        self.password_hash = bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')
    
    def check_password(self, password):
        return bcrypt.checkpw(password.encode('utf-8'), self.password_hash.encode('utf-8'))