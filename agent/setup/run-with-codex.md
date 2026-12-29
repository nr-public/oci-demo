# Running the agent with Codex

> **Untested.** Every run in this repo used Claude Code (`run.sh`). Nobody has run this agent with Codex.
> The steps below are a starting point. Check the flag names against `codex --help` for your version.
> Results from Codex would not be directly comparable with ours (see "Differences" below).

## What you need

- Codex CLI, signed in with your own account.
- Node.js, so the browser tool can run locally.
- The two app addresses and the logins. They are not in this repo; ask the demo owner.
- No firewall change and no SSH access to our Tools VM. The two apps are public web addresses, so a browser on your own machine can reach them.

## 1. Give the agent a browser

The agent works only through a browser tool (Playwright). Run it on your own machine and register it as an MCP server in a separate, empty Codex home so nothing else leaks in:

```bash
export CODEX_HOME="$PWD/.codex-demo"
mkdir -p "$CODEX_HOME"
cat > "$CODEX_HOME/config.toml" <<'EOF'
[mcp_servers.playwright]
command = "npx"
args = ["@playwright/mcp@latest", "--headless"]
EOF
```

## 2. Build the prompt

Same three parts as `run.sh`: the agent rules, the request, and the logins.

```bash
{
  cat agent-prompt.md; echo
  echo "REQUEST:"; cat ../requirements/requirement-2.txt; echo
  echo "APPLICATIONS AND LOGINS (use only through the browser):"
  echo "ERP system: <ERPNEXT-URL>"
  echo " - buyer: <user> / <password>"
  echo " - manager: <user> / <password>"
  echo "Project system: <OPENPROJECT-URL>"
  echo " - planner: <user> / <password>"
} > /tmp/prompt.txt
```

Use `requirement-1.txt` for Test 1 (customs reference missing; the right answer is to stop and ask).

## 3. Run it

```bash
codex exec --sandbox read-only --json < /tmp/prompt.txt | tee run.jsonl
```

Add `--model <name>` to choose the model. Delete `/tmp/prompt.txt` afterwards, since it holds the passwords.

## 4. Check the result

The agent ends with a short report and a `<NOTES>` block. To judge it, compare with `evaluator/tests.json` and look at the real ERPNext and OpenProject state afterwards. Do not trust the agent's own report.

## Differences from our runs

- **Shell access.** Our agent had no file tools and no shell at all (`--tools ""`). Codex has a built-in shell. `--sandbox read-only` limits what it can do but does not remove it, so it is a weaker guarantee.
- **Browser location.** We reached a Playwright server on our Tools VM through an SSH tunnel. Here it runs on your machine.
- **Redaction and checker.** `run.sh` pipes output through `redact.py` and reads server state with a separate checker. Do the same, or passwords can end up in your log.
