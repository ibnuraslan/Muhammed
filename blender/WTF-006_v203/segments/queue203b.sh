#!/bin/bash
cd "$(dirname "$0")/.."
for R in "821 1229" "1231 1640"; do ./render_range.sh $R; done
echo ALLDONE
