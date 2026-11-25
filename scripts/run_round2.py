"""Round 2 (the evaluation set) in one command, as far as the labels allow.

Stage A, once both annotators have saved their *_done.xlsx sheets in labeling/round2_v1/:
  1. agreement before adjudication, C and D        -> data/results/rq1_round2_agreement.txt
  2. the adjudication workbook (disagreements first) -> labeling/round2_v1/adjudication_round2.xlsx
     (never overwritten once it exists: it holds the adjudicated labels; pass --rebuild to redo it)

Stage B, once rows in the adjudication workbook are marked final:
  3. RQ1 precision / recall, detector v1 and v2      -> data/results/rq1_round2_eval.txt
  4. RQ2 corrected by these precision / recall        -> data/results/rq2_corrected_round2.md

Each stage says what is missing and stops there.

Usage: python run_round2.py [--v2 data/results/scan_v2] [--rebuild]
"""
import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
R2 = ROOT / "labeling/round2_v1"
RES = ROOT / "data/results"
PY = [sys.executable, "-X", "utf8"]
# D first (labelled first), then C; Tasneem, then Menna
FILES = [R2 / f"{s}_round2_20_{w}_done.xlsx" for s in ("d", "c") for w in ("tasneem", "menna")]


def run(*args):
    out = subprocess.run(PY + [str(ROOT / "scripts" / args[0]), *map(str, args[1:])],
                         capture_output=True, text=True, encoding="utf-8", cwd=ROOT)
    if out.returncode:
        raise SystemExit(f"{args[0]} failed:\n{out.stderr}")
    return out.stdout


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--v1", default="data/results/scan")
    ap.add_argument("--v2", default="data/results/scan_v2")
    ap.add_argument("--rebuild", action="store_true")
    a = ap.parse_args()

    missing = [f.name for f in FILES if not f.exists()]
    if missing:
        raise SystemExit("Stage A waits for: " + ", ".join(missing) + f" (in {R2})")
    dt, dm, ct, cm = FILES
    text = "# Round 2 agreement before adjudication (frozen rules v1.0)\n\n## D\n" + run("compare_d_labels.py", dt, dm) + \
           "\n## C\n" + run("compare_c_labels.py", ct, cm, "--show")
    (RES / "rq1_round2_agreement.txt").write_text(text, encoding="utf-8")
    print(f"1. agreement -> {RES / 'rq1_round2_agreement.txt'}")

    adj = R2 / "adjudication_round2.xlsx"
    if adj.exists() and not a.rebuild:
        print(f"2. {adj.name} exists, kept (holds the adjudicated labels)")
    else:
        print("2. " + run("make_adjudication_40.py", "--round2", "--c", ct, cm, "--d", dt, dm, "--out", adj)
              .strip().replace("\n", "\n   "))

    sys.path.insert(0, str(ROOT / "scripts"))
    import eval_rq1_c as E
    labels, final = E.final_rows(adj)
    if not final:
        raise SystemExit(f"Stage B waits for adjudication: 0 of {len(labels)} rows in {adj.name} are marked final")
    print(f"   {len(final)} of {len(labels)} rows final")
    text = "# Round 2: RQ1 on the evaluation set\n\n"
    for tag, scan in (("v1", a.v1), ("v2", a.v2)):
        try:
            text += f"## Detector {tag}\n" + run("eval_rq1_c.py", "--workbook", adj, "--scan", scan, "--show") + "\n"
        except SystemExit as e:  # e.g. a Round 2 repo not rescanned yet
            text += f"## Detector {tag}\nnot available: {e}\n\n"
    (RES / "rq1_round2_eval.txt").write_text(text, encoding="utf-8")
    print(f"3. precision / recall -> {RES / 'rq1_round2_eval.txt'}")
    try:
        run("corrected_prevalence.py", "--scan", a.v2, "--workbook", adj, "--out", "data/results/rq2_corrected_round2.md")
        print(f"4. corrected prevalence -> {RES / 'rq2_corrected_round2.md'}")
    except SystemExit as e:
        print(f"4. corrected prevalence not available yet (the v2 rescan must cover the Round 2 repos): "
              f"{str(e).strip().splitlines()[-1]}")


if __name__ == "__main__":
    main()
