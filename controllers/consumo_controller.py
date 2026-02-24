from sqlalchemy.orm import Session
from models.consumo import Consumo, Producto
from models.estancia import Estancia
from datetime import datetime
from typing import List, Optional
import logging

class ConsumoController:
    def __init__(self, db: Session):
        self.db = db
        self.logger = logging.getLogger(__name__)
    
    def registrar_consumo(self, estancia_id: int, producto_id: int, 
                          usuario_id: int, cantidad: int) -> Optional[Consumo]:
        try:
            producto = self.db.get(Producto, producto_id)
            if not producto:
                return None
            if cantidad is None or int(cantidad) <= 0:
                return None
            
            with self.db.begin_nested():
                consumo = Consumo(
                    estancia_id=estancia_id,
                    producto_id=producto_id,
                    usuario_registro_id=usuario_id,
                    cantidad=cantidad,
                    precio_unitario=producto.precio_unitario,
                    fecha_consumo=datetime.now()
                )
                self.db.add(consumo)
            
            # Confirmar la transacción para guardar el consumo
            self.db.commit()
            self.logger.info(f"Consumo registrado ({cantidad} x {producto.nombre}) en estancia #{estancia_id}")
            self.db.refresh(consumo)
            return consumo
        except Exception as e:
            self.logger.error(f"Error registrando consumo en estancia {estancia_id}: {e}")
            self.db.rollback()
            raise
    
    def get_consumos_por_estancia(self, estancia_id: int) -> List[Consumo]:
        return self.db.query(Consumo).filter(
            Consumo.estancia_id == estancia_id
        ).order_by(Consumo.fecha_consumo.desc()).all()
    
    def get_productos_activos(self) -> List[Producto]:
        return self.db.query(Producto).filter(Producto.activo == True).all()
    
    def get_productos_por_categoria(self, categoria: str) -> List[Producto]:
        return self.db.query(Producto).filter(
            Producto.categoria == categoria,
            Producto.activo == True
        ).all()
    
    def eliminar_consumo(self, consumo_id: int) -> bool:
        try:
            consumo = self.db.get(Consumo, consumo_id)
            if consumo:
                with self.db.begin_nested():
                    self.db.delete(consumo)
                
                # Confirmar eliminación del consumo
                self.db.commit()
                return True
            return False
        except Exception as e:
            self.logger.error(f"Error eliminando consumo {consumo_id}: {e}")
            self.db.rollback()
            raise
