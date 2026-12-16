# TwinLitho v2.0 | Forward, inverse and digital twin-driven electron-beam lithography

Machine Learning for Microscopy Hackathon 3 · Stuttgart Center for Electron Microscopy, MPI-FKF

Given a target nanoscale layout, predict a bounded electron-beam dose map that reproduces the target after simulated development. Compare physics-based optimization and machine learning with the same forward model and scoring protocol.

## Quick start — native Windows desktop app

Install 64-bit Python 3.11 or 3.12 with Tcl/Tk and the Python launcher. Extract the repository, then double-click `install.bat` followed by `run.bat`. No web browser, WebView2 or HTML application is required. Internet access is needed for dependency installation only.

Alternatively, in PowerShell from the repository root:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-desktop.txt
.\.venv\Scripts\python.exe desktop.py
```

The native Tkinter/Matplotlib interface provides all three workflows, configurable SEM/STEM optics, six spatial maps with 10 nm scale bars, scores, scan/dwell visualization and a command table. Import earlier browser or notebook JSON results; export result JSON and virtual recipe JSON/CSV. Use **Last computed dose** to transfer a dose map without saving a file. Scroll the configuration panel to see all parameters.

### Windows executable

After installation, run `build.bat`. It builds a Windows executable at `dist/TwinLitho/TwinLitho.exe` using PyInstaller. Distribute the entire `dist/TwinLitho/` folder. This source package does not contain a prebuilt Windows EXE. The optional GitHub Actions Windows build can produce an executable artifact.

### Jupyter notebook (ML benchmark and calibration)

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m jupyterlab
```

Open [TwinLitho_Challenge.ipynb](TwinLitho_Challenge.ipynb), select the installed environment, and choose **Run All Cells**. The notebook is CPU-only, self-contained, and exports results to `results/`. On Linux/macOS, use `python3 -m venv .venv` and `.venv/bin/python` instead of the Windows paths; Tk must be installed by the OS if absent.

See the [desktop guide](docs/DESKTOP.md) and [running guide](docs/RUN.md).

![Native desktop interface](docs/screenshots/native.png)

For existing repositories, remove the retired `TwinLitho.html` and `scripts/verify_dashboard.mjs` files when updating. `index.html` remains a static GitHub Pages landing page, not a simulator.

## Challenge resources

| Resource | Contents |
| --- | --- |
| [Challenge brief](docs/CHALLENGE.md) | Task, process assumptions and scoring |
| [Submission guide](docs/SUBMISSION.md) | Deliverables and reporting template |
| [Reproducibility guide](docs/REPRODUCIBILITY.md) | Data splits, seeds and verification |
| [Reference results](reference-results/) | Example CSV and bowtie dose maps |
| [Python module](twinlitho.py) | Simulator, calibration, inverse solver and metrics |
| [Contributing](CONTRIBUTING.md) | How to report and verify changes |

## Experimental calibration

The notebook embeds a snapshot of the bundled [PMMA and HSQ parameter table](twinlitho_resists/parameters.csv). It converts PMMA backscatter fits, quantifies the halo fraction captured by the benchmark field, compares cold and warm PMMA line doses, and tests a local HSQ model against a held-out dot. See [experimental data](docs/EXPERIMENTAL_DATA.md) for the calibration assumptions.

## Reference benchmark

Mean IoU from a synthetic CPU run. Higher is better.

| Method | Held-out layouts | Unseen bowties | Process shift |
| --- | ---: | ---: | ---: |
| Uniform | 0.129 | 0.652 | 0.003 |
| Physics, 35 steps | 0.320 | 0.795 | 0.082 |
| ML | 0.207 | 0.794 | 0.097 |
| ML + 5 refinement steps | 0.240 | 0.762 | 0.069 |

The SEM/STEM and PMMA/Si or HSQ/Si presets are synthetic. Experimental use requires calibration. The standard benchmark trains on one nominal SEM–PMMA/Si condition.

## Credit and reuse

See [CITATION.cff](CITATION.cff) for attribution. See [LICENSING.md](LICENSING.md) for release terms.

## Three-mode workflows

| Workflow | Input | Output |
| --- | --- | --- |
| Inverse | Target geometry and process settings | Optimized dose, developed mask and baseline comparison |
| Forward | Uniform, optimized or imported dose map | Exposure and developed mask |
| Digital twin-driven | Planned dose and virtual instrument settings | Quantized dwell instructions, delivered dose, simulated pattern and execution diagnostics |

For a complete workflow, run inverse, export JSON, import it in forward or digital twin-driven mode, and select the imported dose source. Alternatively select Last computed dose to reuse the preceding plan. When reusing a map, the desktop preserves its physical charge dose if the threshold is edited; it rejects a map exceeding the new normalized cap. In drive mode specify beam current (pA), dwell limits and tick (µs), settling time and scan order. Export a virtual recipe. No physical microscope is connected. See [format specification](docs/FORMAT.md) and [running guide](docs/RUN.md).

The original `twinlitho.py` and notebook benchmark are retained for reproducibility (including the original ML baselines and experimental calibration exercises). `twinlitho_workflows.py` implements the native desktop v2.0 workflows (compatible with legacy JSON exports); its geometry generator and effective probe width differ from the original benchmark. Do not mix their scores. The notebook adds a separate v2.0 demonstration and exports to `results/v2/`.

## Verification

Run `python -m pytest -q`, `python scripts/verify_notebook.py`, and `python scripts/verify_desktop.py` (requires a graphical display) from the repository root. `desktop_web.py` is a compatibility alias for `desktop.py`. The HTML application and its JavaScript tests are retired.

## Research Software Disclaimer

TwinLitho is an experimental, open-source research software platform developed for scientific simulation, machine-learning-assisted inverse design, and virtual electron-beam lithography.

The simulation models and generated fabrication recipes are intended for research and educational purposes. They have not been comprehensively validated for direct control of physical SEM or STEM instruments.

Experimental implementation requires independent verification, instrument-specific calibration, appropriate safety measures, and authorization from the responsible instrument operator.

The software is provided under the terms of the MIT license, without warranty, to the extent permitted by applicable law.

## Evaluate Lithography Fidelity
Submit your inverse lithography and digital twin-driven lithography JSON files. TwinLitho independently recalculates both developed patterns and evaluates their overlap with the target using IoU: https://kenanelibol.github.io/TwinLitho/challenge.html
