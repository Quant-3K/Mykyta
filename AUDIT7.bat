@echo off
setlocal
set "MYKYTA_PAUSE=1"
"%~dp0tools\windows.cmd" -m src.mykyta.platform audit runs/stage7.sqlite --profile 7 --require-policy
