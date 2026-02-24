from sqlalchemy.orm import Session
from models.estancia import Estancia
from models.reserva import Reserva
from models.habitacion import Habitacion
from models.reserva import ReservaHabitacion
from datetime import datetime
from typing import Optional, List
import logging

class EstanciaController:
    def __init__(self, db: Session):
        self.db = db
        self.logger = logging.getLogger(__name__)
    
    def realizar_checkin(self, reserva_id: int, habitacion_id: int, 
                        usuario_id: int, num_huespedes: int) -> Optional[Estancia]:
        """Realizar check-in de una reserva"""
        try:
            reserva = self.db.get(Reserva, reserva_id)
            if not reserva or reserva.estado != 'confirmada':
                return None
            
            habitacion = self.db.get(Habitacion, habitacion_id)
            if not habitacion or habitacion.estado not in ['disponible', 'reservada']:
                return None
            
            # Validar que la habitación seleccionada pertenece a la reserva
            pertenece = self.db.query(ReservaHabitacion).filter(
                ReservaHabitacion.reserva_id == reserva_id,
                ReservaHabitacion.habitacion_id == habitacion_id
            ).count() > 0
            if not pertenece:
                return None
            
            # Validar capacidad por habitación
            if num_huespedes > int(habitacion.tipo.capacidad_maxima):
                return None
            
            # Validar que no exista una estancia activa ya en esa habitación
            ya_ocupada = self.db.query(Estancia).filter(
                Estancia.habitacion_id == habitacion_id,
                Estancia.estado_estancia == 'activa'
            ).count() > 0
            if ya_ocupada:
                return None
            
            # Transacción y confirmación
            with self.db.begin_nested():
                estancia = Estancia(
                    reserva_id=reserva_id,
                    habitacion_id=habitacion_id,
                    usuario_checkin_id=usuario_id,
                    fecha_checkin=datetime.now(),
                    num_huespedes=num_huespedes,
                    estado_estancia='activa'
                )
                self.db.add(estancia)
                habitacion.estado = 'ocupada'
            self.db.commit()
            self.db.refresh(estancia)
            self.logger.info(f"Check-in realizado en hab {habitacion.numero_habitacion} para reserva #{reserva_id}")
            return estancia
        except Exception as e:
            self.logger.error(f"Error en check-in: {e}")
            self.db.rollback()
            raise
    
    def realizar_checkout(self, estancia_id: int, usuario_id: int) -> Optional[Estancia]:
        """Realizar check-out de una estancia"""
        try:
            estancia = self.db.get(Estancia, estancia_id)
            if not estancia or estancia.estado_estancia != 'activa':
                return None
            
            with self.db.begin_nested():
                estancia.fecha_checkout = datetime.now()
                estancia.usuario_checkout_id = usuario_id
                estancia.estado_estancia = 'finalizada'
                estancia.habitacion.estado = 'disponible'
                
                # Si todas las estancias de la reserva están finalizadas, marcar la reserva como completada
                estancias_pendientes = self.db.query(Estancia).filter(
                    Estancia.reserva_id == estancia.reserva_id,
                    Estancia.estado_estancia == 'activa'
                ).count()
                if estancias_pendientes == 0:
                    reserva = self.db.get(Reserva, estancia.reserva_id)
                    if reserva:
                        reserva.estado = 'completada'
            self.db.commit()
            self.db.refresh(estancia)
            self.logger.info(f"Check-out realizado para estancia #{estancia_id} en hab {estancia.habitacion.numero_habitacion}")
            return estancia
        except Exception as e:
            self.logger.error(f"Error en check-out: {e}")
            self.db.rollback()
            raise
    
    def get_estancias_activas(self) -> List[Estancia]:
        """Obtener todas las estancias activas"""
        return self.db.query(Estancia).filter(
            Estancia.estado_estancia == 'activa'
        ).all()
    
    def get_estancia_by_habitacion(self, habitacion_id: int) -> Optional[Estancia]:
        """Obtener estancia activa de una habitación"""
        return self.db.query(Estancia).filter(
            Estancia.habitacion_id == habitacion_id,
            Estancia.estado_estancia == 'activa'
        ).first()
