from sqlalchemy import Column, Integer, String, ForeignKey, Date, Text, Numeric, CheckConstraint, DateTime
from sqlalchemy.orm import relationship
from .base import BaseModel

class Reserva(BaseModel):
    __tablename__ = 'reservas'
    
    id = Column(Integer, primary_key=True)
    cliente_id = Column(Integer, ForeignKey('clientes.id'))
    usuario_id = Column(Integer, ForeignKey('usuarios.id'))
    fecha_reserva = Column(Date, nullable=False)
    fecha_entrada = Column(Date, nullable=False)
    fecha_salida = Column(Date, nullable=False)
    num_huespedes = Column(Integer, nullable=False)
    estado = Column(String(20), nullable=False, default='confirmada')
    notas = Column(Text)
    
    # Relaciones
    cliente = relationship("Cliente", back_populates="reservas")
    usuario = relationship("Usuario")
    estancias = relationship("Estancia", back_populates="reserva")
    habitaciones = relationship("ReservaHabitacion", back_populates="reserva")
    
    __table_args__ = (
        CheckConstraint("estado IN ('confirmada', 'cancelada', 'completada', 'no_show')"),
        CheckConstraint('fecha_salida > fecha_entrada'),
    )

class ReservaHabitacion(BaseModel):
    __tablename__ = 'reservas_habitaciones'
    
    reserva_id = Column(Integer, ForeignKey('reservas.id'), primary_key=True)
    habitacion_id = Column(Integer, ForeignKey('habitaciones.id'), primary_key=True)
    precio_aplicado = Column(Numeric(10,2))
    
    # Relaciones
    reserva = relationship("Reserva", back_populates="habitaciones")
    habitacion = relationship("Habitacion")
