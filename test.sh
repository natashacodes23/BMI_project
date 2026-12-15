#!/bin/sh

# Usage: ./test.sh [image]      (default image: bmi:1.0)
IMAGE="${1:-bmi:1.0}"

FAILED=0

# ---------------------------------------------------------------
# check: for inputs that must WORK. It compares the printed text.
#
#   check "<weight> <height> <unit>" "<expected output>"
#
# ---------------------------------------------------------------
check() {
  out=$(docker run --rm "$IMAGE" $1 2>/dev/null)

  if [ "$out" = "$2" ]; then
    echo "PASS: $1 -> $out"
  else
    echo "FAIL: $1 -> got '$out', expected '$2'"
    FAILED=1
  fi
}

# ---------------------------------------------------------------
# check_fails: for inputs that must be REJECTED. It checks the exit code.
#
#   check_fails "<weight> <height> <unit>"   (the program must exit with an error)
# ---------------------------------------------------------------
check_fails() {
  if docker run --rm "$IMAGE" $1 >/dev/null 2>&1; then
    echo "FAIL: '$1' should have failed but succeeded"
    FAILED=1
  else
    echo "PASS: '$1' failed as expected"
  fi
}

# ---------------------------------------------------------------
# The tests
# ---------------------------------------------------------------

# Normal case, metric: 70 / (1.75 * 1.75) = 22.86
check "70 1.75 metric"    "70 kg, 1.75 m: BMI = 22.86 (You're normal, keep it up!)"

# Normal case, imperial: 703 * 154 / (69 * 69) = 22.74
check "154 69 imperial"   "154 lb, 69 in: BMI = 22.74 (You're normal, keep it up!)"

# One test for each remaining WHO category
check "50 1.80 metric"    "50 kg, 1.8 m: BMI = 15.43 (Eattt,You are underweight!!)"
check "80 1.75 metric"    "80 kg, 1.75 m: BMI = 26.12 (You're overweight, Perhaps a salad?)"
check "100 1.75 metric"   "100 kg, 1.75 m: BMI = 32.65 (You're obese, consider a healthier diet?)"

# Error cases: the program must refuse these.
check_fails "abc 1.75 metric"   # "abc" is not a number
check_fails "70 1.75 stone"     # the unit must be metric or imperial
check_fails "-5 1.75 metric"    # a weight below zero makes no sense
check_fails "70 0 metric"       # a height of zero would divide by zero
check_fails "70 1.75"           # the unit argument is missing

# ---------------------------------------------------------------
# The summary
# ---------------------------------------------------------------

if [ "$FAILED" -eq 0 ]; then
  echo "All tests passed"
else
  echo "Some tests failed"
fi

exit $FAILED