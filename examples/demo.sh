#!/bin/sh
# Demo: run the validator on the clean example register (PASS, exit 0)
# and on the deliberately broken register (FAIL, exit 1, exactly 4 failures).
# The example window is fixed at 2026-12-06, so --as-of is pinned here;
# without it the validator judges "overdue" against today.
set -u
cd "$(dirname "$0")/.."

# The push loses the executable bit on register-check (Day 3 lesson), so use
# python3 when the wrapper is not executable yet.
RUN="./register-check"
[ -x ./register-check ] || RUN="python3 register-check"

echo "== Clean example register (expect PASS, exit 0) =="
$RUN --as-of 2026-12-06 examples/register-example.csv
clean_status=$?
echo "exit code: $clean_status"
echo
echo "== Broken example register (expect FAIL, exit 1, exactly 4 failures) =="
$RUN --as-of 2026-12-06 examples/broken-register.csv
broken_status=$?
echo "exit code: $broken_status"
echo
if [ "$clean_status" -eq 0 ] && [ "$broken_status" -eq 1 ]; then
  echo "Demo OK: clean register passes, broken register fails loudly."
  exit 0
else
  echo "Demo FAILED: expected clean=0 and broken=1, got clean=$clean_status broken=$broken_status."
  exit 1
fi
