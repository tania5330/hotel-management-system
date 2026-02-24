from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Numeric, Text, CheckConstraint, Index, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from .base import BaseModel

class Estancia(BaseModel):
    __tablename__ = 'estancias'
    
    id = Column(Integer, primary_key=True)
    reserva_id = Column(Integer, ForeignKey('reservas.id'))
    habitacion_id = Column(Integer, ForeignKey('habitaciones.id'))
    usuario_checkin_id = Column(Integer, ForeignKey('usuarios.id'))
    usuario_checkout_id = Column(Integer, ForeignKey('usuarios.id'))
    fecha_checkin = Column(DateTime, nullable=False, server_default=func.now())
    fecha_checkout = Column(DateTime)
    num_huespedes = Column(Integer, nullable=False)
    estado_estancia = Column(String(20), nullable=False, default='activa')
    total_consumos = Column(Numeric(10,2), default=0)
    notas = Column(Text)
    
    # Relaciones
    reserva = relationship("Reserva", back_populates="estancias")
    habitacion = relationship("Habitacion", back_populates="estancias")
    usuario_checkin = relationship("Usuario", foreign_keys=[usuario_checkin_id])
    usuario_checkout = relationship("Usuario", foreign_keys=[usuario_checkout_id])
    consumos = relationship("Consumo", back_populates="estancia")
    pagos = relationship("Pago", back_populates="estancia")
    
    __table_args__ = (
        CheckConstraint("estado_estancia IN ('activa', 'finalizada', 'cancelada')"),
        Index('idx_estancias_activas', habitacion_id, estado_estancia),
    )
    
    @property
    def total_noches(self):
        if self.fecha_checkout:
            delta = self.fecha_checkout - self.fecha_checkin
            return delta.days
        return 0
    
    @property
    def total_factura(self):
        noches = self.total_noches * self.habitacion.tipo.precio_base
        return noches + (self.total_consumos or 0)
