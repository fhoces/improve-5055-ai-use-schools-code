"""Tests of the chain on toy files with hand-computed results. Usage: python3 test/test_all.py [--code <code folder>] [--madeup <folder>]
Exit status 1 when any test fails. Writes one line a check to stdout (run_all copies them to out/checks.txt)."""
import argparse
import csv
import math
import sys
import tempfile
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("--code", default=str(Path(__file__).resolve().parent.parent / "code"))
ap.add_argument("--madeup", default=None, help="folder with a made-up answers.csv (optional)")
args = ap.parse_args()
sys.path.insert(0, args.code)
from share import StopChain, all_results, load_settings, read_answers  # noqa: E402
from scipy.stats import t as student_t  # noqa: E402

S = load_settings(Path(args.code) / "settings.json")
FAILS = []


def check(name, got, want, tol=1e-9):
    ok = (isinstance(want, float) and math.isnan(want) and math.isnan(got)) or abs(got - want) <= tol
    print(f"{'PASS' if ok else 'FAIL'}\t{name}\tours={got:.6f}\twant={want:.6f}")
    if not ok:
        FAILS.append(name)


# Toy file. Hand results (weights in brackets):
# kept under the frozen choices: g7 a1 [1], g7 a2 [2], g10 a4 [3], g10 a1 [6], g9 a3 [1]  -> W = 13, use = 2+3+1 = 6
# dropped: g5 a5 [10] (grade 5), blank grade a3 [10], g8 blank answer [10], g12 answer 9 (not a valid code) [10]
TOY = [("T1", 7, 1, 1), ("T2", 7, 2, 2), ("T3", 10, 4, 3), ("T4", 10, 1, 6), ("T5", 9, 3, 1),
       ("T6", 5, 5, 10), ("T7", None, 3, 10), ("T8", 8, None, 10), ("T9", 12, 9, 10)]
tmp = Path(tempfile.mkdtemp())
with (tmp / S["answer_file"]).open("w", newline="") as f:
    w = csv.writer(f)
    w.writerow([S["id_column"], S["grade_column"], S["answer_column"], S["weight_column"]])
    for i, g, a, wt in TOY:
        w.writerow([i, "" if g is None else g, "" if a is None else a, wt])
res = {(r["group"], r["measure"]): r for r in all_results(read_answers(tmp / S["answer_file"], S), S)}

a = res[("all_students", "any_use")]
check("T1 n kept, all students", a["n"], 5)
check("T1 weighted share of use, all students (6/13)", a["share"], 6 / 13)
# Linearized variance by hand: z = w (y - p) / W = (-6, 14, 21, -36, 7) / 169; sum z^2 = 2018 / 169^2; times n/(n-1) = 5/4.
se_hand = math.sqrt(5 / 4 * 2018) / 169
check("T1 standard error", a["se"], se_hand)
tq = student_t.ppf(0.975, 4)
L, seL = math.log(6 / 7), se_hand / (42 / 169)
check("T1 logit lower bound", a["lower"], 1 / (1 + math.exp(-(L - tq * seL))))
check("T1 logit upper bound", a["upper"], 1 / (1 + math.exp(-(L + tq * seL))))
check("T2 share of 'never' is not use: middle school share (2/3)", res[("middle_school", "any_use")]["share"], 2 / 3)
check("T3/T4 high school share (g9, g10: 4/10)", res[("high_school", "any_use")]["share"], 0.4)
check("T4 middle school n (g7, g7)", res[("middle_school", "any_use")]["n"], 2)
check("T5 component less than monthly (2/13)", res[("all_students", "less_than_monthly")]["share"], 2 / 13)
check("T5 component at least monthly (1/13)", res[("all_students", "at_least_monthly")]["share"], 1 / 13)
check("T5 component weekly or more (3/13)", res[("all_students", "weekly_or_more")]["share"], 3 / 13)
comp = sum(res[("all_students", m)]["share"] for m in S["components"])
check("T5 components sum to the total", comp, a["share"])

# A file with no ready-made weight column must stop the chain.
with (tmp / S["answer_file"]).open("w", newline="") as f:
    csv.writer(f).writerows([[S["id_column"], S["grade_column"], S["answer_column"]], ["X", 7, 2]])
try:
    read_answers(tmp / S["answer_file"], S)
    stopped = 0
except StopChain:
    stopped = 1
check("T6 no weight column stops the chain", stopped, 1)

# Shape of the made-up file (sizes printed in Figure 1; a check of the made-up file, not of a result).
if args.madeup:
    rows = read_answers(Path(args.madeup) / S["answer_file"], S)
    r = {(x["group"], x["measure"]): x for x in all_results(rows, S)}
    check("M1 made-up file: n all students under the frozen population", r[("all_students", "any_use")]["n"], 852)
    check("M2 made-up file: n middle school", r[("middle_school", "any_use")]["n"], 321)
    check("M3 made-up file: n high school", r[("high_school", "any_use")]["n"], 531)
    s2 = dict(S, population="all_answering")
    check("M4 made-up file: n all answering (switch C2)", all_results(rows, s2)[0]["n"], 921)

print(f"{len(FAILS)} failed" if FAILS else "all passed")
sys.exit(1 if FAILS else 0)
