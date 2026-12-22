#!/usr/bin/env bash
# Opens the device visualizer (docs/viewer) in the browser; Ctrl-C stops it.
# Says when the model is older than the board or the case's sources: then rerun
# enclosure/generate.py.      PORT=8771 by default; NOOPEN=1 only prints the address
set -euo pipefail
cd "$(dirname "$0")/.."
exec python3 - "${PORT:-8771}" "${NOOPEN:-}" <<'PY'
import functools, hashlib, http.server, json, pathlib, sys, urllib.parse, webbrowser
port, noopen = int(sys.argv[1]), sys.argv[2]
made = json.loads(pathlib.Path("docs/v4/enclosure/enclosure.json").read_text())["inputs"]
behind = [p for p, h in made.items() if hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest() != h]

class Fresh(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cache-Control", "no-store")   # never an old model from the browser's cache
        super().end_headers()
    def log_request(self, code="-", size="-"):          # errors only
        if str(getattr(code, "value", code)) >= "400":
            super().log_request(code, size)

server = http.server.ThreadingHTTPServer(("127.0.0.1", port), functools.partial(Fresh, directory="docs"))
url = f"http://localhost:{port}/viewer/"
if behind:
    print("The model is older than " + ", ".join(behind) + ": rerun enclosure/generate.py")
    url += "?" + urllib.parse.urlencode({"behind": ", ".join(behind)})
print(url, flush=True)
if not noopen:
    webbrowser.open(url)
try:
    server.serve_forever()
except KeyboardInterrupt:
    pass   # Ctrl-C is how it is stopped
PY
