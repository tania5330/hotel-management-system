from sqlalchemy.orm import Session
from models.reserva import Reserva, ReservaHabitacion
from models.habitacion import Habitacion
from models.estancia import Estancia
from datetime import date, datetime
from typing import Optional, List
from sqlalchemy import and_
import logging

class ReservaController:
    def __init__(self, db: Session):
        self.db = db
        self.logger = logging.getLogger(__name__)
    
    def create_reserva(self, data: dict, habitaciones_ids: List[int]) -> Reserva:
        """Crear nueva reserva con habitaciones"""
        try:
            # Validación de fechas y huéspedes
            if data['fecha_salida'] <= data['fecha_entrada']:
                raise ValueError("La fecha de salida debe ser posterior a la de entrada")
            if data.get('num_huespedes') is None or int(data['num_huespedes']) < 1:
                raise ValueError("Número de huéspedes inválido")
            
            # Validar capacidad total
            capacidad_total = 0
            habitaciones_reservadas = []
            for hab_id in habitaciones_ids:
                habitacion = self.db.get(Habitacion, hab_id)
                if not habitacion:
                    raise ValueError(f"Habitación {hab_id} no encontrada")
                capacidad_total += int(habitacion.tipo.capacidad_maxima)
                habitaciones_reservadas.append(habitacion)
            
            if data['num_huespedes'] > capacidad_total:
                raise ValueError("La capacidad total de las habitaciones no cubre el número de huéspedes")
            
            # Validar disponibilidad para cada habitación seleccionada
            for hab in habitaciones_reservadas:
                # Conflictos por reservas existentes solapadas
                reservas_conflictivas = self.db.query(ReservaHabitacion).join(Reserva).filter(
                    ReservaHabitacion.habitacion_id == hab.id,
                    Reserva.estado == 'confirmada',
                    Reserva.fecha_salida > data['fecha_entrada'],
                    Reserva.fecha_entrada < data['fecha_salida']
                ).count()
                if reservas_conflictivas > 0:
                    raise ValueError(f"La habitación {hab.numero_habitacion} ya está reservada en ese rango")
                
                # Conflictos por estancias activas
                estancia_activa = self.db.query(Estancia).filter(
                    Estancia.habitacion_id == hab.id,
                    Estancia.estado_estancia == 'activa'
                ).count()
                if estancia_activa > 0:
                    raise ValueError(f"La habitación {hab.numero_habitacion} está actualmente ocupada")
            
            # Transacción atómica (usar transacción anidada para compatibilidad con sesiones activas)
            with self.db.begin_nested():
                reserva = Reserva(**data)
                self.db.add(reserva)
                self.db.flush()
                
                for hab in habitaciones_reservadas:
                    reserva_hab = ReservaHabitacion(
                        reserva_id=reserva.id,
                        habitacion_id=hab.id,
                        precio_aplicado=hab.tipo.precio_base
                    )
                    self.db.add(reserva_hab)
                    hab.estado = 'reservada'
            
            # Confirmar la transacción para que los cambios se persistan en la BD
            self.db.commit()
            self.db.refresh(reserva)
            self.logger.info(f"Reserva creada #{reserva.id} para cliente {reserva.cliente_id} con {len(habitaciones_reservadas)} habitaciones")
            return reserva
        except Exception as e:
            self.logger.error(f"Error creando reserva: {e}")
            self.db.rollback()
            raise
    
    def check_disponibilidad(self, fecha_entrada: date, fecha_salida: date, 
                            tipo_habitacion_id: Optional[int] = None) -> List[Habitacion]:
        """Verificar habitaciones disponibles en un rango de fechas"""
        query = self.db.query(Habitacion).filter(Habitacion.estado.in_(['disponible', 'reservada']))
        
        if tipo_habitacion_id:
            query = query.filter(Habitacion.tipo_id == tipo_habitacion_id)
        
        habitaciones = query.all()
        disponibles = []
        
        for hab in habitaciones:
            # Verificar si tiene reservas que se solapen
            reservas_conflictivas = self.db.query(ReservaHabitacion).join(Reserva).filter(
                ReservaHabitacion.habitacion_id == hab.id,
                Reserva.estado == 'confirmada',
                Reserva.fecha_salida > fecha_entrada,
                Reserva.fecha_entrada < fecha_salida
            ).count()
            
            # Verificar estancias activas (ocupada actualmente)
            estancia_activa = self.db.query(Estancia).filter(
                Estancia.habitacion_id == hab.id,
                Estancia.estado_estancia == 'activa'
            ).count()
            
            if reservas_conflictivas == 0 and estancia_activa == 0:
                disponibles.append(hab)
        
        return disponibles
    
    def cancelar_reserva(self, reserva_id: int) -> bool:
        """Cancelar una reserva"""
        try:
            reserva = self.db.get(Reserva, reserva_id)
            if reserva and reserva.estado == 'confirmada':
                reserva.estado = 'cancelada'
                for rh in reserva.habitaciones:
                    rh.habitacion.estado = 'disponible'
                self.db.commit()
                self.logger.info(f"Reserva cancelada #{reserva.id}")
                return True
            return False
        except Exception as e:
            self.logger.error(f"Error cancelando reserva {reserva_id}: {e}")
            self.db.rollback()
            raise
    
    def get_reservas_activas(self) -> List[Reserva]:
        """Obtener reservas confirmadas"""
        return self.db.query(Reserva).filter(
            Reserva.estado == 'confirmada',
            Reserva.fecha_entrada >= date.today()
        ).order_by(Reserva.fecha_entrada).all()
    
    def get_reservas_hoy(self) -> List[Reserva]:
        """Obtener reservas para hoy"""
        hoy = date.today()
        return self.db.query(Reserva).filter(
            Reserva.estado == 'confirmada',
            Reserva.fecha_entrada == hoy
        ).all()
