"""Second toy file, added at the second check: answer 5 ('daily') and the edge grades 6, 8, 9, 11 and 12, which the first toy
file does not reach. Hand results below. Usage: python3 test/test_more.py [--code <code folder>]. Exit status 1 when any test fails."""
import argparse
import csv
import math
import sys
import tempfile
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("--code", default=str(Path(__file__).resolve().parent.parent / "code"))
args = ap.parse_args()
sys.path.insert(0, args.code)
from share import all_results, load_settings, read_answers  # noqa: E402

S = load_settings(Path(args.code) / "settings.json")
FAILS = []


def check(name, got, want, tol=1e-9):
    ok = abs(got - want) <= tol
    print(f"{'PASS' if ok else 'FAIL'}\t{name}\tours={got:.6f}\twant={want:.6f}")
    if not ok:
        FAILS.append(name)


# (id, grade, answer, weight). All eight rows are kept under the frozen choices.
# middle school: g6 a5 [2], g8 a1 [1], g6 a1 [2], g7 a3 [1] -> W = 6, use = 3      -> 1/2, n = 4
# high school:   g12 a5 [3], g12 a2 [1], g11 a4 [2], g9 a1 [1] -> W = 7, use = 6    -> 6/7, n = 4
# all students:  W = 13, use = 9 -> 9/13; {2} = 1/13; {3} = 1/13; {4, 5} = 7/13
TOY = [("U1", 6, 5, 2), ("U2", 8, 1, 1), ("U3", 12, 5, 3), ("U4", 12, 2, 1), ("U5", 11, 4, 2), ("U6", 9, 1, 1), ("U7", 6, 1, 2), ("U8", 7, 3, 1)]
tmp = Path(tempfile.mkdtemp())
with (tmp / S["answer_file"]).open("w", newline="") as f:
    w = csv.writer(f)
    w.writerow([S["id_column"], S["grade_column"], S["answer_column"], S["weight_column"]])
    for i, g, a, wt in TOY:
        w.writerow([i, g, a, wt])
res = {(r["group"], r["measure"]): r for r in all_results(read_answers(tmp / S["answer_file"], S), S)}

check("U1 n kept, all students (grades 6 and 12 inside)", res[("all_students", "any_use")]["n"], 8)
check("U2 share of use, all students, 'daily' is use (9/13)", res[("all_students", "any_use")]["share"], 9 / 13)
check("U3 once per week or more holds 4 and 5 (7/13)", res[("all_students", "weekly_or_more")]["share"], 7 / 13)
check("U4 less than once a month (1/13)", res[("all_students", "less_than_monthly")]["share"], 1 / 13)
check("U5 middle school n (grades 6, 7, 8)", res[("middle_school", "any_use")]["n"], 4)
check("U6 middle school share (3/6)", res[("middle_school", "any_use")]["share"], 3 / 6)
check("U7 high school n (grades 9, 11, 12)", res[("high_school", "any_use")]["n"], 4)
check("U8 high school share (6/7)", res[("high_school", "any_use")]["share"], 6 / 7)

print(f"{len(FAILS)} failed" if FAILS else "all passed")
sys.exit(1 if FAILS else 0)
