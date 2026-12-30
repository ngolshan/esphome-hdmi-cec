# build both parts side by side, then every check, the assembly file and the pictures side by side (they reuse the cached parts)
P="${FREECAD_PYTHON:-/c/Program Files/FreeCAD 26.3/bin/python.exe}"; cd "$(dirname "$0")"; T=$(mktemp -d)
"$P" build.py base >$T/s 2>&1 & "$P" build.py cover >$T/l 2>&1 & wait; cat $T/s $T/l; echo "parts $SECONDS s"
for k in fit drop surf xiao; do "$P" verify.py $k >$T/v_$k 2>&1 & done; "$P" build.py doc >$T/d 2>&1 & for k in 0 1 2; do "$P" pics.py $k >$T/p$k 2>&1 & done; wait
cat $T/v_fit $T/v_drop $T/v_xiao $T/v_surf $T/d $T/p?; echo "total $SECONDS s"
