@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  python -m venv .venv
  if errorlevel 1 goto error
)
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto error
".venv\Scripts\python.exe" -X utf8 preparar.py
if errorlevel 1 goto error
".venv\Scripts\python.exe" -X utf8 init_db.py
if errorlevel 1 goto error
echo Preparacion terminada. No se cargaron datos de ejemplo.
echo Luego ejecute INICIAR_SISTEMA.bat.
pause
exit /b 0
:error
echo ERROR: la preparacion no termino. Revise el mensaje anterior.
pause
exit /b 1
