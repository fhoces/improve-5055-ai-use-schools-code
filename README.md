# Improvement of "AI Use in Schools Is Quickly Increasing but Guidance Lags Behind: Findings from the RAND Survey Panels" (Doss, Bozick, Schwartz, Chu, Rainey, Woo, Reich and Dukes)

RAND Corporation, Research Report RR-A4180-1, 2025.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: Python code, written from the report
by the census project, for the chain behind its main number, the weighted share of middle and high school students who use AI for schoolwork
(54 percent in early 2025, Figure 1 and Table A.1), with its 95 percent interval, by grade band. It has never run on the authors' data. Everything
is in `improved/`. It holds none of the authors' materials and no input data. The folder `improved/out/` holds runs on made-up data only: their
shares mean nothing.

## Where to get the original materials

- **The report**: https://doi.org/10.7249/rra4180-1. The authors published no code and no data for it. Section 2 of the report lists the places
  searched.
- **The answers of the American Youth Panel** (student survey of February to March 2025, with the panel's ready-made weights): held by RAND. The
  RAND Survey Panels Data Portal, https://rspdata.org, gives survey files to registered users; registration asks for an institutional address.
  Whether this survey's file is on the portal was not established.

The file name and the column names are set in `improved/code/settings.json` and listed in `improved/inputs/SOURCES.tsv`.

## Running

Python 3.11 with SciPy. From `improved/`:

    sh test/run_checks.sh                     # made-up file, toy tests, checks on printed values, planted errors; writes out/checks.txt
    python3 code/run_all.py <inputs folder>   # with the real answer file; writes out/results.tsv
