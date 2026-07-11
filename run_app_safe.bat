@echo off
cd /d "%~dp0"
start "DjangoServer" cmd /k "call venv\Scripts\activate && python manage.py runserver"
start http://127.0.0.1:8000/
exit
