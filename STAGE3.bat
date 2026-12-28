@echo off
cd /d "%~dp0"
py -3 -m src.mykyta.stage3 --port 0
if errorlevel 1 pause
