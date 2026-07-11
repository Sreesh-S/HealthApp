@echo off
cd /d "%~dp0"

REM start server in a NEW cmd window so this script can continue
start "DjangoServer" cmd /k "call venv\Scripts\activate && python manage.py runserver"

REM wait a bit then open browser (adjust timeout seconds if needed)
timeout /t 3 >nul
start http://127.0.0.1:8000/

exit
