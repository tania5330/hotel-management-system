@echo off
title Hotel Management System Setup
color 0A

echo ========================================
echo    🏨 HOTEL MANAGEMENT SYSTEM
echo    Script de Configuracion para Windows
echo ========================================
echo.

:menu
echo Seleccione una opcion:
echo [1] Instalar dependencias
echo [2] Inicializar base de datos
echo [3] Reiniciar base de datos
echo [4] Ejecutar aplicacion
echo [5] Limpiar archivos temporales
echo [6] Salir
echo.

set /p opcion="Opcion: "

if "%opcion%"=="1" goto install
if "%opcion%"=="2" goto db-init
if "%opcion%"=="3" goto db-reset
if "%opcion%"=="4" goto run
if "%opcion%"=="5" goto clean
if "%opcion%"=="6" goto end

echo Opcion no valida
pause
goto menu

:install
echo.
echo 📦 Instalando dependencias...
pip install -r requirements.txt
if %errorlevel% equ 0 (
    echo ✅ Dependencias instaladas correctamente
) else (
    echo ❌ Error instalando dependencias
)
pause
goto menu

:db-init
echo.
echo 🚀 Inicializando base de datos...
python scripts\setup_db.py
if %errorlevel% equ 0 (
    echo ✅ Base de datos inicializada
) else (
    echo ❌ Error inicializando base de datos
)
pause
goto menu

:db-reset
echo.
echo 🔄 Reiniciando base de datos...
python -c "from services.database_service import DatabaseService; DatabaseService.reset_database()"
if %errorlevel% equ 0 (
    echo ✅ Base de datos reiniciada
) else (
    echo ❌ Error reiniciando base de datos
)
pause
goto menu

:run
echo.
echo 🏨 Iniciando aplicacion...
streamlit run run.py
pause
goto menu

:clean
echo.
echo 🧹 Limpiando archivos temporales...
del /s /q *.pyc 2>nul
rmdir /s /q __pycache__ 2>nul
rmdir /s /q .pytest_cache 2>nul
echo ✅ Limpieza completada
pause
goto menu

:end
echo.
echo 👋 Hasta luego!
timeout /t 2 /nobreak >nul