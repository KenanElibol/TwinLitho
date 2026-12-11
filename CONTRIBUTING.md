# Contributing

Open an issue with the notebook section, Python version, platform, seed, and minimal steps to reproduce the behavior. For model changes, explain the physical assumption and show its effect on at least one baseline and one held-out layout.

Keep simulator changes in sync between the importable Python module and the self-contained notebook. Run `python scripts/verify_notebook.py` before proposing a change. Keep exploratory outputs and environment directories out of commits. Include benchmark artifacts only when updating the documented reference run.
