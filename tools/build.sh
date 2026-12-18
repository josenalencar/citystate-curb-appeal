#!/bin/bash
# build.sh -- rebuild Curb Appeal from this repository with the game's own mod tools.
#
#   GAME=/path/to/game/executable  BLENDER=/path/to/blender  MODS=/path/to/the/game/Mods  bash tools/build.sh
#
# GAME     the Citystate Metropolis executable (Windows: ".../Citystate Metropolis.exe", run this script from Git Bash)
# BLENDER  Blender 4.x or later (5.x tested)
# MODS     the game's own Mods folder: the game only builds mods that sit there
#
# Steps: copy mod/ into MODS/CurbAppeal, export the game's prop atlas (it stays on your machine), generate the props
# in Blender, then build and check the packages. Close the game first.
set -euo pipefail
: "${GAME:?set GAME to the game executable}" "${BLENDER:?set BLENDER to the Blender executable}" "${MODS:?set MODS to the Mods folder of the game}"
R="$(cd "$(dirname "$0")/.." && pwd)"; D="$MODS/CurbAppeal"; S="$D/Source"
step(){ echo; echo "== $*"; }
tool(){ # tool template|build|check|preview FOLDER : the game's headless mod command, then its report
  rm -f "$2/build-report.json"
  SteamAppId=2828020 "$GAME" -screen-fullscreen 0 -screen-width 1280 -screen-height 720 "-mod$1" "$2" >/dev/null 2>&1 || true
  python3 - "$2/build-report.json" <<'PY'
import json, sys
r = json.load(open(sys.argv[1])); bad = 0
for it in r.get("items", []):
    ok = it.get("ok", it.get("success", True)); bad += not ok
    print(("OK   " if ok else "ERR  ") + it.get("name", "?") + ("" if ok else ": " + str(it.get("error", ""))))
for w in r.get("warnings", []): print("warn", w)
if r.get("error"): print("ERROR", r["error"])
sys.exit(1 if bad or r.get("ok") is False else 0)
PY
}
step "1/4 copy the mod sources"
mkdir -p "$S"; cp "$R/mod/mod.json" "$R/mod/preview.png" "$D/"; cp "$R/mod/Source/"*.json "$S/"
step "2/4 export the game's prop atlas"
cp "$R/tools/templates/"*.json "$S/"
tool template "$D" || echo "(template export reports errors for the items it does not export: expected)"
rm -f "$S/_prop template.json"
ATLAS=$(ls "$S"/Templates/prop/*/Prop_0_albedo.png | head -1); [ -e "$ATLAS" ] || { echo "prop atlas not exported"; exit 1; }
step "3/4 props (Blender)"
rm -rf "$S/props"; "$BLENDER" -b --factory-startup -P "$R/tools/blender/props.py" -- "$S/props" "$ATLAS" 2>&1 | grep -E '^PROP|Error' || true
step "4/4 build and check"
tool build "$D"; tool check "$D"
echo; echo "Done: $D (loads at the next city load). Previews: run the game with -modpreview \"$D\""
