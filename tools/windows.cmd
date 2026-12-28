@echo off
setlocal
pushd "%~dp0.." || exit /b 1
py -3 -c "import sys; sys.exit(sys.version_info < (3,11))" >nul 2>&1
if not errorlevel 1 goto use_py
python -c "import sys; sys.exit(sys.version_info < (3,11))" >nul 2>&1
if not errorlevel 1 goto use_python
echo Mykyta requires Python 3.11 or newer. Install Python and enable py or python on PATH.
set "rc=1"
goto finish
:use_py
py -3 %*
set "rc=%errorlevel%"
goto finish
:use_python
python %*
set "rc=%errorlevel%"
:finish
popd
if "%MYKYTA_UNATTENDED%"=="1" exit /b %rc%
if not "%rc%"=="0" goto wait
if "%MYKYTA_PAUSE%"=="1" goto wait
exit /b 0
:wait
pause
exit /b %rc%
