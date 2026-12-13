# Reproducibility

All data are generated procedurally. Geometry seeds control feature width, pitch and offset. The notebook sets the experiment seed to 2026 for synthetic PSF noise and training pixel selection.

| Split | Families | Seeds per family |
| --- | --- | --- |
| Training | Lines, dots, rings | 0–11 |
| Held-out | Lines, dots, rings | 100–103 |
| Unseen | Bowtie | 200–207 |
| Process shift | Lines, dots, rings | Uses held-out target masks |

Keep full geometries together when splitting. Pixels within a geometry are correlated. Use a separate validation set for hyperparameters.

Run from the repository root:

```bash
python scripts/verify_notebook.py
```

This executes notebook cells in order with a headless plotting backend in a temporary directory. It checks that all 128 benchmark rows and both expected exports exist. The notebook itself checks the forward/adjoint relationship, bounds on optimized dose, solver descent and synthetic PSF recovery. The run also checks the embedded resist records and executes the experimental calibration cells.

The reference timings depend on hardware and numerical libraries. Compare runtimes on the same machine. Reference outputs are kept in `reference-results/` so interactive runs can safely write to `results/`.

## v2.0 workflows

The original notebook's 128-row benchmark and its seeds are unchanged. The appended demonstration uses the separate `twinlitho_workflows.py` engine matching the native desktop geometry and probe-width convention. Its outputs are written to `results/v2/` and are not directly comparable to the original benchmark. Run `python -m pytest -q` for workflow regression checks and `python scripts/verify_desktop.py` (graphical display required) for GUI workflow checks.
