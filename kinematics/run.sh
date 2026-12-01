#!/bin/sh
# Prefer FreeCAD's Python: it already contains numpy.
set -e
FREECAD_PY="/Applications/FreeCAD.app/Contents/Resources/bin/python"
if [ -x "$FREECAD_PY" ]; then
  exec "$FREECAD_PY" "$@"
fi
exec python3 "$@"
