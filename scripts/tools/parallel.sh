#!/bin/bash
# Run duels concurrently. Input: a file of "Attacker|Defender|tag" lines.
# JOBS (default 3), SECONDS_LIMIT (default 120) per duel, START_GAP (default 8) seconds
# between launches. StarDrive saves StarDrive.user.config on every start, so two processes
# starting at the same instant abort with a configuration error; hence the gap and the retry.
set -u
spec="$(readlink -f "$1")"
if [ ! -r "$spec" ]; then
  echo "spec not readable: $1"
  exit 2
fi
jobs="${JOBS:-3}"
limit="${SECONDS_LIMIT:-120}"
gap="${START_GAP:-8}"
stardrive_root=${STARDRIVE_ROOT:-/mnt/fire/StarDrive}
dir=${STARDRIVE_COMBAT_DATA:-$stardrive_root/combat-data}
cd "$stardrive_root/UnitTests/bin/Debug/_runner" || exit 1

launch() { # a|b|tag
  local a="$1" b="$2" tag="$3"
  printf '%s|%s|1|%s\n' "$a" "$b" "$tag" > "$dir/spec-$tag.txt"
  STARDRIVE_COMBAT_SECONDS="$limit" NOBUILD=1 ./run.sh matrix "../combat-data/spec-$tag.txt" \
      > "$dir/log-$tag.txt" 2>&1 < /dev/null &
}

n=0
tags=""
while IFS='|' read -r a b tag; do
  [ -z "${a:-}" ] && continue
  case "$a" in \#*) continue ;; esac
  [ $n -gt 0 ] && sleep "$gap"
  launch "$a" "$b" "$tag"
  tags="$tags $tag"
  n=$((n + 1))
  if [ $((n % jobs)) -eq 0 ]; then wait; fi
done < "$spec"
wait

# anything that died on the config race gets one more go
for tag in $tags; do
  if ! grep -q "PASS " "$dir/log-$tag.txt" 2>/dev/null; then
    IFS='|' read -r a b _ < "$dir/spec-$tag.txt"
    echo "retry $tag"
    sleep "$gap"
    launch "$a" "$b" "$tag"
    wait
  fi
done

echo "ALL DONE"
grep -h -E "PASS |FAIL |MATRIX" "$dir"/log-*.txt | tail -40
