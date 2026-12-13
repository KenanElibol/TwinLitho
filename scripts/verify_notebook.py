"""Execute the self-contained notebook and check its benchmark outputs."""
import csv
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory

root = Path(__file__).resolve().parents[1]
notebook = json.loads((root / "TwinLitho_Challenge.ipynb").read_text(encoding="utf-8"))
os.environ["MPLBACKEND"] = "Agg"
os.environ["OPENBLAS_NUM_THREADS"] = "1"

with TemporaryDirectory() as directory:
    original_cwd = Path.cwd()
    os.chdir(directory)
    try:
        scope = {}
        for cell in notebook["cells"]:
            if cell["cell_type"] == "code":
                source = "".join(cell["source"])
                exec(compile(source, cell["id"], "exec"), scope)
        csv_path = root / "twinlitho_resists" / "parameters.csv"
        if scope["RESIST_CSV"] != csv_path.read_text(encoding="utf-8"):
            raise RuntimeError("Embedded resist data differs from the packaged CSV")
        with Path("results/benchmark.csv").open(newline="", encoding="utf-8") as handle:
            rows = list(csv.DictReader(handle))
        if len(rows) != 128 or not Path("results/bowtie_example.npz").is_file():
            raise RuntimeError("Notebook did not generate the expected benchmark outputs")
        assert scope["V2_SOURCE"] == (root / "twinlitho_workflows.py").read_text(encoding="utf-8")
        assert Path("results/v2/virtual_recipe.csv").is_file()
    finally:
        os.chdir(original_cwd)
print("Notebook verification passed.")
