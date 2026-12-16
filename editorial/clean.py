"""Safely remove a configured repository-local output directory."""
import argparse
import shutil
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("--output", type=Path, required=True)
args = parser.parse_args()
output = args.output.resolve()
repository = Path(__file__).resolve().parents[1]
if output in {Path("/"), Path.home(), repository} or repository not in output.parents:
    raise SystemExit(f"refusing to clean unsafe output outside repository: {output}")
if output.exists():
    shutil.rmtree(output)
