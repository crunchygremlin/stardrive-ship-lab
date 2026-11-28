#!/bin/bash
# Build the test runner (unless NOBUILD=1), copy it next to UnitTests.dll, run it.
set -e
cd "$(dirname "$0")"
if [ "${NOBUILD:-0}" != "1" ]; then
  /mnt/fire/.dotnet8/dotnet build Runner.csproj -p:EnableWindowsTargeting=true -v q --nologo
  cp bin/Debug/TestRunner.dll ../TestRunner.dll
fi
cd ..
WINEPREFIX=/mnt/fire/.wine-stardrive WINEDEBUG=-all \
  wine "C:\\Program Files\\dotnet\\dotnet.exe" TestRunner.dll "$@"
