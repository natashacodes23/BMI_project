#!/bin/sh

URL="http://localhost:8000"


FAILED=0

# ---------------------------------------------------------------
# check: a small function we write once and use for every test.
#
#   check "<name>" "<address>" "<text that must appear in the reply>"
# ---------------------------------------------------------------
check() {

  reply=$(curl -s "$URL$2")

  if echo "$reply" | grep -qF -- "$3"; then
    echo "PASS: $1"
  else
    echo "FAIL: $1 -> got '$reply', expected it to contain '$3'"
    FAILED=1
  fi
}

# ---------------------------------------------------------------
# The tests. Each line is one question to the website.
# ---------------------------------------------------------------

check "home page loads"        "/"                                          "BMI Calculator"

# Normal cases: the calculation must be right, in both unit systems.
check "metric normal"          "/calculate?unit=metric&weight=70&height=1.75"    "70 kg, 1.75 m: BMI = 22.86 (You're normal, keep it up!)"
check "imperial normal"        "/calculate?unit=imperial&weight=154&height=69"   "154 lb, 69 in: BMI = 22.74 (You're normal, keep it up!)"

# (underweight, overweight, obese) to choose which picture to show.
check "underweight"            "/calculate?unit=metric&weight=50&height=1.80"    "underweight"
check "overweight"             "/calculate?unit=metric&weight=80&height=1.75"    "overweight"
check "obese"                  "/calculate?unit=metric&weight=100&height=1.75"   "obese"


check "abc is rejected"        "/calculate?unit=metric&weight=abc&height=1.75"   "\"ok\": false"
check "bad unit is rejected"   "/calculate?unit=stone&weight=70&height=1.75"     "\"ok\": false"
check "negative weight"        "/calculate?unit=metric&weight=-5&height=1.75"    "\"ok\": false"
check "zero height"            "/calculate?unit=metric&weight=70&height=0"       "\"ok\": false"

# ---------------------------------------------------------------
# The summary
# ---------------------------------------------------------------

if [ "$FAILED" -eq 0 ]; then
  echo "All website tests passed"
else
  echo "Some website tests failed"
fi

exit $FAILED