import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import app  # noqa: E402


class WebTests(unittest.TestCase):
    def test_health(self):
        status, ctype, body = app.route("GET", "/health")
        self.assertEqual(status, 200)
        self.assertIn(b"ok", body)

    def test_index_has_version_and_fetches_catalog(self):
        status, ctype, body = app.route("GET", "/")
        self.assertEqual(status, 200)
        self.assertTrue(ctype.startswith("text/html"))
        self.assertIn(b"/api/catalog", body)

    def test_unknown(self):
        self.assertEqual(app.route("GET", "/x")[0], 404)
        self.assertEqual(app.route("POST", "/")[0], 404)


if __name__ == "__main__":
    unittest.main()
