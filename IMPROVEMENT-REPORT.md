# Improvement report: AI use for schoolwork, RAND Survey Panels

| | |
|---|---|
| Study | AI Use in Schools Is Quickly Increasing but Guidance Lags Behind: Findings from the RAND Survey Panels |
| Authors | Christopher Joseph Doss, Robert Bozick, Heather L. Schwartz, Lisa Chu, Lydia R. Rainey, Ashley Woo, Justin Reich, Jesse Dukes, 2025 |
| Version used | RAND research report RR-A4180-1, 2025, https://doi.org/10.7249/rra4180-1 |
| Census score before | 2 of 6: method described (survey panels, exact question, dates, sample sizes, a weighted share with intervals); no code or data published |
| Census score after | 3 of 6: code written from the report's description, from the answer file with its ready-made weights to the weighted share and its 95 percent interval, tested on made-up files; mark "our code, never run on the authors' data" |
| Date | 29 December 2026 |
| Done by | Claude Opus, under the census project's improvement protocol |
| Cost | 3.88 dollars at API list prices: 1.37 for the searches, the code and its checks and 2.51 for the second check and this repository |

## 1. Summary
The authors published no code and no data. The answers behind the main number are on the RAND Survey Panels Data Portal, open only to registered users with an institutional address. This repository adds code, written from the report, that turns that answer file into the weighted share of students who use AI for schoolwork and its 95 percent interval. It was tested on toy and made-up files only, so it shows how the number is made, not that it comes out as printed.

## 2. What the authors published
The report (20 pages with an appendix of interval tables). No code, no data and no technical documentation: note 3 says the documentation for these panels is forthcoming. Places searched:
- The report itself, its links and its text (25 December 2026): no link to data, code or a supplement.
- The publisher's page of the report and RAND's panel pages (25 and 26 December 2026): they refuse automated requests. A person opened the report page and a later report on the same panel in a browser; both describe the weights in words only.
- The RAND Survey Panels Data Portal (26 December 2026): registration with an institutional address is needed; not requested.
- GitHub (three searches), DataCite, Zenodo, OSF and Hugging Face (25 to 29 December 2026): nothing for this report. Harvard Dataverse and ICPSR refused the request.
- The lab of one author (MIT Teaching Systems Lab) and its GitHub: no repository for this report.

## 3. What was improved
`code/` holds the chain. It reads an answer file with one row per respondent, keeps those with an answer to the question on AI use for schoolwork, keeps middle and high school students by their own reported grade, counts as users everyone who did not answer "never", and computes the weighted share, its linearized standard error and a 95 percent interval. It gives the total and the three frequency groups of Figure 1, for all students, middle school and high school. Every open choice is a named switch in `code/settings.json`, with its place in the report.

The weights are taken as a ready-made column of the panel file. The code does not build weights: the report says the tabulations were weighted to national figures on key demographic variables, but it names neither the variables for this panel nor the figures. Without a weight column the chain stops with a message.

`code/make_madeup.py` writes a made-up answer file with the shape the report gives (321 middle school and 531 high school answers, 69 more answers outside grades 6 to 12 or with no grade, a few blank answers). Its answers and weights are random. `out/` holds runs on made-up data only: their shares mean nothing.

## 4. How it was checked
The checks were run by the builder, then again by a second agent that had not built the code. The second agent first wrote its own version of the share and its interval from the report and the frozen note, ran it on the same made-up file, and got the same share and bounds for all students; its grade-band bounds differ by at most 0.03 point because it treated each band as a part of the whole sample (see the choices below).
- Toy file with hand-computed results: weighted share, standard error, interval bounds, the split by grade, the three groups that add up to the total, and a stop when the weight column is missing. All pass.
- A second toy file, added at the second check, with the answer "daily" and the edge grades 6, 7, 8, 9, 11 and 12, which the first toy file did not reach. All pass.
- Twelve planted errors, each in a copy of the code: an unweighted share, "never" counted as use, blank answers counted as "never", grade 5 or grade 9 counted as middle school, a symmetric interval, a variance without its small-sample factor, all respondents kept whatever their grade; and four added at the second check, which first passed the builder's tests: "daily" left out of use, "once per week or more" reduced to one answer, grade 12 left out of high school, grade 6 left out of middle school. The tests fail for all twelve. The second agent planted five more of its own (an inverse weight, a normal quantile in place of Student t, rows with no grade kept, a refusal code counted as an answer, a wrong denominator); the tests caught each.
- On printed values: the three printed groups of Figure 1 add up to the printed totals for all, middle and high school students (54, 41, 61), which supports the reading that the total is everyone who did not answer "never". The logit interval gives every printed bound of Table A.1 with one design effect for each group of students; the second agent found the same with its own search. A symmetric interval gives eight of the nine rows too and fails only one middle school row (once per week or more, 13 percent, from 10 to 18), so the support for the logit form rests on that row and on the uneven bounds. The design effects are fitted in the tests only; the code does not use them.
- A run from a clean copy gave the same outputs.

The main number was not computed: there are no data in reach.

## 5. What it does not do
It does not reproduce 54 percent, or any number of the report: it never ran on the authors' answers. It does not build survey weights. It does not cover the teachers' figure (53 percent, Figure 2) or any other figure, although the same code would apply to a teacher file with its own answer codes.

## 6. Choices the paper does not state
- Which survey: the report lists two student surveys of 2025. The February to March survey is used, because the appendix gives 852 students for it with the same shares as Figure 1.
- Which count is the sample: Figure 1 gives 921 students in all, but its two grade groups add up to 852, the count in the appendix table. The default keeps the 852 middle and high school students; a switch keeps all 921 respondents. The report does not say which count the 54 rests on.
- Grade bands: middle school grades 6 to 8, high school 9 to 12.
- Blank answers are dropped.
- Interval: logit form, linearized standard error, each respondent its own sampling unit, Student t with n minus 1 degrees of freedom. The report's bounds are asymmetric, which a symmetric interval cannot give.
- Intervals by grade band: each band is treated as its own sample. Survey software often treats a band as a part of the whole sample instead; on made-up data the two forms move the bounds of the bands by at most 0.03 point and leave the shares unchanged. Found at the second check, not a switch.
- Names of the columns of the answer file: unknown, set as switches.
Details: `out/choices.tsv` and `code/settings.json`.

## 7. How to get the data
The answers of the American Youth Panel are held by RAND. The RAND Survey Panels Data Portal gives survey files to registered users; registration asks for an institutional address. Whether the February to March 2025 student file is on the portal was not established. Nothing was obtained for this improvement, and the repository holds no data.

## 8. How to run it
Python 3.11 with SciPy (tested with SciPy 1.13). From the folder `improved/`, with the answer file `answers.csv` in a folder and the column names set in `code/settings.json`:
`python3 code/run_all.py <folder>` writes `out/results.tsv`.
All checks, from the folder `improved/`: `sh test/run_checks.sh` writes `out/checks.txt` (it makes a made-up file, runs the chain on it, the two toy tests, the checks on printed values and the twelve planted errors).

## 9. Files
improved/: `code/` (the chain, its settings, the writer of made-up files), `test/` (two toy tests, checks on printed values, planted errors, the script that runs them all), `out/` (checks, choices and a run on made-up data only), `inputs/SOURCES.tsv` (where each input is held), `log/frozen.txt` (the choices and tests written down before any run).
