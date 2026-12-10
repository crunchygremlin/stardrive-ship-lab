#!/bin/bash
# Fly one arena spec in N private installs at once, to find out whether the
# game/blackbox.log lock is per install or per machine.
#   bash tools/install-arena.sh 4 /mnt/fire/StarDrive/combat-data/spec-pool-e1-s0.txt
#
# StarDriveTestContext.ConfigureAssembly does Directory.SetCurrentDirectory("../../../game")
# from UnitTests/bin/Debug, so an install is just <root>/game plus <root>/UnitTests/bin/Debug.
# Both are reflink copies of the real ones (btrfs), so the first run costs seconds, not gigabytes.
# The test derives its output dir from the game dir it runs in, so every instance writes its
# JSON to its own <root>/combat-data and no two instances touch the same file.
set -u
n=${1:?usage: install-arena.sh <instances> <spec>}
spec=$(readlink -f "${2:?usage: install-arena.sh <instances> <spec>}")
# PARTS=<dir> flies a different part-$i.txt in each install instead of the whole spec in every
# one, which is what makes 8 installs 8x the data rather than the same data 8 times.
parts=${PARTS:-}
src=${SRC:-/mnt/fire/StarDrive}
root=${ROOT:-/mnt/fire/sdrun}
prefix=${PREFIX:-/mnt/fire/.wine-stardrive}
limit=${SECONDS_LIMIT:-90}
logdir=$root/logs
mkdir -p "$root" "$logdir"

# a stray instance from an earlier run holds a lock the same way a live one does
pkill -f 'Test[R]unner' 2>/dev/null

setup() {
  local d=$1
  mkdir -p "$d"
  [ -d "$d/game" ] || cp -a --reflink=auto "$src/game" "$d/game" || return 1
  if [ ! -d "$d/UnitTests/bin/Debug" ]; then
    mkdir -p "$d/UnitTests/bin"
    cp -a --reflink=auto "$src/UnitTests/bin/Debug" "$d/UnitTests/bin/Debug" || return 1
  fi
  if [ ! -f "$d/UnitTests/bin/Debug/TestRunner.dll" ]; then
    cp -f "$src/UnitTests/bin/Debug/_runner/bin/Debug/TestRunner.dll" "$d/UnitTests/bin/Debug/" || return 1
  fi
  # the prefix is shared state too: GlobalStats.LoadConfig rewrites
  # AppData/Roaming/StarDrive/StarDrive.user.config on every start, and a second
  # instance saving it while the first reads it dies in setup the same way the log did
  [ -d "$d/prefix" ] || cp -a --reflink=auto "$prefix" "$d/prefix" || return 1
}

for i in $(seq 1 "$n"); do
  setup "$root/inst$i" || { echo "setup failed for inst$i"; exit 1; }
done

start=$(date +%s.%N)
for i in $(seq 1 "$n"); do
  d="$root/inst$i"
  : > "$logdir/inst$i.txt"
  part=$spec
  [ -n "$parts" ] && part=$(readlink -f "$parts/part-$i.txt")
  ( cd "$d/UnitTests/bin/Debug" &&
    STARDRIVE_COMBAT_SECONDS="$limit" WINEPREFIX="$d/prefix" WINEDEBUG=-all \
      wine "C:\\Program Files\\dotnet\\dotnet.exe" TestRunner.dll arena "$part" \
      > "$logdir/inst$i.txt" 2>&1 < /dev/null ) &
done
wait
end=$(date +%s.%N)

pass=0
for i in $(seq 1 "$n"); do
  if grep -q "^PASS  arena" "$logdir/inst$i.txt"; then
    pass=$((pass + 1))
  else
    echo "FAIL inst$i: $(grep -m1 -E 'FATAL|FAIL |Exception' "$logdir/inst$i.txt" | cut -c1-160)"
  fi
done

if [ -n "$parts" ]; then
  # Each install flies its own part, so the parts already sum to the flights this batch did.
  # Multiplying by the pass count again reports 8x the real work.
  total=$(cat "$parts"/part-*.txt | grep -cvE '^\s*(#|$)')
else
  total=$((pass * $(grep -cvE '^\s*(#|$)' "$spec")))
fi
awk -v s="$start" -v e="$end" -v n="$n" -v p="$pass" -v total="$total" \
  'BEGIN{ printf "N=%d  wall=%.1f s  ok=%d/%d  flights=%d  rate=%.1f/s\n", n, e-s, p, n, total, total/(e-s) }'
