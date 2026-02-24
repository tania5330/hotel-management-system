from sqlalchemy.orm import Session
from models.habitacion import Habitacion, TipoHabitacion
from typing import Optional, List

class HabitacionController:
    def __init__(self, db: Session):
        self.db = db
    
    def get_all_habitaciones(self) -> List[Habitacion]:
        return self.db.query(Habitacion).all()
    
    def get_habitacion(self, habitacion_id: int) -> Optional[Habitacion]:
        return self.db.query(Habitacion).filter(Habitacion.id == habitacion_id).first()
    
    def get_habitacion_by_numero(self, numero: str) -> Optional[Habitacion]:
        return self.db.query(Habitacion).filter(Habitacion.numero_habitacion == numero).first()
    
    def get_habitaciones_disponibles(self) -> List[Habitacion]:
        return self.db.query(Habitacion).filter(
            Habitacion.estado == 'disponible'
        ).all()
    
    def get_habitaciones_por_tipo(self, tipo_id: int) -> List[Habitacion]:
        return self.db.query(Habitacion).filter(Habitacion.tipo_id == tipo_id).all()
    
    def update_estado(self, habitacion_id: int, nuevo_estado: str) -> Optional[Habitacion]:
        hab = self.get_habitacion(habitacion_id)
        if hab:
            hab.estado = nuevo_estado
            self.db.commit()
            self.db.refresh(hab)
        return hab
    
    def get_tipos_habitacion(self) -> List[TipoHabitacion]:
        return self.db.query(TipoHabitacion).all()
    
    def create_habitacion(self, data: dict) -> Habitacion:
        habitacion = Habitacion(**data)
        self.db.add(habitacion)
        self.db.commit()
        self.db.refresh(habitacion)
        return habitacion
