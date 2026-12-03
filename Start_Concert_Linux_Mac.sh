#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"

if [[ "${1:-}" == "--self-test" ]]; then
    exec python3 "${SCRIPT_DIR}/bridge/concert_bridge.py" --self-test
fi

python3 "${SCRIPT_DIR}/bridge/install_mod.py" >/dev/null || true

exec python3 "${SCRIPT_DIR}/bridge/concert_bridge.py" --daemon --show "$@"
