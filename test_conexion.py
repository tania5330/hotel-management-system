#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Script para probar la conexión a PostgreSQL
"""

import psycopg2
from config.settings import settings

def test_connection():
    print("🔍 Probando conexión a PostgreSQL...")
    print(f"📌 Host: {settings.DB_HOST}")
    print(f"📌 Puerto: {settings.DB_PORT}")
    print(f"📌 Base de datos: {settings.DB_NAME}")
    print(f"📌 Usuario: {settings.DB_USER}")
    
    try:
        # Intentar conectar
        conn = psycopg2.connect(
            host=settings.DB_HOST,
            port=settings.DB_PORT,
            dbname=settings.DB_NAME,
            user=settings.DB_USER,
            password=settings.DB_PASSWORD
        )
        
        cur = conn.cursor()
        
        # Probar consulta simple
        cur.execute("SELECT version();")
        version = cur.fetchone()
        print(f"\n✅ Conexión exitosa!")
        print(f"📊 PostgreSQL version: {version[0]}")
        
        # Verificar tablas
        cur.execute("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public'
            ORDER BY table_name;
        """)
        tablas = cur.fetchall()
        
        print(f"\n📋 Tablas encontradas ({len(tablas)}):")
        for tabla in tablas:
            print(f"   • {tabla[0]}")
        
        cur.close()
        conn.close()
        return True
        
    except Exception as e:
        print(f"\n❌ Error de conexión: {e}")
        print("\n📌 Posibles soluciones:")
        print("   1. Verifica que PostgreSQL esté corriendo (services.msc)")
        print("   2. Verifica la contraseña en .env")
        print("   3. Verifica que la base de datos 'hotel_management' exista")
        return False

if __name__ == "__main__":
    test_connection()