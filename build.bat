@echo off
setlocal
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
    echo Run install.bat first.
    pause
    exit /b 1
)
.venv\Scripts\python.exe -m pip install -r requirements-build.txt
if errorlevel 1 goto fail
.venv\Scripts\python.exe -m PyInstaller --noconfirm --clean --windowed --onedir --name TwinLitho --add-data "LICENSE;." desktop.py
if errorlevel 1 goto fail
copy /y LICENSE dist\TwinLitho\LICENSE >nul
if errorlevel 1 goto fail
echo Build complete: dist\TwinLitho\TwinLitho.exe
echo Distribute the entire dist\TwinLitho folder, not only the exe.
pause
exit /b 0
:fail
echo Build failed. See the output above.
pause
exit /b 1
