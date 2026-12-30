"""Weighted share of students who use AI for schoolwork, with its 95 percent interval.

Written from the report's description (RAND RR-A4180-1, 2025: page 2, Figure 1 and its note, Table A.1, notes 2 and 3).
Never run on the authors' data. Every open choice comes from settings.json.
"""
import csv
import json
import math
from pathlib import Path

from scipy.stats import t as student_t


class StopChain(Exception):
    """The chain cannot go on with this input."""


def load_settings(path):
    raw = json.loads(Path(path).read_text())
    return {k: v["value"] for k, v in raw.items() if not k.startswith("_")}


def _to_int(text):
    text = (text or "").strip()
    if text == "":
        return None
    try:
        return int(float(text))
    except ValueError:
        return None


def read_answers(path, s):
    """Read the answer file. Stops when a needed column is missing (a ready-made weight above all)."""
    path = Path(path)
    if not path.exists():
        raise StopChain(f"input missing: {path.name}")
    with path.open(newline="") as f:
        reader = csv.DictReader(f)
        cols = reader.fieldnames or []
        for key in ("answer_column", "grade_column", "weight_column"):
            if s[key] not in cols:
                if key == "weight_column":
                    raise StopChain(
                        f"no ready-made weight column '{s[key]}' in {path.name}: the report does not describe the "
                        "weighting well enough to build weights (variables and national figures not named), so the chain stops"
                    )
                raise StopChain(f"column '{s[key]}' missing in {path.name}")
        rows = []
        for r in reader:
            w = r[s["weight_column"]].strip()
            rows.append({
                "answer": _to_int(r[s["answer_column"]]),
                "grade": _to_int(r[s["grade_column"]]),
                "weight": float(w) if w != "" else None,
            })
    return rows


def band_of(grade, s):
    if grade is None:
        return None
    for name, (lo, hi) in s["grade_bands"].items():
        if lo <= grade <= hi:
            return name
    return None


def keep_rows(rows, s, group=None):
    """Rows that enter the share: an answer (or a blank read as never), in the population, in the group if one is named."""
    kept = []
    for r in rows:
        a = r["answer"]
        if a is None or a not in s["valid_codes"]:
            if s["blanks"] == "as_never" and a is None:
                a = s["valid_codes"][0]
            else:
                continue
        b = band_of(r["grade"], s)
        if s["population"] == "grades_6_to_12" and b is None:
            continue
        if group is not None and b != group:
            continue
        if r["weight"] is None or r["weight"] <= 0:
            raise StopChain("a kept row has no positive weight")
        kept.append({"answer": a, "weight": r["weight"]})
    return kept


def weighted_share(kept, codes, s):
    """Weighted share of rows whose answer is in codes, its linearized standard error and interval."""
    n = len(kept)
    if n < 2:
        raise StopChain("fewer than two kept rows")
    W = sum(r["weight"] for r in kept)
    y = [1.0 if r["answer"] in codes else 0.0 for r in kept]
    p = sum(r["weight"] * yi for r, yi in zip(kept, y)) / W
    # Taylor linearization of a ratio, each respondent its own unit, with replacement.
    z = [r["weight"] * (yi - p) / W for r, yi in zip(kept, y)]
    zbar = sum(z) / n
    var = n / (n - 1) * sum((zi - zbar) ** 2 for zi in z)
    se = math.sqrt(var)
    tq = student_t.ppf(0.5 + s["ci_level"] / 2, n - 1)
    if s["ci"] == "wald":
        lo, hi = p - tq * se, p + tq * se
    elif s["ci"] == "logit":
        if p <= 0 or p >= 1:
            lo, hi = float("nan"), float("nan")
        else:
            L = math.log(p / (1 - p))
            seL = se / (p * (1 - p))
            lo = 1 / (1 + math.exp(-(L - tq * seL)))
            hi = 1 / (1 + math.exp(-(L + tq * seL)))
    else:
        raise StopChain(f"unknown interval method {s['ci']}")
    return {"n": n, "share": p, "se": se, "lower": lo, "upper": hi}


def all_results(rows, s):
    """Total share of use and its components, for all students and for each grade band."""
    out = []
    groups = [("all_students", None)] + [(g, g) for g in s["grade_bands"]]
    for label, g in groups:
        kept = keep_rows(rows, s, g)
        measures = [("any_use", s["use_codes"])] + list(s["components"].items())
        for m, codes in measures:
            r = weighted_share(kept, codes, s)
            out.append({"group": label, "measure": m, **r})
    return out
