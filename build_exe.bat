@echo off
cd /d "%~dp0"
python -m PyInstaller --noconfirm --clean --onefile --windowed --name Microclimate --add-data "ui;ui" --hidden-import PyQt5.QtXml main.py
if errorlevel 1 exit /b 1
echo EXE: dist\Microclimate.exe
