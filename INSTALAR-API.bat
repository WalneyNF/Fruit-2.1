@echo off
cd /d "%~dp0"
python -m venv .venv
if errorlevel 1 goto erro
".venv\Scripts\python.exe" -m pip install -r api\requirements.txt
if errorlevel 1 goto erro
echo Dependencias instaladas.
pause
exit /b 0
:erro
echo Falha na instalacao. Verifique Python 3.10 ou superior.
pause
exit /b 1
