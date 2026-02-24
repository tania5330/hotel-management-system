from sqlalchemy import Column, Integer, String, Date, Text
from sqlalchemy.orm import relationship
from .base import BaseModel

class Cliente(BaseModel):
    __tablename__ = 'clientes'
    
    id = Column(Integer, primary_key=True)
    tipo_documento = Column(String(20), nullable=False, default='DNI')
    numero_documento = Column(String(20), unique=True, nullable=False)
    nombre = Column(String(100), nullable=False)
    apellido = Column(String(100), nullable=False)
    fecha_nacimiento = Column(Date)
    nacionalidad = Column(String(50))
    direccion = Column(Text)
    telefono = Column(String(20))
    email = Column(String(100), unique=True)
    
    # Relaciones
    reservas = relationship("Reserva", back_populates="cliente")
    
    def __repr__(self):
        return f"<Cliente {self.nombre} {self.apellido}>"
    
    @property
    def nombre_completo(self):
        return f"{self.nombre} {self.apellido}"