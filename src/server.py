
import json
import sys
import threading
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlsplit, parse_qs

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

import aggregate

# server.py lives in src/, but public/ is its sibling (../public), not inside it.
PUBLIC = ROOT.parent / "public"
PORT = 8000

_build_lock = threading.Lock()


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(PUBLIC), **kwargs)

    def do_GET(self):
        route = urlsplit(self.path)
        if route.path == "/api/feed":
            self._serve_feed(parse_qs(route.query))
            return
        super().do_GET()       

    def _serve_feed(self, query):
        refresh = query.get("refresh", ["0"])[0] == "1"
        try:
            payload = None if refresh else aggregate.load()
            if payload is None:                    
                with _build_lock:
                    payload = aggregate.load() if not refresh else None
                    if payload is None:
                        payload = aggregate.build_and_save()
            self._send_json(200, payload)
        except Exception as err:
            self._send_json(500, {"error": str(err)})

    def _send_json(self, status, obj):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass          # keep the console quiet


if __name__ == "__main__":
    if aggregate.load() is None:
        print("No feed.json yet — building it (first run crawls every feed, ~1 min)…")
        aggregate.build_and_save()

    httpd = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    print(f"AstroGround -> http://127.0.0.1:{PORT}   (Ctrl+C to stop)")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nstopped.")