# TwinLitho | Inverse electron-beam lithography challenge

Machine Learning for Microscopy Hackathon 3 · Stuttgart Center for Electron Microscopy, MPI-FKF

Given a target nanoscale layout, predict a bounded electron-beam dose map that reproduces the target after simulated development. Compare physics-based optimization and machine learning with the same forward model and scoring protocol.

## Quick start

Use Python 3.11 or 3.12. From the repository root:

```bash
python -m venv .venv
```

Activate with `source .venv/bin/activate` on Linux/macOS or `.\.venv\Scripts\Activate.ps1` in Windows PowerShell. Then run:

```bash
python -m pip install -r requirements.txt
python -m jupyterlab
```

Open [TwinLitho_Challenge.ipynb](TwinLitho_Challenge.ipynb) and select **Run All Cells**. The notebook is CPU-only and generates its own dataset. It exports a benchmark CSV and a NumPy example to `results/`.
The notebook can also be downloaded and run on its own. All resist parameter records are embedded.

## Interactive dashboard

Download [TwinLitho.html](TwinLitho.html) and open it in a modern browser. The offline dashboard places the SEM/STEM column next to the exposure kernel on wide screens. Adjust beam energy, probe size, areal dose, and process parameters, then compare uniform and optimized exposure and export the results as JSON.

To open the same dashboard in a desktop window, install the optional dependencies with `python -m pip install -r requirements-desktop.txt` and run `python desktop_web.py`. See the [desktop guide](docs/DESKTOP.md) for details.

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
