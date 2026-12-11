"""Experimental PMMA and HSQ parameter records for TwinLitho."""
import csv
from importlib.resources import files
from math import sqrt

TEXT_FIELDS = {
    "id", "resist", "grade", "substrate", "kind", "geometry", "dose_unit",
    "developer", "source_url", "locator", "notes",
}


def load_records(resist=None, *, kind=None):
    """Return matching records with numeric columns parsed as floats."""
    path = files(__package__).joinpath("parameters.csv")
    with path.open(encoding="utf-8", newline="") as handle:
        return [
            {key: (None if value == "" else value if key in TEXT_FIELDS else float(value))
             for key, value in row.items()}
            for row in csv.DictReader(handle)
            if (resist is None or row["resist"] == resist.upper())
            and (kind is None or row["kind"] == kind)
        ]


def halo_parameters(record):
    """Map a reported double-Gaussian backscatter fit into TwinLitho units."""
    if record["kind"] != "double_gaussian_halo":
        raise ValueError("Select a double_gaussian_halo record")
    eta = record["eta"]
    return {"halo": 1000 * record["beta_um"] / sqrt(2),
            "fraction": eta / (1 + eta)}
