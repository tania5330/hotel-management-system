from sqlalchemy.orm import Session
from models.pago import Pago
from models.estancia import Estancia
from datetime import datetime
from typing import List, Optional
import logging

class PagoController:
    def __init__(self, db: Session):
        self.db = db
        self.logger = logging.getLogger(__name__)
    
    def registrar_pago(self, estancia_id: int, usuario_id: int, monto: float,
                       metodo_pago: str, referencia: str = None) -> Optional[Pago]:
        if monto is None or float(monto) <= 0:
            return None
        try:
            with self.db.begin_nested():
                pago = Pago(
                    estancia_id=estancia_id,
                    usuario_registro_id=usuario_id,
                    monto=monto,
                    metodo_pago=metodo_pago,
                    fecha_pago=datetime.now(),
                    comprobante_referencia=referencia
                )
                self.db.add(pago)
            self.db.commit()
            self.db.refresh(pago)
            self.logger.info(f"Pago registrado por ${monto:.2f} en estancia #{estancia_id}")
            return pago
        except Exception as e:
            self.logger.error(f"Error registrando pago en estancia {estancia_id}: {e}")
            self.db.rollback()
            raise
    
    def get_pagos_por_estancia(self, estancia_id: int) -> List[Pago]:
        return self.db.query(Pago).filter(
            Pago.estancia_id == estancia_id
        ).order_by(Pago.fecha_pago.desc()).all()
    
    def get_total_pagado_estancia(self, estancia_id: int) -> float:
        from sqlalchemy import func
        total = self.db.query(func.coalesce(func.sum(Pago.monto), 0)).filter(
            Pago.estancia_id == estancia_id
        ).scalar()
        return float(total or 0)
    
    def get_pagos_por_fecha(self, fecha_inicio: datetime, fecha_fin: datetime) -> List[Pago]:
        return self.db.query(Pago).filter(
            Pago.fecha_pago.between(fecha_inicio, fecha_fin)
        ).order_by(Pago.fecha_pago.desc()).all()
