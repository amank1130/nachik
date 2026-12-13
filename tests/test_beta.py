import json
from http.client import HTTPConnection
from threading import Thread
import unittest
from beta.server import Handler, HOST, ThreadingHTTPServer, review


class BetaTests(unittest.TestCase):
    def test_example_and_no_match(self):
        self.assertIn("out is not None", review("def f(out=None): return out or []")["patch"])
        self.assertFalse(review("def f(out): return out or []")["patch"])

    def test_never_execute(self):
        self.assertEqual(review("def f(a=1/0): raise RuntimeError()")["patch"], "")
        with self.assertRaises(ValueError):
            review("print(1)")

    def test_http_boundary(self):
        with ThreadingHTTPServer((HOST, 0), Handler) as server:
            t = Thread(target=server.serve_forever, daemon=True)
            t.start()
            try:
                for path, status in [("/", 200), ("/app.js", 200), ("/mascot.png", 200),
                                     ("/../README.md", 404), ("/.git/config", 404)]:
                    c = HTTPConnection(HOST, server.server_port, timeout=4)
                    c.request("GET", path)
                    response = c.getresponse()
                    self.assertEqual(response.status, status)
                    response.read()
                    c.close()
                for origin, expected in [("https://example.org", 403),
                                         (f"http://{HOST}:{server.server_port}", 200)]:
                    c = HTTPConnection(HOST, server.server_port, timeout=4)
                    c.request("POST", "/api/review", json.dumps({"source":"def f(a=None): return a or 2"}),
                              {"Content-Type":"application/json","Origin":origin})
                    response = c.getresponse()
                    self.assertEqual(response.status, expected)
                    response.read()
                    c.close()
            finally:
                server.shutdown()
                t.join()
