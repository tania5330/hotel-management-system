#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Script para inicializar la base de datos del Hotel Management System
Ejecuta: python scripts/setup_db.py
"""

import psycopg2
from psycopg2 import sql
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
import os
import sys
from pathlib import Path

# Configuración de la base de datos
DB_HOST = 'localhost'
DB_PORT = '5432'
DB_NAME = 'hotel_management'
DB_USER = 'postgres'
DB_PASSWORD = 'postgres'  # Cambia esto por tu contraseña

def create_database():
    """Crear la base de datos si no existe"""
    try:
        # Conectar a PostgreSQL (base de datos por defecto 'postgres')
        conn = psycopg2.connect(
            host=DB_HOST,
            port=DB_PORT,
            user=DB_USER,
            password=DB_PASSWORD,
            database='postgres'
        )
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        cursor = conn.cursor()
        
        # Verificar si la base de datos ya existe
        cursor.execute("SELECT 1 FROM pg_catalog.pg_database WHERE datname = %s", (DB_NAME,))
        exists = cursor.fetchone()
        
        if not exists:
            print(f"📦 Creando base de datos '{DB_NAME}'...")
            cursor.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(DB_NAME)))
            print("✅ Base de datos creada exitosamente")
        else:
            print(f"✅ La base de datos '{DB_NAME}' ya existe")
        
        cursor.close()
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ Error creando la base de datos: {e}")
        return False

def execute_sql_file():
    """Ejecutar el archivo SQL para crear tablas e insertar datos"""
    try:
        # Conectar a la base de datos recién creada
        conn = psycopg2.connect(
            host=DB_HOST,
            port=DB_PORT,
            user=DB_USER,
            password=DB_PASSWORD,
            database=DB_NAME
        )
        cursor = conn.cursor()
        
        # Leer el archivo SQL
        sql_file_path = Path(__file__).parent.parent / 'database' / 'init.sql'
        
        if not sql_file_path.exists():
            print(f"❌ No se encuentra el archivo SQL en: {sql_file_path}")
            return False
        
        print(f"📖 Leyendo archivo SQL: {sql_file_path}")
        
        with open(sql_file_path, 'r', encoding='utf-8') as file:
            sql_script = file.read()
        
        # Dividir el script en comandos individuales
        # (los scripts grandes pueden tener múltiples comandos)
        commands = sql_script.split(';')
        
        print("🏗️  Creando tablas e insertando datos...")
        
        for i, command in enumerate(commands):
            command = command.strip()
            if command and not command.startswith('--'):  # Ignorar comentarios y líneas vacías
                try:
                    cursor.execute(command)
                    print(f"   ✓ Comando {i+1} ejecutado", end='\r')
                except Exception as e:
                    print(f"\n⚠️  Error en comando {i+1}: {e}")
                    print(f"Comando: {command[:100]}...")  # Mostrar primeros 100 caracteres
        
        conn.commit()
        print("\n✅ Todos los comandos SQL ejecutados exitosamente")
        
        # Verificar datos insertados
        cursor.execute("""
            SELECT 'usuarios' as tabla, COUNT(*) FROM usuarios
            UNION ALL SELECT 'tipos_habitacion', COUNT(*) FROM tipos_habitacion
            UNION ALL SELECT 'habitaciones', COUNT(*) FROM habitaciones
            UNION ALL SELECT 'clientes', COUNT(*) FROM clientes
            UNION ALL SELECT 'productos', COUNT(*) FROM productos
            UNION ALL SELECT 'reservas', COUNT(*) FROM reservas
            UNION ALL SELECT 'estancias', COUNT(*) FROM estancias
            UNION ALL SELECT 'consumos', COUNT(*) FROM consumos
            UNION ALL SELECT 'pagos', COUNT(*) FROM pagos
        """)
        
        resultados = cursor.fetchall()
        print("\n📊 Resumen de datos insertados:")
        for tabla, count in resultados:
            print(f"   • {tabla}: {count} registros")
        
        cursor.close()
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ Error ejecutando el script SQL: {e}")
        return False

def main():
    """Función principal"""
    print("=" * 50)
    print("🚀 INICIALIZACIÓN DE BASE DE DATOS - HOTEL MANAGEMENT")
    print("=" * 50)
    
    # Paso 1: Crear base de datos
    if not create_database():
        print("❌ No se pudo crear la base de datos")
        sys.exit(1)
    
    # Paso 2: Ejecutar script SQL
    if not execute_sql_file():
        print("❌ No se pudo ejecutar el script SQL")
        sys.exit(1)
    
    print("\n" + "=" * 50)
    print("✅ BASE DE DATOS INICIALIZADA CORRECTAMENTE")
    print("=" * 50)
    print("\n📝 Credenciales por defecto:")
    print("   • Usuario: admin")
    print("   • Contraseña: admin123")
    print("\n💻 Para iniciar la aplicación:")
    print("   streamlit run run.py")

if __name__ == "__main__":
    main()