import contextlib
import hashlib
import io
import pathlib
import tempfile
import unittest
from tools.verify import verify

class VerifyTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.directory = pathlib.Path(self.tmp.name)
        self.data = b"synthetic payload"
        self.file = self.directory / "sample.zip"
        self.file.write_bytes(self.data)
        self.manifest = {"schema":1, "device":"dre", "files":[{
            "name":"sample.zip", "size":len(self.data),
            "sha256":hashlib.sha256(self.data).hexdigest()}]}

    def check(self):
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            return verify(self.manifest, self.directory)

    def test_exact(self):
        self.assertTrue(self.check())

    def test_tampered_same_size(self):
        self.file.write_bytes(b"x" * len(self.data))
        self.assertFalse(self.check())

    def test_missing(self):
        self.file.unlink()
        self.assertFalse(self.check())

    def test_traversal(self):
        self.manifest["files"][0]["name"] = "../sample.zip"
        with self.assertRaises(ValueError):
            self.check()

    def test_duplicate(self):
        self.manifest["files"] *= 2
        with self.assertRaises(ValueError):
            self.check()

    def test_symlink(self):
        self.file.unlink()
        (self.directory / "target").write_bytes(self.data)
        self.file.symlink_to("target")
        self.assertFalse(self.check())

if __name__ == "__main__":
    unittest.main()
