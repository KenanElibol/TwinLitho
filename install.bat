@echo off
setlocal
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
    py -3.11 -m venv .venv
    if errorlevel 1 (
        py -3.12 -m venv .venv
        if errorlevel 1 goto fail
    )
)
.venv\Scripts\python.exe -m pip install -r requirements-desktop.txt
if errorlevel 1 goto fail
.venv\Scripts\python.exe -c "import tkinter, numpy, scipy, matplotlib; print('Desktop dependencies OK')"
if errorlevel 1 goto fail
echo TwinLitho installed. Double-click run.bat to start.
pause
exit /b 0
:fail
echo Installation failed. Install Python 3.11 or 3.12 with Tcl/Tk and the Python launcher, then retry.
pause
exit /b 1
