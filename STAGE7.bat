@echo off
setlocal
set "MYKYTA_PAUSE=0"
"%~dp0tools\windows.cmd" -m src.mykyta.platform open runs/stage7.sqlite --profile 7
