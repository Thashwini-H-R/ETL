"""Ingestion helpers.

Functions are written to work with standard library so unit tests can run without
installing heavy dependencies. If pandas or the Kaggle API are available, the
module will use them when appropriate.
"""
from typing import List, Dict
import csv
import json
import os


def read_csv_from_path(path: str) -> List[Dict]:
    """Read a CSV and return a list of dicts (one per row).

    This function uses the Python csv module so it's dependency-light and fast
    for small sample files used in tests and demos.
    """
    if not os.path.exists(path):
        raise FileNotFoundError(f"CSV file not found: {path}")

    with open(path, newline='', encoding='utf-8') as fh:
        reader = csv.DictReader(fh)
        return [dict(row) for row in reader]


def download_from_kaggle(dataset: str, dest_path: str) -> None:
    """Attempt to download a dataset using the Kaggle CLI or API.

    This function is optional and will raise if the kaggle package/CLI is not
    available. Prefer running the kaggle CLI manually (see README).
    """
    try:
        # Try to use subprocess + kaggle CLI if available
        import subprocess
        subprocess.run(['kaggle', 'datasets', 'download', '-d', dataset, '-p', dest_path, '--unzip'], check=True)
    except Exception as exc:
        raise RuntimeError("Failed to download from Kaggle; ensure kaggle CLI is configured") from exc


if __name__ == '__main__':
    # small debug helper
    print('ETL ingest module. Use read_csv_from_path(path)')
