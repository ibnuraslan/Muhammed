#!/bin/bash
cd "$(dirname "$0")/.."
for R in "411 819" "821 1229"; do ./render_range.sh $R; done
echo ALLDONE
