"""Local review API. Parse user code without importing or running it."""
import ast
import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from nachik.repair import diff

HOST = "127.0.0.1"
PORT = 8765


def review(source):
    if not isinstance(source, str) or not source.strip() or len(source.encode()) > 16000:
        raise ValueError("Enter up to 16,000 bytes of Python.")
    tree = ast.parse(source)
    if any(isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda, ast.ClassDef))
           for fn in tree.body if isinstance(fn, ast.FunctionDef)
           for item in fn.body for node in ast.walk(item)):
        raise ValueError("Use a standalone function without nested scopes.")
    if len(tree.body) != 1 or not isinstance(tree.body[0], ast.FunctionDef):
        raise ValueError("Paste one standalone Python function.")
    patch = diff("snippet.py", source.rstrip() + "\n", "present")
    return {"patch": patch}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def reply(self, code, data, mime="application/json"):
        body = data if isinstance(data, bytes) else json.dumps(data).encode()
        self.send_response(code)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy", "default-src 'self'; style-src 'unsafe-inline'; frame-ancestors 'none'")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        files = {"/": ("beta/index.html", "text/html; charset=utf-8"),
                 "/app.js": ("beta/app.js", "text/javascript; charset=utf-8"),
                 "/mascot.png": ("assets/nachik-mascot.png", "image/png")}
        if self.path not in files:
            return self.reply(404, {})
        path, mime = files[self.path]
        self.reply(200, (ROOT / path).read_bytes(), mime)

    def do_POST(self):
        host = f"{HOST}:{self.server.server_port}"
        if (self.path != "/api/review" or self.headers.get("Host") != host or
                self.headers.get("Origin", "http://" + host) != "http://" + host or
                self.headers.get_content_type() != "application/json"):
            return self.reply(403, {})
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 64000:
                return self.reply(413, {"error": "Reduce the snippet size."})
            data = json.loads(self.rfile.read(size))
            self.reply(200, review(data["source"]))
        except SyntaxError as exc:
            self.reply(400, {"error": f"Check Python syntax near line {exc.lineno}."})
        except (ValueError, TypeError, KeyError, RecursionError):
            self.reply(400, {"error": "Use one valid standalone function up to 16,000 bytes without nested scopes."})


if __name__ == "__main__":
    print(f"Open http://{HOST}:{PORT}")
    ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()
