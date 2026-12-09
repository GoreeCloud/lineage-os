import contextlib
import hashlib
import io
import pathlib
import tempfile
import unittest
from tools.fetch import fetch

class Response(io.BytesIO):
    def geturl(self):
        return "https://mirrorbits.lineageos.org/sample.zip"

class Opener:
    def __init__(self, payload):
        self.payload = payload
    def open(self, url, timeout):
        return Response(self.payload)

class FetchTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.directory = pathlib.Path(tmp.name)
        self.payload = b"synthetic payload"
        self.entry = {"name": "sample.zip", "size": len(self.payload),
                      "sha256": hashlib.sha256(self.payload).hexdigest(),
                      "url": "https://mirrorbits.lineageos.org/sample.zip"}

    def test_verified(self):
        with contextlib.redirect_stdout(io.StringIO()):
            fetch(self.entry, self.directory, Opener(self.payload))
        self.assertEqual((self.directory / "sample.zip").read_bytes(), self.payload)

    def test_bad_digest_no_output(self):
        with self.assertRaises(ValueError):
            fetch(self.entry, self.directory, Opener(b"x" * len(self.payload)))
        self.assertEqual(list(self.directory.iterdir()), [])

    def test_existing_preserved(self):
        path = self.directory / "sample.zip"
        path.write_bytes(b"existing")
        with self.assertRaises(FileExistsError):
            fetch(self.entry, self.directory, Opener(self.payload))
        self.assertEqual(path.read_bytes(), b"existing")

    def test_oversize_no_output(self):
        with self.assertRaises(ValueError):
            fetch(self.entry, self.directory, Opener(self.payload + b"x"))
        self.assertEqual(list(self.directory.iterdir()), [])
