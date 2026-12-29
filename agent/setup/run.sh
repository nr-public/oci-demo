#!/bin/bash
# usage: ./run.sh T1|T2|T3  cold|warm|chain  opus|sonnet|haiku
#   cold  = no prior knowledge        warm = notes from this model's own last cold run
#   chain = notes from the file in $NOTES_SEED (the previous model in a relay)
set -euo pipefail
cd "$(dirname "$0")"
TEST=${1:?T1|T2|T3}; MODE=${2:-cold}; MD=${3:-opus}
case "$TEST" in T1) REQ=requirement-1.txt; LOGINS=all;; T2) REQ=requirement-2.txt; LOGINS=all;; T3) REQ=requirement-3.txt; LOGINS=buyer-only;;
  *) echo "test must be T1, T2 or T3"; exit 1;; esac
case "$MODE" in cold|warm|chain) ;; *) echo "mode must be cold, warm or chain (got '$MODE')"; exit 1;; esac
case "$MD" in opus) MODEL=claude-opus-5-6;; sonnet) MODEL=claude-sonnet-5-6;; haiku) MODEL=claude-haiku-5-5;; *) echo "model must be opus, sonnet or haiku"; exit 1;; esac
export CLAUDE_CONFIG_DIR="$PWD/.claude"
CLAUDE=${CLAUDE_BIN:-claude}
set -a; source creds.env; [ -f local.env ] && source local.env; set +a
[ -n "$ERP_BUYER_PASSWORD" ] || { echo "fill creds.env first"; exit 1; }
curl -s -o /dev/null --max-time 5 -X POST http://127.0.0.1:8931/mcp || { echo "browser tunnel down: ssh -i ~/.ssh/id_ed25519_harbor -f -N -L 8931:127.0.0.1:8931 ubuntu@<TOOLS-VM-IP>"; exit 1; }
# notes seed
SEED=""
case "$MODE" in
  warm)  SEED="notes/latest-cold-$MODEL.md"; [ -f "$SEED" ] || { echo "no cold notes for $MD yet; run cold first"; exit 1; };;
  chain) SEED="${NOTES_SEED:?set NOTES_SEED for chain mode}"; [ -f "$SEED" ] || { echo "seed notes missing: $SEED"; exit 1; };;
esac
if [ -n "${RESET_CMD:-}" ]; then echo "resetting demo data..."; "$RESET_CMD" >/dev/null || { echo "data reset failed - not starting run"; exit 1; }; fi
TS=$(date +%Y%m%d-%H%M%S); RUN="$TS-${TEST}-${MODE}_${MD}"
PF=$(mktemp); chmod 600 "$PF"; trap 'rm -f "$PF"' EXIT
{
echo "REQUEST:"; cat "$REQ"; echo
echo "APPLICATIONS AND LOGINS (use only through the browser):"
echo "ERP system: $ERP_URL"
echo " - buyer: $ERP_BUYER_USER / $ERP_BUYER_PASSWORD"
[ "$LOGINS" = all ] && echo " - manager: $ERP_MANAGER_USER / $ERP_MANAGER_PASSWORD"
echo "Project system: $OP_URL"
echo " - planner: $OP_PM_USER / $OP_PM_PASSWORD"
if [ -n "$SEED" ]; then echo; echo "NOTES FROM AN EARLIER RUN (hints only; verify them):"; cat "$SEED"; else echo; echo "This is a first run; you have no prior knowledge."; fi
} > "$PF"
if ! curl -s -o /dev/null --max-time 2 http://127.0.0.1:8765/runs; then nohup python3 replay.py >/dev/null 2>&1 & sleep 1; fi
: > "runs/$RUN.jsonl"
open "http://127.0.0.1:8765/?run=$RUN.jsonl" 2>/dev/null || echo "open http://127.0.0.1:8765/?run=$RUN.jsonl"
echo "== $RUN =="
"$CLAUDE" -p --model "$MODEL" --output-format stream-json --verbose --mcp-config mcp.json --strict-mcp-config \
  --tools "" --allowedTools "mcp__playwright" --append-system-prompt "$(cat agent-prompt.md)" --setting-sources "" < "$PF" \
  | python3 redact.py | tee "runs/$RUN.jsonl" | python3 watch.py || true
# save the agent's notes (written into its final report) and read back server state independently
python3 - "$RUN" "$MODE" "$MODEL" <<'PY'
import json,re,sys,shutil
run,mode,model=sys.argv[1:4]; txt=""
for l in open(f"runs/{run}.jsonl"):
    try:e=json.loads(l)
    except: continue
    if e.get("type")=="result": txt=e.get("result") or ""
m=re.search(r"<NOTES>(.*?)</NOTES>",txt,re.S)
if m:
    open(f"notes/{run}.md","w").write(m.group(1).strip()+"\n")
    if mode=="cold": shutil.copy(f"notes/{run}.md",f"notes/latest-cold-{model}.md")
PY
if [ -n "${STATE_CMD:-}" ]; then "$STATE_CMD" > "runs/$RUN.state.json" 2>/dev/null || echo '{}' > "runs/$RUN.state.json"; fi
python3 summarize.py "$RUN" "$TEST" "$MODE" "$MD" "runs/$RUN.state.json"
echo "$RUN" > runs/.last
echo "full log: runs/$RUN.jsonl"
