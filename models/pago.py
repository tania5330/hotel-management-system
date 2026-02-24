from sqlalchemy import Column, Integer, String, ForeignKey, Numeric, Text, DateTime
from sqlalchemy.orm import relationship
from .base import BaseModel

class Pago(BaseModel):
    __tablename__ = 'pagos'
    
    id = Column(Integer, primary_key=True)
    estancia_id = Column(Integer, ForeignKey('estancias.id'))
    usuario_registro_id = Column(Integer, ForeignKey('usuarios.id'))
    monto = Column(Numeric(10,2), nullable=False)
    metodo_pago = Column(String(30), nullable=False)
    fecha_pago = Column(DateTime, nullable=False)
    comprobante_referencia = Column(String(100))
    notas = Column(Text)
    
    # Relaciones
    estancia = relationship("Estancia", back_populates="pagos")
    usuario_registro = relationship("Usuario")
