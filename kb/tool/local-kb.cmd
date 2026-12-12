@echo off
setlocal
py -3 -c "import sys;sys.exit(sys.version_info < (3,11))" >nul 2>&1
if not errorlevel 1 goto launcher
python -c "import sys;sys.exit(sys.version_info < (3,11))" >nul 2>&1
if not errorlevel 1 goto interpreter
echo Python 3.11 or newer is required. 1>&2
exit /b 5
:launcher
py -3 "%~dp0local_kb.py" %*
exit /b %ERRORLEVEL%
:interpreter
python "%~dp0local_kb.py" %*
exit /b %ERRORLEVEL%
