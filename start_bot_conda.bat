@echo off
echo Starting passivbot with conda Python 3.13...

REM Set conda environment variables
set "CONDA_DEFAULT_ENV=base"
set "CONDA_PREFIX=C:\Users\dicap\anaconda3"
set "PATH=C:\Users\dicap\anaconda3;C:\Users\dicap\anaconda3\Scripts;C:\Users\dicap\anaconda3\Library\bin;%PATH%"

REM Set Python environment variables
set "PYTHONPATH=%~dp0;%~dp0src;%PYTHONPATH%"
set "SKIP_RUST_COMPILE=1"

REM Change to script directory
cd /d "%~dp0"

REM Use conda python directly
"C:\Users\dicap\anaconda3\python.exe" "src\main.py" %*

echo Bot execution completed with exit code %ERRORLEVEL%
pause
