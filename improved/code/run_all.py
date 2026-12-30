"""One command for the whole chain: python3 code/run_all.py <inputs folder> [--out <folder>] [--settings <file>].

Reads the answer file named in settings.json from the inputs folder and writes the shares and intervals.
Run here only on made-up files: their numbers mean nothing.
"""
import argparse
import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from share import StopChain, all_results, load_settings, read_answers  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inputs")
    ap.add_argument("--out", default=str(HERE.parent / "out"))
    ap.add_argument("--settings", default=str(HERE / "settings.json"))
    ap.add_argument("--label", default="results")
    a = ap.parse_args()
    s = load_settings(a.settings)
    try:
        rows = read_answers(Path(a.inputs) / s["answer_file"], s)
        res = all_results(rows, s)
    except StopChain as e:
        print(f"STOP: {e}")
        sys.exit(2)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    f = out / f"{a.label}.tsv"
    with f.open("w", newline="") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow(["group", "measure", "n", "share_pct", "lower_pct", "upper_pct", "share_rounded", "se"])
        for r in res:
            w.writerow([r["group"], r["measure"], r["n"], f"{100*r['share']:.4f}", f"{100*r['lower']:.4f}",
                        f"{100*r['upper']:.4f}", round(100 * r["share"]), f"{r['se']:.6f}"])
    print(f"wrote {f.name}: {len(res)} rows (population {s['population']}, interval {s['ci']})")


if __name__ == "__main__":
    main()
