#!/usr/bin/env python3
"""Live notes server. Stdlib only. Serves site/ plus whatever is in brain/.

    python3 site/server.py [--port 8765]

- Drop any file into brain/ (or drag it onto the page) and it appears within ~1s.
- Binds to 127.0.0.1 only. Serves only the content roots, never dotfiles. Job machinery lives in jobs/, outside the served roots.
- Uploads (drag and drop) go to desk/inbox/ and never overwrite.
"""
import argparse, json, mimetypes, re, threading, time, urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import scan
import todos

SITE = scan.SITE
ROOT = scan.ROOT
STATIC = {"/": "index.html", "/index.html": "index.html", "/app.js": "app.js", "/style.css": "style.css", "/favicon.svg": "favicon.svg", "/favicon.ico": "favicon.svg",
          "/vendor/marked.min.js": "vendor/marked.min.js"}
MAX_UPLOAD = 50 * 1024 * 1024


class H(BaseHTTPRequestHandler):
    server_version = "brain-site"

    def log_message(self, *a):
        pass

    def _send(self, code, body, ctype, extra=None):
        if isinstance(body, str):
            body = body.encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def _host_ok(self):
        host = (self.headers.get("Host") or "").split(":")[0]
        return host in ("127.0.0.1", "localhost")

    def do_GET(self):
        if not self._host_ok():  # blocks DNS-rebinding
            return self._send(403, "bad host", "text/plain")
        u = urllib.parse.urlparse(self.path)
        path = urllib.parse.unquote(u.path)
        if path in STATIC:
            f = SITE / STATIC[path]
            return self._send(200, f.read_bytes(), mimetypes.guess_type(f.name)[0] or "text/plain")
        if path in ("/data.js", "/api/data"):
            data = json.dumps(scan.scan(), ensure_ascii=False)
            if path == "/data.js":
                return self._send(200, "window.SITE_DATA = " + data + ";", "application/javascript; charset=utf-8")
            return self._send(200, data, "application/json; charset=utf-8")
        if path == "/api/graph":
            g = ROOT / scan.GRAPH_FILE
            return self._send(200, g.read_bytes() if g.exists() else b'{"nodes":{}}', "application/json; charset=utf-8")
        if path == "/api/events":
            return self._events()
        if path.startswith("/file/"):
            return self._file(path[6:])
        self._send(404, "not found", "text/plain")

    def _file(self, rel):
        if not scan.allowed(rel):
            return self._send(404, "not found", "text/plain")
        f = (ROOT / rel).resolve()
        if ROOT not in f.parents or not f.is_file():
            return self._send(404, "not found", "text/plain")
        ctype = mimetypes.guess_type(f.name)[0] or "application/octet-stream"
        if f.suffix.lower() in scan.TEXT_EXT:
            ctype = "text/plain; charset=utf-8"
        # html/svg are user content: sandbox them so scripts cannot reach this origin
        extra = {"Content-Security-Policy": "sandbox", "X-Content-Type-Options": "nosniff"}
        self._send(200, f.read_bytes(), ctype, extra)

    def _events(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        last = scan.fingerprint()
        try:
            self.wfile.write(b"retry: 1500\n\n")
            self.wfile.flush()
            beat = 0
            while True:
                time.sleep(1)
                cur = scan.fingerprint()
                beat += 1
                if cur != last:
                    last = cur
                    self.wfile.write(b"data: changed\n\n")
                    self.wfile.flush()
                    beat = 0
                elif beat >= 15:
                    self.wfile.write(b": ping\n\n")
                    self.wfile.flush()
                    beat = 0
        except (BrokenPipeError, ConnectionResetError, OSError):
            return

    def do_POST(self):
        if not self._host_ok():
            return self._send(403, "bad host", "text/plain")
        u = urllib.parse.urlparse(self.path)
        if u.path == "/api/todos":
            return self._todos()
        if u.path != "/api/upload" or self.headers.get("X-Requested-With") != "brain-site":
            return self._send(403, "forbidden", "text/plain")
        n = int(self.headers.get("Content-Length") or 0)
        if n <= 0 or n > MAX_UPLOAD:
            return self._send(413, "bad size", "text/plain")
        name = urllib.parse.parse_qs(u.query).get("name", ["upload"])[0]
        name = re.sub(r"[^\w.\- ]", "_", Path(name).name).strip(". ") or "upload"
        dest_dir = ROOT / "desk" / "inbox"
        dest_dir.mkdir(parents=True, exist_ok=True)
        dest = dest_dir / name
        i = 1
        while dest.exists():
            dest = dest_dir / f"{Path(name).stem}-{i}{Path(name).suffix}"
            i += 1
        dest.write_bytes(self.rfile.read(n))
        rel = dest.relative_to(ROOT).as_posix()
        self._send(200, json.dumps({"saved": rel}), "application/json")


def _todos(self):
    if self.headers.get("X-Requested-With") != "brain-site":
        return self._send(403, "forbidden", "text/plain")
    n = int(self.headers.get("Content-Length") or 0)
    if n <= 0 or n > 100_000:
        return self._send(413, "bad size", "text/plain")
    try:
        b = json.loads(self.rfile.read(n))
        op = b.get("op")
        if op == "add":
            t = todos.add(b.get("text"), b.get("day"), b.get("list") or "inbox", b.get("refs"), b.get("source"), b.get("notes", ""), bucket=b.get("bucket") or "work", parent=b.get("parent"))
        elif op == "update":
            t = todos.update(b["id"], **b.get("fields", {}))
        elif op == "reorder":
            t = todos.reorder(b.get("ids") or [])
        elif op == "approve":
            t = todos.approve(b["id"])
        elif op == "dismiss":
            todos.dismiss(b["id"]); t = {"dismissed": b["id"]}
        elif op == "delete":
            todos.delete(b["id"]); t = {"deleted": b["id"]}
        else:
            return self._send(400, "bad op", "text/plain")
    except KeyError:
        return self._send(404, "no such todo", "text/plain")
    except (ValueError, json.JSONDecodeError) as e:
        return self._send(400, str(e), "text/plain")
    self._send(200, json.dumps(t), "application/json")


H._todos = _todos


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8765)
    a = ap.parse_args()
    srv = ThreadingHTTPServer(("127.0.0.1", a.port), H)
    srv.daemon_threads = True
    print(f"brain site: http://localhost:{a.port}  (content: {', '.join(scan.CONTENT_DIRS + scan.CONTENT_FILES)})", flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
