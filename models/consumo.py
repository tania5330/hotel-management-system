from sqlalchemy import Column, Integer, String, ForeignKey, Numeric, Text, DateTime, Boolean
from sqlalchemy.orm import relationship
from .base import BaseModel

class Producto(BaseModel):
    __tablename__ = 'productos'
    
    id = Column(Integer, primary_key=True)
    codigo = Column(String(20), unique=True)
    nombre = Column(String(100), nullable=False)
    descripcion = Column(Text)
    categoria = Column(String(50), nullable=False, default='Restaurante')
    precio_unitario = Column(Numeric(10,2), nullable=False)
    activo = Column(Boolean, default=True)

class Consumo(BaseModel):
    __tablename__ = 'consumos'
    
    id = Column(Integer, primary_key=True)
    estancia_id = Column(Integer, ForeignKey('estancias.id'))
    producto_id = Column(Integer, ForeignKey('productos.id'))
    usuario_registro_id = Column(Integer, ForeignKey('usuarios.id'))
    cantidad = Column(Integer, nullable=False)
    precio_unitario = Column(Numeric(10,2), nullable=False)
    fecha_consumo = Column(DateTime, nullable=False)
    notas = Column(Text)
    
    # Relaciones
    estancia = relationship("Estancia", back_populates="consumos")
    producto = relationship("Producto")
    usuario_registro = relationship("Usuario")
    
    @property
    def subtotal(self):
        return self.cantidad * self.precio_unitario