@echo off
cd /d "%~dp0"
py -3 -m src.mykyta.stage4 --port 0
if errorlevel 1 pause
