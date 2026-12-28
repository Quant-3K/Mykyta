@echo off
setlocal
set "MYKYTA_PAUSE=1"
"%~dp0tools\windows.cmd" -m unittest discover -s tests -v
