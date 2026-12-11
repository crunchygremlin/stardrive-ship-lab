#!/bin/bash
# Build the test runner (unless NOBUILD=1), copy it next to UnitTests.dll, run it.
set -e
# Tracked copy: roots are env-overridable (defaults unchanged). This file is
# identical to the fire _runner/run.sh today; this change intentionally
# diverges it so the shipped copy works against any checkout.
dotnet_bin=${STARDRIVE_DOTNET:-/mnt/fire/.dotnet8/dotnet}
wineprefix=${STARDRIVE_WINEPREFIX:-/mnt/fire/.wine-stardrive}
cd "$(dirname "$0")"
if [ "${NOBUILD:-0}" != "1" ]; then
  "$dotnet_bin" build Runner.csproj -p:EnableWindowsTargeting=true -v q --nologo
  cp bin/Debug/TestRunner.dll ../TestRunner.dll
fi
cd ..
WINEPREFIX="$wineprefix" WINEDEBUG=-all \
  wine "C:\\Program Files\\dotnet\\dotnet.exe" TestRunner.dll "$@"
