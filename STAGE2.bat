@echo off
cd /d "%~dp0"
py -3 -m src.mykyta.observatory
if errorlevel 1 pause
