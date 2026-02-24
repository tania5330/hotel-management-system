from sqlalchemy.orm import Session
from sqlalchemy import func, extract
from models.estancia import Estancia
from models.pago import Pago
from models.reserva import Reserva
from models.habitacion import Habitacion
from datetime import datetime, timedelta
import pandas as pd

class EstadisticasService:
    def __init__(self, db: Session):
        self.db = db
    
    def get_kpis_diarios(self):
        """Obtener KPIs principales para el dashboard"""
        hoy = datetime.now().date()
        
        # Ocupación actual
        ocupadas = self.db.query(Estancia).filter(
            Estancia.estado_estancia == 'activa'
        ).count()
        
        total_habitaciones = self.db.query(Habitacion).filter(
            Habitacion.estado.in_(['disponible', 'ocupada'])
        ).count()
        
        ocupacion = (ocupadas / total_habitaciones * 100) if total_habitaciones > 0 else 0
        
        # Ingresos del día
        ingresos_hoy = self.db.query(func.sum(Pago.monto)).filter(
            func.date(Pago.fecha_pago) == hoy
        ).scalar() or 0
        
        # Reservas para hoy
        reservas_hoy = self.db.query(Reserva).filter(
            Reserva.fecha_entrada == hoy,
            Reserva.estado == 'confirmada'
        ).count()
        
        # Habitaciones disponibles
        disponibles = self.db.query(Habitacion).filter(
            Habitacion.estado == 'disponible'
        ).count()
        
        return {
            'ocupacion': round(ocupacion, 2),
            'ingresos_hoy': float(ingresos_hoy),
            'reservas_hoy': reservas_hoy,
            'habitaciones_disponibles': disponibles
        }
    
    def get_ingresos_mensuales(self, year=None):
        """Obtener ingresos por mes"""
        if year is None:
            year = datetime.now().year
        
        resultados = self.db.query(
            extract('month', Pago.fecha_pago).label('mes'),
            func.sum(Pago.monto).label('total')
        ).filter(
            extract('year', Pago.fecha_pago) == year
        ).group_by('mes').order_by('mes').all()
        
        # Crear DataFrame con todos los meses
        meses = range(1, 13)
        data = []
        for mes in meses:
            monto = next((r.total for r in resultados if r.mes == mes), 0)
            data.append({
                'mes': datetime(2000, mes, 1).strftime('%B'),
                'ingresos': float(monto)
            })
        
        return pd.DataFrame(data)
    
    def get_ocupacion_por_tipo(self):
        """Obtener ocupación actual por tipo de habitación"""
        from models.habitacion import TipoHabitacion
        
        resultados = self.db.query(
            TipoHabitacion.nombre,
            func.count(Estancia.id).label('ocupadas')
        ).join(
            Habitacion, Habitacion.tipo_id == TipoHabitacion.id
        ).outerjoin(
            Estancia, (Estancia.habitacion_id == Habitacion.id) & 
            (Estancia.estado_estancia == 'activa')
        ).group_by(TipoHabitacion.nombre).all()
        
        data = []
        for r in resultados:
            total = self.db.query(Habitacion).filter(
                Habitacion.tipo.has(nombre=r.nombre)
            ).count()
            
            data.append({
                'tipo': r.nombre,
                'ocupadas': r.ocupadas,
                'total': total,
                'porcentaje': round((r.ocupadas / total * 100) if total > 0 else 0, 2)
            })
        
        return pd.DataFrame(data)
    
    def get_tendencia_reservas(self, dias=30):
        """Obtener tendencia de reservas en los últimos N días"""
        fecha_limite = datetime.now() - timedelta(days=dias)
        
        resultados = self.db.query(
            func.date(Reserva.fecha_reserva).label('fecha'),
            func.count(Reserva.id).label('cantidad')
        ).filter(
            Reserva.fecha_reserva >= fecha_limite
        ).group_by('fecha').order_by('fecha').all()
        
        df = pd.DataFrame([{
            'fecha': r.fecha,
            'reservas': r.cantidad
        } for r in resultados])
        
        return df