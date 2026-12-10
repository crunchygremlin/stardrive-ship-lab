#!/bin/bash
# Fly one big arena spec as many small maps, PARALLEL at a time.
#   bash tools/fly-chunks.sh arena-first-run.txt [chunk=400] [parallel=8]
#
# Why chunks: the arena updates every ship on one map at every fixed step, so per-flight cost grows
# with map size (200 flights = 133 ms/flight measured). A whole-pool map would be one map of
# thousands of pairs and hours per flight. Chunks keep the map the size that was measured.
#
# Each chunk is one arena run in one install. install-arena.sh is called once per batch with
# PARTS=<dir>, so install i flies part-i.txt. ROOT holds the installs and the chunk list, and a
# chunk whose .done marker exists is skipped, so a killed run resumes instead of restarting.
set -u
here=$(dirname "$(readlink -f "$0")")
spec=$(readlink -f "${1:?usage: fly-chunks.sh <spec> [chunk] [parallel]}")
chunk=${2:-400}
par=${3:-8}
root=${ROOT:-/mnt/fire/sdrun-run1}
parts=$root/parts
mkdir -p "$parts"

total=$(grep -cvE '^\s*(#|$)' "$spec")
if ! ls "$parts"/c*.txt >/dev/null 2>&1; then
  split -d -a 4 -l "$chunk" --additional-suffix=.txt "$spec" "$parts/c"
fi
mapfile -t all < <(ls "$parts"/c*.txt)
todo=()
for f in "${all[@]}"; do [ -f "$f.done" ] || todo+=("$f"); done
echo "spec $spec: $total flights -> ${#all[@]} chunks of $chunk, ${#todo[@]} to fly, $par at a time"

batch=()
flush() {
  [ ${#batch[@]} -eq 0 ] && return 0
  rm -rf "$parts/cur"; mkdir -p "$parts/cur"
  local j=0 f
  for f in "${batch[@]}"; do j=$((j + 1)); ln -sf "$f" "$parts/cur/part-$j.txt"; done
  local out
  out=$(ROOT=$root PARTS=$parts/cur bash "$here/install-arena.sh" "$j" "${batch[0]}" 2>&1)
  echo "$out"
  # Mark per instance, not per batch: install-arena.sh flies one part per install, so a
  # chunk whose own install passed is complete even when a sibling died. All-or-nothing
  # marking threw away five finished chunks every time a sixth instance hit the memory wall.
  if grep -q 'setup failed' <<<"$out"; then
    echo "  setup failed; nothing marked"
  else
    local failed idx=0
    failed=$(grep -oE '^FAIL inst[0-9]+' <<<"$out" | grep -oE '[0-9]+$' | tr '\n' ' ')
    for f in "${batch[@]}"; do
      idx=$((idx + 1))
      case " ${failed:-} " in
        *" $idx "*) echo "  chunk $(basename "$f" .txt) unmarked (inst$idx failed)" ;;
        *) touch "$f.done" ;;
      esac
    done
  fi
  batch=()
}

for f in "${todo[@]}"; do
  batch+=("$f")
  if [ ${#batch[@]} -ge "$par" ]; then flush; fi
done
flush

done=$(ls "$parts"/c*.txt.done 2>/dev/null | wc -l)
echo "chunks done: $done/${#all[@]}"
du -sb "$root"/inst*/combat-data 2>/dev/null | awk '{s += $1} END {printf "output so far: %.2f GB apparent\n", s / 1e9}'
