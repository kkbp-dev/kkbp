#!/usr/bin/env bash
# Exports one card once per face type (headmod) the game lists, for testing the importer on each head.
# It asks the game for its face types ("list_heads", written to <output>/heads.json), then exports
# the heads in batches of BATCH per game launch ("heads": [keys]), restarting the game between
# batches as KK's memory grows over a long session. Face types are named by a key that stays the same
# across launches (heads.json maps each to its name; ids change as the Sideloader numbers mods). A head
# that already has a bundle in <output>/head <key>/ is skipped, so a stopped run picks up where it left
# off. Each batch's result is kept in <output>/results/, and the heads that failed are listed at the end.
#
# Usage: scripts/export-heads.sh kk|kks [card.png] [output folder]
#   The card defaults to the game's Sample Card, the output to batch_exporter_testing/heads/<game>.
# Environment: BATCH heads per game launch (default 20), HEADS keys or names to export instead of all
# (comma-separated), KKBP_GAMES_DIR. Run a memory watchdog alongside it ("Running the games safely"
# in CLAUDE.md).
set -euo pipefail

repo="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
[[ $# -ge 1 ]] || { sed -n '2,14p' "$0" | sed 's/^# \{0,1\}//'; exit 1; }
game="$1"
case "$game" in
  kk|kks) ;;
  *) echo "export-heads: face types can be exported in kk or kks, not '$game'" >&2; exit 1 ;;
esac
card="$(realpath "${2:-$repo/contract/sample-cards/$game.png}")"
out="$(realpath -m "${3:-$repo/batch_exporter_testing/heads/$game}")"
batch="${BATCH:-20}"
mkdir -p "$out/results"

winpath() { printf 'Z:%s' "${1//\//\\\\}"; }
# Wine can take a while to end the game after auto-export.sh stops it; the next launch must wait.
proc=$([[ $game == kk ]] && echo Koikatu.exe || echo KoikatsuSunshin)
closed() {
  for _ in $(seq 1 60); do pgrep -x "$proc" >/dev/null || return 0; sleep 1; done
  echo "export-heads: $proc is still running; stopping it" >&2
  pkill -x "$proc" || true
  sleep 5
}

if [[ ! -s "$out/heads.json" ]]; then
  echo "== Listing the face types"
  closed
  "$repo/scripts/auto-export.sh" "$game" "$card" "$out" "\"list_heads\": \"$(winpath "$out/heads.json")\"" > "$out/results/list.json"
fi

# The face types still to export (keys with no bundle, a manifest, under head <key>/), then the total.
mapfile -t todo < <(python3 "$repo/scripts/export_heads.py" todo "$out" "${HEADS:-}")
total=$(python3 "$repo/scripts/export_heads.py" total "$out")
echo "== $total face types; ${#todo[@]} to export, $batch per game launch"

n=0
for ((i = 0; i < ${#todo[@]}; i += batch)); do
  keys=("${todo[@]:i:batch}")
  n=$((n + 1))
  list=$(printf '"%s",' "${keys[@]}")
  echo "== Batch $n: face types ${keys[*]}"
  closed
  # A few minutes per head, and the game's start.
  KKBP_EXPORT_TIMEOUT=$(( ${#keys[@]} * 300 + 300 )) \
    "$repo/scripts/auto-export.sh" "$game" "$card" "$out" "\"heads\": [${list%,}]" > "$out/results/batch-$(date +%Y%m%d-%H%M%S).json" || true
done

python3 "$repo/scripts/export_heads.py" summary "$out" "${HEADS:-}"
