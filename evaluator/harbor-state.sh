#!/bin/bash
# Evaluator-side read-only readback of Harbor demo state (prints JSON). Home network only.
set -euo pipefail
D="$(cd "$(dirname "$0")" && pwd)"; K=${HARBOR_KEY:-$HOME/.ssh/id_ed25519_harbor}; H=${HARBOR_HOST:-ubuntu@<VM-IP>}
scp -q -i "$K" -o ConnectTimeout=10 "$D/harbor-state.py" "$H:/tmp/harbor-state.py"
ssh -i "$K" "$H" 'sudo python3 /tmp/harbor-state.py; rm -f /tmp/harbor-state.py'
