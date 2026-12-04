#!/usr/bin/env bash
set -euo pipefail
DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
exec python3 "$DIR/FGF/episode_launcher.py" --config "$DIR/3DCP_BCLaunch.json" "$@"
