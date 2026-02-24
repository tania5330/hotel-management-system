#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Datos iniciales para despliegue (Render/Streamlit Cloud).
Crea usuario admin, tipos de habitación, habitaciones y productos.
"""
import sys
from pathlib import Path

# Raíz del proyecto
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from config.database import SessionLocal, init_db_tables
from models.usuario import Usuario
from models.habitacion import TipoHabitacion, Habitacion
from models.consumo import Producto
from models.cliente import Cliente


def run_seed():
    """Crea tablas si no existen e inserta datos mínimos."""
    init_db_tables()
    db = SessionLocal()
    try:
        # Usuario admin si no existe (contraseña: admin123)
        if db.query(Usuario).filter(Usuario.username == 'admin').first() is None:
            admin = Usuario(
                username='admin',
                email='admin@hotel.com',
                nombre_completo='Administrador',
                rol='admin',
                activo=True
            )
            admin.set_password('admin123')
            db.add(admin)
            db.commit()
            db.refresh(admin)
            print("Usuario admin creado (admin / admin123)")

        # Tipos de habitación
        if db.query(TipoHabitacion).count() == 0:
            tipos = [
                TipoHabitacion(nombre='Económica', descripcion='Habitación básica', precio_base=45.00, capacidad_maxima=1),
                TipoHabitacion(nombre='Individual', descripcion='Una persona', precio_base=65.00, capacidad_maxima=1),
                TipoHabitacion(nombre='Doble', descripcion='Dos personas', precio_base=95.00, capacidad_maxima=2),
                TipoHabitacion(nombre='Suite', descripcion='Lujo', precio_base=150.00, capacidad_maxima=2),
            ]
            for t in tipos:
                db.add(t)
            db.commit()
            print("Tipos de habitación creados")

        # Habitaciones (tipos por nombre)
        if db.query(Habitacion).count() == 0:
            tipos_map = {t.nombre: t.id for t in db.query(TipoHabitacion).all()}
            for num, tipo_nombre, piso in [
                ('101', 'Económica', 1), ('102', 'Económica', 1), ('201', 'Individual', 2), ('202', 'Individual', 2),
                ('301', 'Doble', 3), ('302', 'Doble', 3), ('401', 'Suite', 4)
            ]:
                tipo_id = tipos_map.get(tipo_nombre)
                if tipo_id:
                    db.add(Habitacion(numero_habitacion=num, tipo_id=tipo_id, piso=piso, estado='disponible'))
            db.commit()
            print("Habitaciones creadas")

        # Productos
        if db.query(Producto).count() == 0:
            productos = [
                Producto(codigo='BEB001', nombre='Agua mineral', categoria='Bar', precio_unitario=2.50),
                Producto(codigo='BEB002', nombre='Cerveza', categoria='Bar', precio_unitario=4.50),
                Producto(codigo='COM001', nombre='Hamburguesa', categoria='Restaurante', precio_unitario=12.00),
                Producto(codigo='LAV001', nombre='Lavado camisa', categoria='Lavanderia', precio_unitario=5.00),
            ]
            for p in productos:
                db.add(p)
            db.commit()
            print("Productos creados")

        # Cliente de prueba opcional
        if db.query(Cliente).count() == 0:
            db.add(Cliente(
                tipo_documento='DNI', numero_documento='00000000',
                nombre='Invitado', apellido='Prueba', email='invitado@ejemplo.com'
            ))
            db.commit()
            print("Cliente de prueba creado")

    finally:
        db.close()


if __name__ == '__main__':
    run_seed()
    print("Seed completado.")
