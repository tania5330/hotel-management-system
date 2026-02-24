#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Gestor de tareas para Hotel Management System

Uso:
    python manage.py [comando]

Comandos:
    setup       - Instalar dependencias
    db-init     - Inicializar base de datos
    db-reset    - Reiniciar base de datos
    run         - Ejecutar aplicación
    test        - Ejecutar pruebas
    clean       - Limpiar archivos temporales
    help        - Mostrar ayuda
"""

import argparse
import subprocess
import sys
import os

def run_command(command, description):
    """Ejecutar comando y mostrar resultado"""
    print(f"\n🚀 {description}...")
    result = subprocess.run(command, shell=True)
    if result.returncode == 0:
        print(f"✅ {description} completado")
    else:
        print(f"❌ Error en {description}")
    return result.returncode

def main():
    parser = argparse.ArgumentParser(
        description='Gestor de Hotel Management System',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__
    )
    parser.add_argument('command', help='Comando a ejecutar')
    
    if len(sys.argv) == 1:
        parser.print_help()
        sys.exit(1)
    
    args = parser.parse_args()
    
    if args.command == 'setup':
        run_command('pip install -r requirements.txt', 'Instalando dependencias')
    
    elif args.command == 'db-init':
        run_command('python scripts/setup_db.py', 'Inicializando base de datos')
    
    elif args.command == 'db-reset':
        code = """
from services.database_service import DatabaseService
DatabaseService.reset_database()
print('✅ Base de datos reiniciada')
"""
        run_command(f'python -c "{code}"', 'Reiniciando base de datos')
    
    elif args.command == 'run':
        run_command('streamlit run run.py', 'Iniciando aplicación')
    
    elif args.command == 'test':
        run_command('pytest test/ -v', 'Ejecutando pruebas')
    
    elif args.command == 'clean':
        commands = [
            'find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true',
            'find . -type f -name "*.pyc" -delete 2>/dev/null || true',
            'find . -type f -name "*.pyo" -delete 2>/dev/null || true',
            'find . -type f -name ".DS_Store" -delete 2>/dev/null || true',
            'rm -rf .pytest_cache 2>/dev/null || true',
            'rm -rf reports/*.pdf 2>/dev/null || true'
        ]
        for cmd in commands:
            os.system(cmd)
        print("✅ Limpieza completada")
    
    elif args.command == 'help':
        print(__doc__)
    
    else:
        print(f"❌ Comando desconocido: {args.command}")
        print("\nComandos disponibles:")
        print("  setup       - Instalar dependencias")
        print("  db-init     - Inicializar base de datos")
        print("  db-reset    - Reiniciar base de datos")
        print("  run         - Ejecutar aplicación")
        print("  test        - Ejecutar pruebas")
        print("  clean       - Limpiar archivos temporales")
        print("  help        - Mostrar esta ayuda")
        sys.exit(1)

if __name__ == "__main__":
    main()
