import pytest
from datetime import date
from uuid import uuid4
from models.cliente import Cliente
from controllers.cliente_controller import ClienteController

def test_crear_cliente(db_session):
    """Prueba de creación de cliente"""
    controller = ClienteController(db_session)
    
    data = {
        'tipo_documento': 'DNI',
        'numero_documento': f'{uuid4().hex[:10]}',
        'nombre': 'Juan',
        'apellido': 'Pérez',
        'fecha_nacimiento': date(1990, 1, 1),
        'email': f'juan_{uuid4().hex[:6]}@test.com'
    }
    
    cliente = controller.create_cliente(data)
    
    assert cliente.id is not None
    assert cliente.nombre == 'Juan'
    assert cliente.numero_documento is not None

def test_buscar_cliente_por_documento(db_session):
    """Prueba de búsqueda por documento"""
    controller = ClienteController(db_session)
    
    # Crear cliente
    data = {
        'tipo_documento': 'DNI',
        'numero_documento': f'{uuid4().hex[:10]}',
        'nombre': 'María',
        'apellido': 'García'
    }
    created = controller.create_cliente(data)
    
    # Buscar
    cliente = controller.get_cliente_by_documento(created.numero_documento)
    
    assert cliente is not None
    assert cliente.nombre == 'María'

def test_buscar_clientes(db_session):
    """Prueba de búsqueda por texto"""
    controller = ClienteController(db_session)
    
    # Crear varios clientes
    clientes_data = [
        {'nombre': 'Ana', 'apellido': 'López', 'numero_documento': f'{uuid4().hex[:10]}'},
        {'nombre': 'Carlos', 'apellido': 'Ruiz', 'numero_documento': f'{uuid4().hex[:10]}'},
        {'nombre': 'Ana', 'apellido': 'Martín', 'numero_documento': f'{uuid4().hex[:10]}'}
    ]
    
    for data in clientes_data:
        data['tipo_documento'] = 'DNI'
        controller.create_cliente(data)
    
    # Buscar por nombre
    resultados = controller.search_clientes('Ana')
    assert len(resultados) >= 2
    
    # Buscar por documento
    resultados = controller.search_clientes('Carlos')
    assert len(resultados) >= 1
    assert resultados[0].nombre == 'Carlos'
