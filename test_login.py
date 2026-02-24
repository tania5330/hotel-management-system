#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Script para probar la autenticación directamente
"""

import bcrypt
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from config.settings import settings
from models.usuario import Usuario

def test_login_directo():
    print("🔐 PRUEBA DE AUTENTICACIÓN DIRECTA")
    print("=" * 50)
    
    # Conectar a la BD
    engine = create_engine(settings.DATABASE_URL)
    Session = sessionmaker(bind=engine)
    db = Session()
    
    try:
        # Buscar usuario admin
        usuario = db.query(Usuario).filter(Usuario.username == 'admin').first()
        
        if not usuario:
            print("❌ Usuario 'admin' NO encontrado en la BD")
            print("\n📌 Usuarios en la BD:")
            for u in db.query(Usuario).all():
                print(f"   • {u.username} (activo: {u.activo})")
            return
        
        print(f"✅ Usuario encontrado: {usuario.username}")
        print(f"   Rol: {usuario.rol}")
        print(f"   Activo: {usuario.activo}")
        print(f"   Hash: {usuario.password_hash[:30]}...")
        
        # Probar contraseña 'admin123'
        password_tests = ['admin123', 'admin', 'Admin123', 'ADMIN123']
        
        print("\n📌 Probando contraseñas:")
        for pwd in password_tests:
            try:
                # Verificar usando el método del modelo
                result = usuario.check_password(pwd)
                print(f"   • '{pwd}': {'✅ VÁLIDA' if result else '❌ inválida'}")
                
                # Verificación manual con bcrypt
                manual_result = bcrypt.checkpw(
                    pwd.encode('utf-8'), 
                    usuario.password_hash.encode('utf-8')
                )
                print(f"     (manual: {'✅' if manual_result else '❌'})")
                
            except Exception as e:
                print(f"   • '{pwd}': ERROR - {e}")
        
        # Si todas fallan, podemos generar un nuevo hash
        print("\n📌 ¿Quieres generar un nuevo hash para admin?")
        respuesta = input("   Escribe 'si' para generar nuevo hash: ")
        
        if respuesta.lower() == 'si':
            nuevo_password = input("   Nueva contraseña (Enter para 'admin123'): ") or 'admin123'
            usuario.set_password(nuevo_password)
            db.commit()
            print(f"✅ Nueva contraseña establecida para admin")
            print(f"   Hash: {usuario.password_hash}")
            
            # Verificar
            if usuario.check_password(nuevo_password):
                print("✅ Verificación exitosa con nueva contraseña")
        
    except Exception as e:
        print(f"❌ Error: {e}")
    
    finally:
        db.close()

def crear_usuario_prueba():
    """Crear un usuario de prueba con contraseña conocida"""
    print("\n🔧 CREAR USUARIO DE PRUEBA")
    
    engine = create_engine(settings.DATABASE_URL)
    Session = sessionmaker(bind=engine)
    db = Session()
    
    try:
        nuevo_user = Usuario(
            username='test_user',
            email='test@hotel.com',
            nombre_completo='Usuario Test',
            rol='recepcionista',
            activo=True
        )
        nuevo_user.set_password('test123')
        
        db.add(nuevo_user)
        db.commit()
        
        print("✅ Usuario test_user creado")
        print("   Usuario: test_user")
        print("   Contraseña: test123")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    print("\n1. PROBAR LOGIN DIRECTO")
    test_login_directo()
    
    print("\n" + "=" * 50)
    print("2. ¿CREAR USUARIO DE PRUEBA?")
    respuesta = input("   Escribe 'si' para crear usuario test: ")
    if respuesta.lower() == 'si':
        crear_usuario_prueba()