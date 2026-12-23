# $1 = kernel নাম; শেষ হওয়া পর্যন্ত অপেক্ষা, ব্যর্থ হলে লগের শেষ অংশ দেখায়
sleep 90
for i in $(seq 1 660); do
  S=$(kaggle kernels status "$KAGGLE_USERNAME/$1" 2>&1 || true); echo "$S"
  case "$S" in *COMPLETE*) exit 0;; *ERROR*|*CANCEL*) kaggle kernels output "$KAGGLE_USERNAME/$1" -p /tmp/l >/dev/null 2>&1 || true; cat /tmp/l/*.log 2>/dev/null | tail -n 30; exit 1;; esac
  sleep 30
done
exit 1
