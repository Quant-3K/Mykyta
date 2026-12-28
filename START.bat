@echo off
cd /d "%~dp0"
py -3 -m src.mykyta --cuts 6
if errorlevel 1 echo Python 3.11+ with the Windows launcher is required. See error above.
pause
