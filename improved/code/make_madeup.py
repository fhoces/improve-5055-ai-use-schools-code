"""Write a made-up answer file with the shape of Figure 1 of the report. Its answers and weights are random: they mean nothing.

Shape (Figure 1 note and Table A.1): 321 middle school and 531 high school answers, 69 more answers from rows outside
grades 6 to 12 or with no grade (921 in all), plus a few rows with a blank answer. Usage: python3 code/make_madeup.py <folder> [seed]
"""
import csv
import random
import sys
from pathlib import Path


def main():
    folder = Path(sys.argv[1])
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 20261229
    rng = random.Random(seed)
    folder.mkdir(parents=True, exist_ok=True)
    rows = []
    shape = [(range(6, 9), 321), (range(9, 13), 531)]
    for grades, k in shape:
        for _ in range(k):
            rows.append((rng.choice(list(grades)), rng.randint(1, 5)))
    for i in range(69):
        rows.append((5 if i % 3 else None, rng.randint(1, 5)))
    for _ in range(15):  # skipped the question
        rows.append((rng.choice(range(6, 13)), None))
    rng.shuffle(rows)
    with (folder / "answers.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["respondent_id", "grade", "ai_schoolwork_freq", "weight"])
        for i, (g, a) in enumerate(rows, 1):
            wt = rng.lognormvariate(0, 0.5)
            w.writerow([f"R{i:05d}", "" if g is None else g, "" if a is None else a, f"{wt:.6f}"])
    print(f"wrote answers.csv with {len(rows)} made-up rows (seed {seed})")


if __name__ == "__main__":
    main()
