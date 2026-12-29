#!/usr/bin/env python3
"""Local replay/live viewer for agent run logs. Serves replay.html and tails runs/*.jsonl. 127.0.0.1 only."""
import http.server, json, os, re, sys
ROOT = os.path.dirname(os.path.abspath(__file__))
RUNS = os.path.join(ROOT, "runs")
PORT = int(os.environ.get("REPLAY_PORT", "8765"))
NAME = re.compile(r"^[A-Za-z0-9._-]+\.jsonl$")

class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def send(self, code, body, ctype="text/plain; charset=utf-8", extra=None):
        b = body if isinstance(body, bytes) else body.encode()
        self.send_response(code); self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(b))); self.send_header("Cache-Control", "no-store")
        for k, v in (extra or {}).items(): self.send_header(k, v)
        self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        from urllib.parse import urlparse, parse_qs
        u = urlparse(self.path); q = parse_qs(u.query)
        if u.path == "/":
            return self.send(200, open(os.path.join(ROOT, "replay.html"), "rb").read(), "text/html; charset=utf-8")
        if u.path == "/runs":
            fs = sorted([f for f in os.listdir(RUNS) if NAME.match(f)], reverse=True)
            return self.send(200, json.dumps(fs), "application/json")
        if u.path == "/log":
            n = (q.get("run") or [""])[0]; off = int((q.get("offset") or ["0"])[0])
            if not NAME.match(n): return self.send(400, "bad run")
            p = os.path.join(RUNS, n)
            if not os.path.exists(p): return self.send(404, "no such run")
            with open(p, "rb") as f:
                f.seek(off); data = f.read()
            cut = data.rfind(b"\n") + 1          # only complete lines
            return self.send(200, data[:cut], "text/plain; charset=utf-8", {"X-Next-Offset": str(off + cut)})
        self.send(404, "not found")

if __name__ == "__main__":
    http.server.ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
