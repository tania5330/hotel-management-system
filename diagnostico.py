#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Script de diagnóstico para verificar la configuración
"""

import sys
import os
from pathlib import Path

print("=" * 50)
print("🔍 DIAGNÓSTICO DEL SISTEMA")
print("=" * 50)

# 1. Verificar Python
print(f"\n📌 Python version: {sys.version}")
print(f"📌 Python executable: {sys.executable}")

# 2. Verificar archivos del proyecto
print("\n📁 Verificando archivos críticos:")

archivos_criticos = [
    "run.py",
    "services/database_service.py",
    "database/init.sql",
    ".env",
    "requirements.txt"
]

for archivo in archivos_criticos:
    ruta = Path(__file__).parent / archivo
    if ruta.exists():
        print(f"  ✅ {archivo}")
    else:
        print(f"  ❌ {archivo} - NO ENCONTRADO")

# 3. Verificar variables de entorno
print("\n🔐 Verificando configuración:")
try:
    from config.settings import settings
    print(f"  ✅ DB_HOST: {settings.DB_HOST}")
    print(f"  ✅ DB_PORT: {settings.DB_PORT}")
    print(f"  ✅ DB_NAME: {settings.DB_NAME}")
    print(f"  ✅ DB_USER: {settings.DB_USER}")
    print(f"  ✅ DB_PASSWORD: {'*' * len(settings.DB_PASSWORD)}")
except Exception as e:
    print(f"  ❌ Error cargando settings: {e}")

# 4. Probar conexión a BD
print("\n🔄 Probando conexión a PostgreSQL:")
try:
    from services.database_service import DatabaseService
    if DatabaseService.check_connection():
        print("  ✅ Conexión exitosa")
        
        # Mostrar tablas
        info = DatabaseService.get_tables_info()
        if info:
            print(f"\n  📊 Tablas encontradas: {len(info)}")
            for table, data in info.items():
                print(f"    • {table}: {data['column_count']} columnas")
        else:
            print("  ⚠️  No se pudieron obtener las tablas")
    else:
        print("  ❌ No se pudo conectar")
except Exception as e:
    print(f"  ❌ Error: {e}")

print("\n" + "=" * 50)