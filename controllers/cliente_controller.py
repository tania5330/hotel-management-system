from sqlalchemy.orm import Session
from models.cliente import Cliente
from datetime import date
from typing import Optional, List

class ClienteController:
    def __init__(self, db: Session):
        self.db = db
    
    def create_cliente(self, data: dict) -> Cliente:
        """Crear nuevo cliente"""
        cliente = Cliente(**data)
        self.db.add(cliente)
        self.db.commit()
        self.db.refresh(cliente)
        return cliente
    
    def get_cliente(self, cliente_id: int) -> Optional[Cliente]:
        """Obtener cliente por ID"""
        return self.db.query(Cliente).filter(Cliente.id == cliente_id).first()
    
    def get_cliente_by_documento(self, documento: str) -> Optional[Cliente]:
        """Buscar cliente por número de documento"""
        return self.db.query(Cliente).filter(Cliente.numero_documento == documento).first()
    
    def search_clientes(self, search_term: str) -> List[Cliente]:
        """Buscar clientes por nombre o documento"""
        query = self.db.query(Cliente)
        
        if search_term:
            query = query.filter(
                (Cliente.nombre.ilike(f'%{search_term}%')) |
                (Cliente.apellido.ilike(f'%{search_term}%')) |
                (Cliente.numero_documento.ilike(f'%{search_term}%')) |
                (Cliente.email.ilike(f'%{search_term}%'))
            )
        
        return query.limit(50).all()
    
    def update_cliente(self, cliente_id: int, data: dict) -> Optional[Cliente]:
        """Actualizar cliente"""
        cliente = self.get_cliente(cliente_id)
        if cliente:
            for key, value in data.items():
                setattr(cliente, key, value)
            self.db.commit()
            self.db.refresh(cliente)
        return cliente
    
    def delete_cliente(self, cliente_id: int) -> bool:
        """Eliminar cliente (soft delete no aplica, verificar dependencias)"""
        cliente = self.get_cliente(cliente_id)
        if cliente and not cliente.reservas:  # Solo si no tiene reservas
            self.db.delete(cliente)
            self.db.commit()
            return True
        return False