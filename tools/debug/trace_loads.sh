#!/bin/sh
# Warp to each scene on the current build with tools/lua/trace_loads.lua: work/qa/tl/<scene>/log.txt lists every file
# read with its heap dest (which table packs a screen loads), shots every 500 frames prove the screen drew.
#   sh tools/debug/trace_loads.sh SCENE [SCENE..]   (FRAMES=6500 by default; saves from work/qa/regen/<scene>/)
SKILL=$(python tools/skill.py); R=$(cygpath -m "$PWD" 2>/dev/null || pwd)
for n in "$@"; do
  sav=""; [ -f "work/qa/regen/$n/memcard1.mcd" ] && sav="--sav work/qa/regen/$n/memcard1.mcd"
  python -X utf8 "$SKILL/scripts/emu.py" build/tmgg_en_disc1.cue --out "work/qa/tl/$n" --debugger \
    --script tools/lua/redux_getlocl.lua --script tools/debug/warp.lua --script tools/lua/trace_loads.lua \
    --var "SCENE='$n'" --var "SCENES=[[$R/tools/debug/scenes.txt]]" --frames "${FRAMES:-6500}" $sav \
    --shot-every 500 >/dev/null 2>&1
  echo "$n: exit $? $(grep -o '[A-Z_0-9]*\.FPK\|EX_BUKI\.MFP' "work/qa/tl/$n/log.txt" 2>/dev/null | sort -u | tr '\n' ' ')"
done
