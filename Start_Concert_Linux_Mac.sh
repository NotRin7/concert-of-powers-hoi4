#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"

if [[ "${1:-}" == "--self-test" ]]; then
    exec python3 "${SCRIPT_DIR}/bridge/concert_bridge.py" --self-test
fi

python3 "${SCRIPT_DIR}/bridge/install_mod.py" >/dev/null || true

if [[ "$*" != *--watch* && "$*" != *--restart* ]] && command -v systemctl >/dev/null 2>&1 && systemctl --user is-active --quiet hoi4-concert-of-powers.service 2>/dev/null; then
    printf "SHOW\n" > /tmp/hoi4_concert_of_powers.cmd
    exit 0
fi

exec python3 "${SCRIPT_DIR}/bridge/concert_bridge.py" --daemon --show "$@"
