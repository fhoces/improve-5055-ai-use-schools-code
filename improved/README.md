# Code written from Doss and coauthors (2025), RAND Research Report RR-A4180-1

The report on this improvement, with what it does and does not do, is [../IMPROVEMENT-REPORT.md](../IMPROVEMENT-REPORT.md).

- `code/run_all.py`: one command, from the inputs folder to `results.tsv` (share, bounds and n for all students, middle school and high school;
  the total and the three frequency groups of Figure 1). It stops with a message when the answer file or its weight column is missing.
- `code/share.py`: the steps (rows kept, weighted share, linearized standard error, logit interval).
- `code/settings.json`: every choice the report leaves open, each with its place in the report; `out/choices.tsv` lists them.
- `code/make_madeup.py`: a made-up answer file in the shape the report gives (group sizes, rows outside grades 6 to 12, blank answers).
- `test/test_all.py`, `test/test_more.py`: toy files with results computed by hand. `test/printed_checks.py`: checks on values the report prints.
  `test/planted.py`: planted errors that must be caught. `test/run_checks.sh` runs them all and writes `out/checks.txt`.
- `out/`: runs on made-up data only; their shares mean nothing.
- `log/frozen.txt`: the note written before any run, with the lines added at the second check.
