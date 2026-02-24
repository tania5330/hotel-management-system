from sqlalchemy import Column, Integer, String, ForeignKey, Numeric, CheckConstraint, Text, DateTime
from sqlalchemy.orm import relationship
from .base import BaseModel

class TipoHabitacion(BaseModel):
    __tablename__ = 'tipos_habitacion'
    
    id = Column(Integer, primary_key=True)
    nombre = Column(String(50), unique=True, nullable=False)
    descripcion = Column(Text)
    precio_base = Column(Numeric(10,2), nullable=False)
    capacidad_maxima = Column(Integer, nullable=False)
    
    # Relaciones
    habitaciones = relationship("Habitacion", back_populates="tipo")

class Habitacion(BaseModel):
    __tablename__ = 'habitaciones'
    
    id = Column(Integer, primary_key=True)
    numero_habitacion = Column(String(10), unique=True, nullable=False)
    tipo_id = Column(Integer, ForeignKey('tipos_habitacion.id'))
    estado = Column(String(20), nullable=False, default='disponible')
    piso = Column(Integer)
    notas = Column(Text)
    
    # Relaciones
    tipo = relationship("TipoHabitacion", back_populates="habitaciones")
    estancias = relationship("Estancia", back_populates="habitacion")
    
    __table_args__ = (
        CheckConstraint("estado IN ('disponible', 'ocupada', 'reservada', 'mantenimiento', 'limpieza')"),
    )
