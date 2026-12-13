# Running TwinLitho v2.0

## Windows 11

Install Python 3.11 or 3.12 (64 bit) with Tcl/Tk and the Python launcher. Extract the repository and double-click `install.bat`, then `run.bat`. The app runs offline after dependencies have been installed.

Manual PowerShell commands from the repository folder:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-desktop.txt
.\.venv\Scripts\python.exe desktop.py
```

Substitute `-3.12` if applicable. To check Tk, run `.\.venv\Scripts\python.exe -m tkinter`.

## Build a standalone Windows executable

Run `build.bat` on Windows after installation. PyInstaller produces `dist/TwinLitho/TwinLitho.exe`. Distribute the full `dist/TwinLitho/` directory, which includes the runtime and license. No Python installation is needed for the built executable on the destination Windows machine. This repository provides build scripts, not a precompiled EXE. A manually triggered GitHub Actions Windows build is also available. Test on a clean Windows machine before publishing a release.

## Notebook and tests

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m jupyterlab
```

Open `TwinLitho_Challenge.ipynb` and Run All Cells. Outputs: `results/` and `results/v2/`. If using an existing Miniconda installation, select the kernel corresponding to the installed dependencies. The notebook uses `constrained_layout=True` instead of the newer `layout` keyword.

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe scripts/verify_notebook.py
.\.venv\Scripts\python.exe scripts/verify_desktop.py
```

The GUI smoke test requires a display. On Linux, install Tk (e.g. `python3-tk` on Debian/Ubuntu), use `.venv/bin/python`, and optionally `xvfb-run -a python scripts/verify_desktop.py` for headless CI. No hardware commands are issued.
