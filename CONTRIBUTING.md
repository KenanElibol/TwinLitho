# Contributing

Open an issue with the notebook section, Python version, platform, seed, and minimal steps to reproduce the behavior. For model changes, explain the physical assumption and show its effect on at least one baseline and one held-out layout.

Keep simulator changes in sync between the importable Python module and the self-contained notebook. Run `python scripts/verify_notebook.py` before proposing a change. Keep exploratory outputs and environment directories out of commits. Include benchmark artifacts only when updating the documented reference run.

For three-mode changes, also run `python -m pytest -q` and `python scripts/verify_desktop.py` (requires a graphical display). Keep the embedded v2.0 notebook engine synchronized with `twinlitho_workflows.py` and document any changes to the interchange schema. The native GUI uses `twinlitho_workflows.py` directly; do not reintroduce a duplicate UI simulation engine.
