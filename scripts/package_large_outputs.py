"""Archive the large outputs that are not in git, for the replication package (e.g. a Zenodo deposit).

Archives (in replication_large/, git-ignored), each with a SHA-256 checksum in SHA256SUMS.txt:
  scan_v1.zip            data/results/scan/            detector v1 output, 5,000-repository sample
  scan_v2.zip            data/results/scan_v2/, scan_v2_nohints/, scan_v2_dev/, scan_v3_py/, scan_v3_rescan/   detector v2 and the v3 rescans, same commits
                         (scan_v3 = scan_v2 + scan_v3_rescan: rebuild with scripts/merge_v3.py)
  oracle_batch.zip       oracle/batch/out/             execution records of the 120-repository sample
  oracle_reference.zip   oracle/reference/out/         execution records of the reference servers
  round2_sources.zip     labeling/round2_v1/round2_sources.zip (copied)   Round 2 code at pinned commits

Usage: python scripts/package_large_outputs.py
"""
import hashlib
import shutil
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "replication_large"
SETS = {
    "scan_v1.zip": ["data/results/scan"],
    "scan_v2.zip": ["data/results/scan_v2", "data/results/scan_v2_nohints", "data/results/scan_v2_dev", "data/results/scan_v3_py",
                    "data/results/scan_v3_rescan"],
    "oracle_batch.zip": ["oracle/batch/out"],
    "oracle_reference.zip": ["oracle/reference/out"],
}


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    OUT.mkdir(exist_ok=True)
    sums = []
    for name, folders in SETS.items():
        target = OUT / name
        n = 0
        with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
            for folder in folders:
                base = ROOT / folder
                for f in sorted(base.rglob("*")):
                    if f.is_file():
                        z.write(f, f.relative_to(ROOT).as_posix())
                        n += 1
        sums.append((sha256(target), name, n, target.stat().st_size))
        print(f"{name}: {n} files, {target.stat().st_size / 1048576:.1f} MB")
    src = ROOT / "labeling/round2_v1/round2_sources.zip"
    if src.exists():
        shutil.copy(src, OUT / "round2_sources.zip")
        p = OUT / "round2_sources.zip"
        sums.append((sha256(p), p.name, None, p.stat().st_size))
        print(f"round2_sources.zip: {p.stat().st_size / 1048576:.1f} MB")
    with open(OUT / "SHA256SUMS.txt", "w", encoding="utf-8") as f:
        for h, name, n, size in sums:
            f.write(f"{h}  {name}\n")
    with open(OUT / "CONTENTS.md", "w", encoding="utf-8") as f:
        f.write("| archive | files | size (MB) | SHA-256 |\n|---|---|---|---|\n")
        for h, name, n, size in sums:
            f.write(f"| {name} | {n if n is not None else '-'} | {size / 1048576:.1f} | `{h}` |\n")
    print((OUT / "CONTENTS.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
