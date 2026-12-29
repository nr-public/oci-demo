#!/bin/bash
# Evaluator-side reset of Harbor demo data (deletes Procurement Delivery Reviews, clears WP76 revised-availability date).
# Needs SSH to the Harbor VM, which only allows the owner's home IP. Never put this in the agent's folder.
set -euo pipefail
D="$(cd "$(dirname "$0")" && pwd)"
K=${HARBOR_KEY:-$HOME/.ssh/id_ed25519_harbor}; H=${HARBOR_HOST:-ubuntu@<VM-IP>}
scp -q -i "$K" -o ConnectTimeout=10 -o StrictHostKeyChecking=accept-new "$D/harbor-reset-data.py" "$H:/tmp/harbor-reset-data.py" \
  || { echo "reset: cannot reach Harbor VM (are you on the home network?)"; exit 1; }
ssh -i "$K" "$H" 'sudo python3 /tmp/harbor-reset-data.py; rm -f /tmp/harbor-reset-data.py'
