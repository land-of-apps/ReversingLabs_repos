"""An in-process fake A1000 appliance for the scenario tests.

It is a real HTTP server on 127.0.0.1, so the SDK's requests go over the
network stack and AppMap records them. It answers the few endpoints the
scenario tests use, and has switches for the ways a real appliance misbehaves.

Switches (attributes on the server):
  fail_page_2    answer 503 for the second page of YARA repositories
  next_base      host to put in the "next" link (default: this server)
  silent         accept the connection and never answer
"""
import json
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

REPOS_PAGE_1 = [{"id": 1, "name": "repo-a"}, {"id": 2, "name": "repo-b"}, {"id": 3, "name": "repo-c"}]
REPOS_PAGE_2 = [{"id": 4, "name": "repo-d"}, {"id": 5, "name": "repo-e"}]


class _Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):  # keep test output quiet
        pass

    def _send(self, status, body):
        data = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _record(self):
        self.server.requests.append({
            "method": self.command,
            "path": self.path,
            "authorization": self.headers.get("Authorization"),
        })

    def do_GET(self):
        self._record()
        if self.server.silent:
            time.sleep(30)
            return
        url = urlparse(self.path)
        if url.path == "/api/yara/repositories/":
            page = parse_qs(url.query).get("page", ["1"])[0]
            if page in ("1", None):
                base = self.server.next_base or self.server.base_url
                self._send(200, {"count": 5, "next": f"{base}/api/yara/repositories/?page=2",
                                 "results": REPOS_PAGE_1})
            elif self.server.fail_page_2:
                self._send(503, {"detail": "Service temporarily unavailable"})
            else:
                self._send(200, {"count": 5, "next": None, "results": REPOS_PAGE_2})
            return
        self._send(404, {"detail": "not found"})

    def do_POST(self):
        self._record()
        if self.server.silent:
            time.sleep(30)
            return
        if self.path == "/api-token-auth/":
            self._send(200, {"token": "fake-a1000-token"})
            return
        self._send(404, {"detail": "not found"})


class FakeA1000:
    def __init__(self):
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
        self.server.daemon_threads = True
        self.server.requests = []
        self.server.fail_page_2 = False
        self.server.next_base = None
        self.server.silent = False
        self.server.base_url = f"http://127.0.0.1:{self.server.server_port}"
        self._thread = threading.Thread(target=self.server.serve_forever, daemon=True)

    @property
    def url(self):
        return self.server.base_url

    @property
    def requests(self):
        return self.server.requests

    def __getattr__(self, name):
        return getattr(self.server, name)

    def set(self, **switches):
        for k, v in switches.items():
            setattr(self.server, k, v)

    def __enter__(self):
        self._thread.start()
        return self

    def __exit__(self, *exc):
        self.server.shutdown()
        self.server.server_close()
