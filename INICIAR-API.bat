@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
 echo Execute INSTALAR-API.bat primeiro.
 pause
 exit /b 1
)
if not exist "wmk-engine.exe" if not exist "src\wmk-engine.exe" if not defined WMK_ENGINE (
 set /p "WMK_ENGINE=Caminho completo do wmk-engine.exe sem aspas: "
)
echo Abra http://127.0.0.1:8788 e copie o token do terminal.
".venv\Scripts\python.exe" api\server.py
pause
