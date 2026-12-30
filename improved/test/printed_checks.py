"""Checks on values the report prints (Figure 1, Table A.1). Printed numbers live here only, never in code/.
P1: printed components sum to the printed totals. P2: the logit interval form can give the printed bounds."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "code"))
from scipy.stats import t as student_t  # noqa: E402

FIG1_TOTAL = {"all": 54, "middle": 41, "high": 61}
# Table A.1: group -> n, rows (share, lower, upper) for <monthly, monthly, weekly or more
A1 = {"all": (852, [(21, 18, 24), (12, 10, 15), (21, 18, 25)]),
      "middle": (321, [(18, 14, 23), (10, 7, 13), (13, 10, 18)]),
      "high": (531, [(23, 19, 27), (13, 10, 17), (25, 21, 30)])}
fails = 0
for g, (n, rows) in A1.items():
    s = sum(r[0] for r in rows)
    ok = s == FIG1_TOTAL[g]
    fails += not ok
    print(f"{'PASS' if ok else 'FAIL'}\tP1 printed components sum to the printed total, {g}\tsum={s}\tprinted={FIG1_TOTAL[g]}")


def rnd(x):
    return math.floor(100 * x + 0.5)


def bounds(p, n, deff, form):
    tq = student_t.ppf(0.975, n - 1)
    se = math.sqrt(deff * p * (1 - p) / n)
    if form == "wald":
        return p - tq * se, p + tq * se
    L, seL = math.log(p / (1 - p)), se / (p * (1 - p))
    return 1 / (1 + math.exp(-(L - tq * seL))), 1 / (1 + math.exp(-(L + tq * seL)))


def fits(n, rows, deff, form):
    for share, lo, hi in rows:
        hit = False
        for k in range(-10, 10):  # shares within half a point, step 0.05 point
            p = (share + 0.05 * k) / 100
            b = bounds(p, n, deff, form)
            if rnd(b[0]) == lo and rnd(b[1]) == hi:
                hit = True
                break
        if not hit:
            return False
    return True


for form in ("logit", "wald"):
    for g, (n, rows) in A1.items():
        ok_d = [d / 100 for d in range(100, 401) if fits(n, rows, d / 100, form)]
        rng = f"{min(ok_d):.2f} to {max(ok_d):.2f}" if ok_d else "none"
        if form == "logit":
            fails += not ok_d
            print(f"{'PASS' if ok_d else 'FAIL'}\tP2 logit interval gives the printed bounds of Table A.1, {g}\tdesign effects that fit: {rng}")
        else:
            print(f"DIAG\tP2 Wald interval (diagnostic), {g}\tdesign effects that fit: {rng}")
print(f"{fails} failed" if fails else "all passed")
sys.exit(1 if fails else 0)
