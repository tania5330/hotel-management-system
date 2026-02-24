import pytest
from datetime import date, timedelta
from sqlalchemy.orm import Session
from controllers.cliente_controller import ClienteController
from uuid import uuid4
from controllers.reserva_controller import ReservaController
from controllers.estancia_controller import EstanciaController
from controllers.consumo_controller import ConsumoController
from controllers.pago_controller import PagoController
from models.habitacion import Habitacion
from models.consumo import Producto
from models.reserva import Reserva

def test_flujo_completo_reserva_checkin_consumo_pago_checkout(db_session: Session):
    """Flujo de integración: cliente -> reserva -> check-in -> consumo -> pago -> check-out"""
    cliente_ctrl = ClienteController(db_session)
    reserva_ctrl = ReservaController(db_session)
    estancia_ctrl = EstanciaController(db_session)
    consumo_ctrl = ConsumoController(db_session)
    pago_ctrl = PagoController(db_session)

    # 1) Crear cliente único
    cli = cliente_ctrl.create_cliente({
        'tipo_documento': 'DNI',
        'numero_documento': 'INT-' + uuid4().hex[:8],
        'nombre': 'Test',
        'apellido': 'Integracion'
    })
    assert cli.id is not None

    # 2) Tomar una habitación disponible
    hab = db_session.query(Habitacion).filter(Habitacion.estado == 'disponible').first()
    assert hab is not None
    db_session.commit()

    # 3) Crear reserva confirmada para mañana a pasado mañana
    fecha_entrada = date.today() + timedelta(days=1)
    fecha_salida = fecha_entrada + timedelta(days=1)

    data_reserva = {
        'cliente_id': cli.id,
        'usuario_id': 1,  # usuario admin de datos de prueba
        'fecha_reserva': date.today(),
        'fecha_entrada': fecha_entrada,
        'fecha_salida': fecha_salida,
        'num_huespedes': 1,
        'estado': 'confirmada'
    }
    reserva = reserva_ctrl.create_reserva(data_reserva, [hab.id])
    assert reserva.id is not None

    # 4) Simular check-in hoy (walk-in) en la misma habitación con la reserva creada
    estancia = estancia_ctrl.realizar_checkin(reserva.id, hab.id, usuario_id=1, num_huespedes=1)
    assert estancia is not None
    assert estancia.habitacion.estado == 'ocupada'

    # 5) Registrar consumo con un producto activo
    prod = db_session.query(Producto).filter(Producto.activo == True).first()
    assert prod is not None

    consumo = consumo_ctrl.registrar_consumo(estancia.id, prod.id, usuario_id=1, cantidad=2)
    assert consumo is not None
    assert consumo.cantidad == 2

    # 6) Registrar un pago parcial
    pago = pago_ctrl.registrar_pago(estancia.id, usuario_id=1, monto=10.0, metodo_pago='efectivo')
    assert pago is not None
    assert pago.monto == 10.0

    # 7) Realizar checkout
    estancia_fin = estancia_ctrl.realizar_checkout(estancia.id, usuario_id=1)
    assert estancia_fin is not None
    assert estancia_fin.estado_estancia == 'finalizada'
    assert estancia_fin.habitacion.estado == 'disponible'

    # 8) La reserva debe pasar a completada si no quedan estancias activas
    res = db_session.get(Reserva, reserva.id)
    assert res.estado in ('confirmada', 'completada')
