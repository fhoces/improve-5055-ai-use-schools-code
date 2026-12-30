"""Planted errors: each is put into a copy of code/, and test_all.py or test_more.py must then fail. Usage: python3 test/planted.py"""
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def set_switch(key, value):
    def f(d):
        s = json.loads((d / "settings.json").read_text())
        s[key]["value"] = value
        (d / "settings.json").write_text(json.dumps(s))
    return f


def edit_code(old, new):
    def f(d):
        t = (d / "share.py").read_text()
        assert old in t, old
        (d / "share.py").write_text(t.replace(old, new))
    return f


PLANTED = [
    ("unweighted share (weights set to 1)", edit_code('kept.append({"answer": a, "weight": r["weight"]})',
                                                      'kept.append({"answer": a, "weight": 1.0})')),
    ("'never' counted as use", set_switch("use_codes", [1, 2, 3, 4, 5])),
    ("blank answers counted as never", set_switch("blanks", "as_never")),
    ("grade 5 counted as middle school", set_switch("grade_bands", {"middle_school": [5, 8], "high_school": [9, 12]})),
    ("grade 9 counted as middle school", set_switch("grade_bands", {"middle_school": [6, 9], "high_school": [10, 12]})),
    ("Wald interval in place of logit", set_switch("ci", "wald")),
    ("variance without the n/(n-1) factor", edit_code("var = n / (n - 1) * ", "var = 1.0 * ")),
    ("all respondents kept whatever the grade", set_switch("population", "all_answering")),
    # Added at the second check: errors the first toy file did not reach (now caught by test/test_more.py).
    ("'daily' (5) left out of use", set_switch("use_codes", [2, 3, 4])),
    ("'once per week or more' holds answer 4 only", set_switch("components", {"less_than_monthly": [2], "at_least_monthly": [3],
                                                                            "weekly_or_more": [4]})),
    ("grade 12 left out of high school", set_switch("grade_bands", {"middle_school": [6, 8], "high_school": [9, 11]})),
    ("grade 6 left out of middle school", set_switch("grade_bands", {"middle_school": [7, 8], "high_school": [9, 12]})),
]
TESTS = ["test_all.py", "test_more.py"]
caught = 0
for name, plant in PLANTED:
    d = Path(tempfile.mkdtemp()) / "code"
    shutil.copytree(ROOT / "code", d, ignore=shutil.ignore_patterns("__pycache__"))
    plant(d)
    runs = [subprocess.run([sys.executable, str(ROOT / "test" / f), "--code", str(d)], capture_output=True, text=True) for f in TESTS]
    nfail = sum(1 for r in runs for line in r.stdout.splitlines() if line.startswith("FAIL"))
    ok = any(r.returncode != 0 for r in runs)
    caught += ok
    print(f"{'PASS' if ok else 'FAIL'}\tplanted: {name}\ttests failing={nfail}")
    shutil.rmtree(d.parent)
print(f"{caught} of {len(PLANTED)} planted errors caught")
sys.exit(0 if caught == len(PLANTED) else 1)
