"""Web service: static landing page that reads the catalog through the same load balancer."""
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

SERVICE = os.environ.get("SERVICE_NAME", "web")
VERSION = os.environ.get("APP_VERSION", "dev")

PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>Microservices platform</title></head>
<body><h1>Microservices CI/CD platform</h1>
<p>Web version: {version}</p>
<ul id="items"></ul>
<script>
fetch('/api/catalog').then(function (r) { return r.json(); }).then(function (d) {
  var ul = document.getElementById('items');
  d.items.forEach(function (i) {
    var li = document.createElement('li');
    li.textContent = i.name + ' (' + (i.price_cents / 100).toFixed(2) + ')';
    ul.appendChild(li);
  });
});
</script></body></html>
"""


def route(method, path):
    path = path.split("?", 1)[0]
    if method == "GET" and path == "/health":
        body = json.dumps({"status": "ok", "service": SERVICE, "version": VERSION}).encode()
        return 200, "application/json", body
    if method == "GET" and path == "/":
        return 200, "text/html; charset=utf-8", PAGE.replace("{version}", VERSION).encode()
    return 404, "application/json", b'{"error": "not found"}'


class Handler(BaseHTTPRequestHandler):
    server_version = "svc"
    sys_version = ""

    def do_GET(self):  # noqa: N802
        status, ctype, data = route("GET", self.path)
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy", "default-src 'self'; script-src 'unsafe-inline'")
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, fmt, *args):
        print(json.dumps({"service": SERVICE, "msg": fmt % args}), flush=True)


def make_server(host="127.0.0.1", port=8080):
    return ThreadingHTTPServer((host, port), Handler)


if __name__ == "__main__":
    make_server("0.0.0.0", int(os.environ.get("PORT", "8080"))).serve_forever()  # nosec B104
