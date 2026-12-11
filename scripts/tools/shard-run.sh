#!/bin/bash
# Run one arena process per shard spec, staggered so the config write does not race.
#   bash tools/shard-run.sh spec-e5-s0.txt spec-e5-s1.txt ...
# JOBS caps how many run at once (default: all), START_GAP staggers launches (default 8 s),
# SECONDS_LIMIT is the sim cap per flight (default 90). Shards that die on the config race
# are relaunched once, the same way parallel.sh handles it.
#
# The spec paths are resolved before the cd: the matrix harness runs with a different working
# directory, so a relative argument would be looked for somewhere else entirely.
set -u
jobs="${JOBS:-0}"
gap="${START_GAP:-8}"
limit="${SECONDS_LIMIT:-90}"
stardrive_root=${STARDRIVE_ROOT:-/mnt/fire/StarDrive}
dir=${STARDRIVE_COMBAT_DATA:-$stardrive_root/combat-data}

specs=""
for s in "$@"; do specs="$specs $(readlink -f "$s")"; done
[ -z "$specs" ] && { echo "usage: shard-run.sh <spec...>"; exit 2; }

cd "$stardrive_root/UnitTests/bin/Debug/_runner" || exit 1

tagof() { local t; t="$(basename "$1" .txt)"; echo "${t#spec-}"; }

launch() {
  local spec="$1" tag
  tag="$(tagof "$spec")"
  STARDRIVE_COMBAT_SECONDS="$limit" STARDRIVE_LOG_FILE="$dir/blackbox-$tag.log" NOBUILD=1 ./run.sh matrix "$spec" \
      > "$dir/log-$tag.txt" 2>&1 < /dev/null &
  echo "launched $tag"
}

n=0
running=0
for spec in $specs; do
  [ "$n" -gt 0 ] && sleep "$gap"
  launch "$spec"
  n=$((n + 1))
  running=$((running + 1))
  if [ "$jobs" -gt 0 ] && [ "$running" -ge "$jobs" ]; then wait; running=0; fi
done
wait

for spec in $specs; do
  tag="$(tagof "$spec")"
  if ! grep -q "PASS " "$dir/log-$tag.txt" 2>/dev/null; then
    echo "retry $tag"
    sleep "$gap"
    launch "$spec"
    wait
  fi
done

pass=0
for spec in $specs; do
  tag="$(tagof "$spec")"
  c=$(grep -c "PASS " "$dir/log-$tag.txt" 2>/dev/null)
  pass=$((pass + ${c:-0}))
done
echo "ALL DONE ($n shards, $pass passed)"
