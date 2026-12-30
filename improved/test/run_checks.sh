#!/bin/sh
# Runs every check and writes out/checks.txt. Usage: sh test/run_checks.sh  (from the folder that holds code/ and test/)
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 NUMEXPR_MAX_THREADS=2 POLARS_MAX_THREADS=2
set -e
M=$(mktemp -d)
python3 code/make_madeup.py "$M" > /dev/null
python3 code/run_all.py "$M" --label results-on-madeup-data
{
  echo "# Checks of the chain. Runs on toy and made-up files only; no share of made-up answers is a finding."
  python3 test/test_all.py --madeup "$M" || true
  python3 test/test_more.py || true
  python3 test/printed_checks.py || true
  python3 test/planted.py || true
} > out/checks.txt
rm -r "$M"
grep -c '^PASS' out/checks.txt | sed 's/^/PASS lines: /'
grep '^FAIL' out/checks.txt || echo "no FAIL lines"
