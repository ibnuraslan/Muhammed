# robust: retry each section until no frames remain todo
for s in "$@"; do for k in 1 2 3; do FQ='&tl=tl_pow.json&pre=px' node cap3.js $s out_pow 4 all > rpow$s.log 2>&1 && break; done; done
