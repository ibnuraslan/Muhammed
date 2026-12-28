#!/bin/bash
cd "$(dirname "$0")/.."
for R in "1 409" "411 819" "821 1229" "1231 1640"; do ./render_range.sh $R; done
echo ALLDONE
