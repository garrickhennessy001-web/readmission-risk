"""Fetch the UCI "Diabetes 130-US Hospitals (1999-2008)" dataset into data/raw/.

Usage (from the repository root):
    python scripts/download_data.py            # skip if already present
    python scripts/download_data.py --force    # re-download

Files written to data/raw/:
    diabetic_data.csv   - 101,766 encounters x 50 columns
    IDS_mapping.csv     - lookup tables for admission type / discharge disposition / admission source

data/raw/ is read-only by convention: never edit these files; write derived data to data/processed/.
"""

from __future__ import annotations

import argparse
import io
import sys
import urllib.request
import zipfile
from pathlib import Path

UCI_URL = (
    "https://archive.ics.uci.edu/static/public/296/"
    "diabetes+130-us+hospitals+for+years+1999-2008.zip"
)
EXPECTED_FILES = ("diabetic_data.csv", "IDS_mapping.csv")

REPO_ROOT = Path(__file__).resolve().parents[1]
DATA_RAW = REPO_ROOT / "data" / "raw"


def download_data(dest: Path = DATA_RAW, force: bool = False) -> list[Path]:
    """Download the UCI zip and extract the expected CSVs into `dest`.

    Does nothing if all expected files already exist (unless force=True).
    """
    dest.mkdir(parents=True, exist_ok=True)
    targets = [dest / name for name in EXPECTED_FILES]

    if not force and all(p.exists() for p in targets):
        print(f"Data already present in {dest} - skipping download.")
        return targets

    print(f"Downloading {UCI_URL} ...")
    with urllib.request.urlopen(UCI_URL, timeout=120) as resp:
        payload = resp.read()
    print(f"Downloaded {len(payload) / 1e6:.1f} MB")

    with zipfile.ZipFile(io.BytesIO(payload)) as zf:
        # The archive may nest files in a sub-folder; match on the file name only.
        members = {Path(m).name: m for m in zf.namelist() if not m.endswith("/")}
        missing = [n for n in EXPECTED_FILES if n not in members]
        if missing:
            raise FileNotFoundError(f"Archive is missing {missing}; contents: {sorted(members)}")
        for name in EXPECTED_FILES:
            (dest / name).write_bytes(zf.read(members[name]))
            print(f"  extracted {name}")

    return targets


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--force", action="store_true", help="re-download even if files exist")
    args = parser.parse_args()
    for p in download_data(force=args.force):
        print(f"{p.relative_to(REPO_ROOT)}  ({p.stat().st_size / 1e6:.1f} MB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
