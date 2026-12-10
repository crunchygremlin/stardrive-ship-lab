#!/usr/bin/env bash
# Fly one spec chunk at a time on the main tree.
# The reflink installs race at empire setup (Empire.GetAssaultShuttleName NRE) and
# two gleichzeitige arena.sh runs in one tree collide on user.config, so this runs
# strictly one process and waits for it.
set -u
spec=${1:?usage: fly-serial.sh <spec> [chunk] [outdir]}
chunk=${2:-400}
out=${3:-/mnt/fire/sdrun-serial}
mkdir -p "$out/parts" "$out/logs"
if ! ls "$out"/parts/p* >/dev/null 2>&1; then
  split -l "$chunk" -d -a 4 "$spec" "$out/parts/p"
fi
total=$(ls "$out"/parts/p* 2>/dev/null | grep -vc '\.done$')
n=0
for f in "$out"/parts/p*; do
  case "$f" in *.done) continue ;; esac
  b=$(basename "$f")
  n=$((n+1))
  STARDRIVE_LOG_FILE="$out/logs/$b.txt" NOBUILD=1 \
    bash /home/danny/Code/stardrive-ship-lab/scripts/tools/arena.sh "$f" 60 > "$out/logs/$b.out" 2>&1
  rc=$?
  echo "$(date +%H:%M:%S) $b exit=$rc $(grep -hoE '^(PASS|FAIL)[^(]*' "$out/logs/$b.out" | head -1) [$n/$total]" >> "$out/logs/exits"
  grep -q '^PASS' "$out/logs/$b.out" && touch "$out/parts/$b.done"
done
echo "serial done: $(ls "$out"/parts/*.done 2>/dev/null | wc -l)/$total"
