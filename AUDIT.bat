@echo off
cd /d "%~dp0"
py -3 -m src.mykyta.platform audit
pause
