@echo off
setlocal
cd /d "%~dp0"
py -3.12 -m venv .venv
if errorlevel 1 goto error
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -r requirements.txt
pyinstaller --noconfirm --clean --onedir --windowed --name iBootForge --collect-all customtkinter --add-data "tools;tools" ibootforge.py
echo.
echo Готово. Приложение: dist\iBootForge\iBootForge.exe
pause
exit /b 0
:error
echo Не удалось создать окружение Python. Установите Python 3.12 и добавьте его в PATH.
pause
exit /b 1
