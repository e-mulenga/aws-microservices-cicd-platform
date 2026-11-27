import json
import pathlib
import sys
import threading
import unittest
import urllib.request

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import app  # noqa: E402


class OrderTests(unittest.TestCase):
    def setUp(self):
        app.ORDERS.clear()

    def test_create_and_read(self):
        status, order = app.route("POST", "/api/orders", b'{"item_id": "p-100", "quantity": 2}')
        self.assertEqual(status, 201)
        status, same = app.route("GET", f"/api/orders/{order['id']}")
        self.assertEqual((status, same["quantity"]), (200, 2))

    def test_validation(self):
        cases = [b"not json", b'{"item_id": "nope", "quantity": 1}', b'{"item_id": "p-100", "quantity": 0}',
                 b'{"item_id": "p-100", "quantity": 101}', b'{"item_id": "p-100", "quantity": true}',
                 b'{"item_id": "p-100", "quantity": "2"}']
        expected = [400, 422, 422, 422, 422, 422]
        for body, code in zip(cases, expected):
            self.assertEqual(app.route("POST", "/api/orders", body)[0], code, body)

    def test_store_is_bounded(self):
        for i in range(app.MAX_ORDERS):
            app.ORDERS[str(i)] = {}
        self.assertEqual(app.route("POST", "/api/orders", b'{"item_id": "p-100", "quantity": 1}')[0], 429)

    def test_not_found(self):
        self.assertEqual(app.route("GET", "/api/orders/missing")[0], 404)
        self.assertEqual(app.route("GET", "/health")[0], 200)


class ServerTest(unittest.TestCase):
    def test_post_over_http(self):
        srv = app.make_server("127.0.0.1", 0)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        try:
            url = f"http://127.0.0.1:{srv.server_address[1]}/api/orders"
            req = urllib.request.Request(url, data=b'{"item_id": "p-200", "quantity": 3}', method="POST",
                                         headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=3) as resp:  # nosec B310
                self.assertEqual(resp.status, 201)
                self.assertEqual(json.load(resp)["status"], "created")
        finally:
            srv.shutdown()
            srv.server_close()


if __name__ == "__main__":
    unittest.main()
