"""Orders service: create and read orders. In-memory store (stateless demo, bounded)."""
import json
import os
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

SERVICE = os.environ.get("SERVICE_NAME", "orders")
VERSION = os.environ.get("APP_VERSION", "dev")
KNOWN_ITEMS = {"p-100", "p-200", "p-300"}
MAX_ORDERS = 1000
MAX_BODY = 4096
ORDERS = {}


def create_order(body):
    try:
        doc = json.loads(body or b"{}")
    except ValueError:
        return 400, {"error": "invalid json"}
    item_id, qty = doc.get("item_id"), doc.get("quantity")
    if item_id not in KNOWN_ITEMS:
        return 422, {"error": "unknown item_id"}
    if not isinstance(qty, int) or isinstance(qty, bool) or not 1 <= qty <= 100:
        return 422, {"error": "quantity must be an integer from 1 to 100"}
    if len(ORDERS) >= MAX_ORDERS:
        return 429, {"error": "order store full"}
    order = {"id": str(uuid.uuid4()), "item_id": item_id, "quantity": qty, "status": "created"}
    ORDERS[order["id"]] = order
    return 201, order


def route(method, path, body=b""):
    path = path.split("?", 1)[0].rstrip("/") or "/"
    if method == "GET" and path == "/health":
        return 200, {"status": "ok", "service": SERVICE, "version": VERSION}
    if method == "POST" and path == "/api/orders":
        return create_order(body)
    if method == "GET" and path.startswith("/api/orders/"):
        order = ORDERS.get(path.rsplit("/", 1)[1])
        return (200, order) if order else (404, {"error": "not found"})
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

    def do_POST(self):  # noqa: N802
        length = int(self.headers.get("Content-Length") or 0)
        if length > MAX_BODY:
            self._send(413, {"error": "body too large"})
            return
        self._send(*route("POST", self.path, self.rfile.read(length)))

    def log_message(self, fmt, *args):
        print(json.dumps({"service": SERVICE, "msg": fmt % args}), flush=True)


def make_server(host="127.0.0.1", port=8080):
    return ThreadingHTTPServer((host, port), Handler)


if __name__ == "__main__":
    make_server("0.0.0.0", int(os.environ.get("PORT", "8080"))).serve_forever()  # nosec B104
