@echo off
rem Startet die Ernaehrungs-Oberflaeche (http://127.0.0.1:8765)
cd /d "%~dp0src"
where python >nul 2>nul
if %errorlevel%==0 (
    python gui.py
) else (
    py gui.py
)
pause
