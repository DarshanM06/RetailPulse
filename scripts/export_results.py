#!/usr/bin/env python3
"""
export_results.py – Pull Hadoop Streaming job outputs from HDFS into the local
`results/` directory as tab‑separated files that the Streamlit dashboard can read.

The three MapReduce jobs create these HDFS directories:
    /retailpulse/output/category_sales
    /retailpulse/output/country_transactions
    /retailpulse/output/product_sales
Each contains a single part file (e.g. part‑00000) with ``Key\tValue`` rows.

This script copies the part files locally, renames them to the filenames expected
by ``dashboard.py`` and stores them under ``results/``.
"""
import subprocess
import sys
from pathlib import Path

# Project root (same directory that contains this script's parent folder)
ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "results"

# Mapping of HDFS output dir -> desired local TSV filename
OUTPUTS = {
    "category_sales": "category_revenue.tsv",
    "country_transactions": "country_transactions.tsv",
    "product_sales": "product_revenue.tsv",
}

def run_cmd(cmd: list[str]):
    """Run a command, raise on error, return stdout as text."""
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            check=True,
            timeout=30,
        )
        return result.stdout
    except subprocess.CalledProcessError as e:
        sys.stderr.write(f"Command {' '.join(cmd)} failed: {e.stderr}\n")
        sys.exit(1)
    except FileNotFoundError:
        sys.stderr.write(f"Command not found: {cmd[0]}\n")
        sys.exit(1)
    except subprocess.TimeoutExpired:
        sys.stderr.write(f"Command timed out: {' '.join(cmd)}\n")
        sys.exit(1)

def export_hdfs_output(hdfs_dir: str, local_name: str):
    hdfs_path = f"/retailpulse/output/{hdfs_dir}"
    # Ensure local destination directory exists
    RESULTS.mkdir(parents=True, exist_ok=True)
    # Remove any old file
    local_file = RESULTS / local_name
    if local_file.exists():
        local_file.unlink()
    # Use ``hdfs dfs -get`` to copy the part file(s) to a temporary location
    tmp_dir = Path("/tmp") / f"retailpulse_{hdfs_dir}"  # safe temporary dir
    run_cmd(["hdfs", "dfs", "-rm", "-r", "-f", str(tmp_dir)])  # clean if exists
    run_cmd(["hdfs", "dfs", "-get", hdfs_path, str(tmp_dir)])
    # The directory now contains the part file(s). Find the first part file.
    part_files = sorted(tmp_dir.glob("part*"))
    if not part_files:
        sys.stderr.write(f"No part files found in HDFS output {hdfs_path}\n")
        return
    # Concatenate all part files into the final TSV
    with open(local_file, "w", encoding="utf-8") as out_f:
        for part in part_files:
            out_f.write(part.read_text(encoding="utf-8"))
    # Clean up temporary directory
    run_cmd(["rm", "-rf", str(tmp_dir)])
    print(f"Exported {hdfs_path} -> {local_file}")

def main():
    for hdfs_dir, local_name in OUTPUTS.items():
        export_hdfs_output(hdfs_dir, local_name)

if __name__ == "__main__":
    main()
