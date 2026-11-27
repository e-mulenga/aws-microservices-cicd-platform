import json
import pathlib
import sys
import threading
import unittest
import urllib.request

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import app  # noqa: E402


class RouteTests(unittest.TestCase):
    def test_health(self):
        status, body = app.route("GET", "/health")
        self.assertEqual(status, 200)
        self.assertEqual(body["status"], "ok")

    def test_list_and_get(self):
        status, body = app.route("GET", "/api/catalog")
        self.assertEqual(status, 200)
        self.assertEqual(len(body["items"]), 3)
        status, item = app.route("GET", "/api/catalog/p-100")
        self.assertEqual((status, item["name"]), (200, "Notebook"))

    def test_unknown_item_and_method(self):
        self.assertEqual(app.route("GET", "/api/catalog/zzz")[0], 404)
        self.assertEqual(app.route("POST", "/api/catalog")[0], 404)

    def test_query_string_and_trailing_slash(self):
        self.assertEqual(app.route("GET", "/api/catalog/?a=1")[0], 200)


class ServerTest(unittest.TestCase):
    def test_http_roundtrip(self):
        srv = app.make_server("127.0.0.1", 0)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        try:
            url = f"http://127.0.0.1:{srv.server_address[1]}/health"
            with urllib.request.urlopen(url, timeout=3) as resp:  # nosec B310
                self.assertEqual(resp.status, 200)
                self.assertEqual(json.load(resp)["service"], "catalog")
        finally:
            srv.shutdown()
            srv.server_close()


if __name__ == "__main__":
    unittest.main()
