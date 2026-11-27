"""Catalog service: read-only product list. Stateless; standard library only."""
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

SERVICE = os.environ.get("SERVICE_NAME", "catalog")
VERSION = os.environ.get("APP_VERSION", "dev")
ITEMS = {
    "p-100": {"id": "p-100", "name": "Notebook", "price_cents": 1200},
    "p-200": {"id": "p-200", "name": "Pen set", "price_cents": 650},
    "p-300": {"id": "p-300", "name": "Desk lamp", "price_cents": 3400},
}


def route(method, path, body=b""):
    """Pure routing function: returns (status, payload dict)."""
    path = path.split("?", 1)[0].rstrip("/") or "/"
    if method == "GET" and path == "/health":
        return 200, {"status": "ok", "service": SERVICE, "version": VERSION}
    if method == "GET" and path == "/api/catalog":
        return 200, {"items": list(ITEMS.values())}
    if method == "GET" and path.startswith("/api/catalog/"):
        item = ITEMS.get(path.rsplit("/", 1)[1])
        return (200, item) if item else (404, {"error": "not found"})
    return 404, {"error": "not found"}


class Handler(BaseHTTPRequestHandler):
    server_version = "svc"
    sys_version = ""

    def _send(self, status, payload):
        data = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):  # noqa: N802
        self._send(*route("GET", self.path))

    def log_message(self, fmt, *args):
        print(json.dumps({"service": SERVICE, "msg": fmt % args}), flush=True)


def make_server(host="127.0.0.1", port=8080):
    return ThreadingHTTPServer((host, port), Handler)


if __name__ == "__main__":
    # Bound to all interfaces on purpose: the container network is private (awsvpc) and the
    # security group allows only the load balancer.
    make_server("0.0.0.0", int(os.environ.get("PORT", "8080"))).serve_forever()  # nosec B104
