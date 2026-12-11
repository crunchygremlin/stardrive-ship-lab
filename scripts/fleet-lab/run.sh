#!/usr/bin/env bash
# Fleet lab — fly ladder.tsv, one flight per rung, one line per spec file.
#
#   ./run.sh              # every rung, seed 12345
#   RUNGS='st_hold fs_hold' ./run.sh
#   SEEDS='12345 777' ./run.sh
#
# The one-line rule is not cosmetic: the planet harness sizes its scenario grid from the spec
# file's line count, so two rungs in one file sit in different systems. Baseline v2's run.sh
# carries the full note.
set -u

here=$(cd "$(dirname "$0")" && pwd)
stardrive_root=${STARDRIVE_ROOT:-/mnt/fire/StarDrive}
wineprefix=${STARDRIVE_WINEPREFIX:-/mnt/fire/.wine-stardrive}
cd "$stardrive_root/UnitTests/bin/Debug" || { echo "no UnitTests/bin/Debug — build first"; exit 1; }

seeds=${SEEDS:-"12345"}
seconds=${DURATION:-120}
preset=${PRESET:-bare}
flight_timeout=${FLIGHT_TIMEOUT:-120}
want=${RUNGS:-}

data="$here/data"
specdir="$here/specs"
mkdir -p "$data" "$specdir"

ok=0; fail=0; hang=0
while IFS=$'\t' read -r rung attackers defenders extra; do
  case "$rung" in ''|'#'*) continue ;; esac
  if [ -n "$want" ]; then case " $want " in *" $rung "*) ;; *) continue ;; esac; fi
  extra=${extra%,}
  for seed in $seeds; do
    tag="$rung-$seed"
    out="$data/$rung/$seed"
    mkdir -p "$out"
    knobs=""
    if [ -n "${extra:-}" ]; then knobs=";$extra"; fi
    printf '%s\n' "|$preset|$seconds||$tag|escort=$attackers;defend=$defenders;seed=$seed$knobs" \
      > "$specdir/$tag.txt"
    timeout "$flight_timeout" env \
      STARDRIVE_LOG_FILE="$out/blackbox.log" \
      STARDRIVE_PLANET_DATA="$out" \
      WINEPREFIX="$wineprefix" WINEDEBUG=-all \
      wine 'C:\Program Files\dotnet\dotnet.exe' TestRunner.dll planet "$specdir/$tag.txt" \
      > "$out/console.log" 2>&1
    rc=$?
    case $rc in
      0)   ok=$((ok+1));   printf 'ok    %s\n' "$tag" ;;
      124) hang=$((hang+1)); printf 'HANG  %s (%ss, see %s)\n' "$tag" "$flight_timeout" "$out/console.log" ;;
      *)   fail=$((fail+1)); printf 'FAIL  %s rc=%s (%s)\n' "$tag" "$rc" "$out/console.log" ;;
    esac
  done
done < "$here/ladder.tsv"

echo "flights: ok=$ok fail=$fail hang=$hang"
[ "$fail" -eq 0 ] && [ "$hang" -eq 0 ]
