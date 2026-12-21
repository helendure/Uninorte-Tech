@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo ERROR: falta el entorno virtual. Ejecute PREPARAR_SISTEMA.bat.
  pause
  exit /b 1
)
if not exist ".env" (
  echo ERROR: falta .env. Ejecute PREPARAR_SISTEMA.bat.
  pause
  exit /b 1
)
".venv\Scripts\python.exe" -X utf8 preparar.py
if errorlevel 1 goto error
echo UNINORTE TECH - Detectando la direccion de la red actual...
echo Para detener el servidor presione Ctrl+C. Sus datos se conservaran.
".venv\Scripts\python.exe" -X utf8 run.py
if errorlevel 1 goto error
pause
exit /b 0
:error
echo ERROR: no se pudo iniciar. Revise el mensaje anterior y que el puerto 5000 este libre.
pause
exit /b 1
