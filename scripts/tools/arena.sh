#!/bin/bash
# Run nine duels on one map: ./arena.sh ../combat-data/arena-gen1.txt [seconds]
# Builds UnitTests (the C# harness) and the Wine test runner, then runs one arena.
set -u
spec="$(readlink -f "$1")"
limit="${2:-100}"
if [ ! -r "$spec" ]; then
  echo "arena spec not readable: $1"
  exit 2
fi

stardrive_root=${STARDRIVE_ROOT:-/mnt/fire/StarDrive}
dotnet_bin=${STARDRIVE_DOTNET:-/mnt/fire/.dotnet8/dotnet}
cd "$stardrive_root" || exit 1
if [ "${NOBUILD:-0}" != "1" ]; then
  echo "== build UnitTests"
  "$dotnet_bin" build UnitTests/SDUnitTests.csproj -p:EnableWindowsTargeting=true -v q --nologo || exit 1
fi

cd UnitTests/bin/Debug/_runner || exit 1
# Every instance would otherwise open the same blackbox.log in this directory and die on it.
export STARDRIVE_LOG_FILE="${STARDRIVE_LOG_FILE:-/tmp/blackbox-$$.log}"
echo "== arena $spec, ${limit}s cap"
STARDRIVE_COMBAT_SECONDS="$limit" ./run.sh arena "$spec" 2>&1 < /dev/null
echo "== arena run exit $?"
