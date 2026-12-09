"""Fetch pinned upstream files into an existing private directory; never flash."""
import argparse
import hashlib
import json
import os
import pathlib
import re
import shutil
import sys
import tempfile
import urllib.parse
import urllib.request

MANIFEST = pathlib.Path(__file__).resolve().parents[1] / "packages.json"

class HTTPSOnly(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if urllib.parse.urlsplit(newurl).scheme != "https":
            raise ValueError("refusing non-HTTPS redirect")
        return super().redirect_request(req, fp, code, msg, headers, newurl)

def fetch(entry, directory, opener):
    name, size, digest, url = (entry[k] for k in ("name", "size", "sha256", "url"))
    parsed = urllib.parse.urlsplit(url)
    if (not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", name)
            or type(size) is not int or size <= 0
            or not re.fullmatch(r"[0-9a-f]{64}", digest)
            or parsed.scheme != "https"
            or parsed.netloc not in {"mirrorbits.lineageos.org", "github.com"}
            or parsed.path.rsplit("/", 1)[-1] != name):
        raise ValueError("invalid pinned entry")
    target = directory / name
    if os.path.lexists(target):
        raise FileExistsError("destination exists: " + name)
    if shutil.disk_usage(directory).free < size + 100 * 1024 * 1024:
        raise OSError("insufficient free space")
    fd, temporary = tempfile.mkstemp(prefix=".download-", dir=directory)
    try:
        count = 0
        h = hashlib.sha256()
        with os.fdopen(fd, "wb") as out, opener.open(url, timeout=30) as response:
            if urllib.parse.urlsplit(response.geturl()).scheme != "https":
                raise ValueError("non-HTTPS response")
            while True:
                block = response.read(1024 * 1024)
                if not block:
                    break
                count += len(block)
                if count > size:
                    raise ValueError("publisher length exceeded")
                h.update(block)
                out.write(block)
            if count != size or h.hexdigest() != digest:
                raise ValueError("publisher size or SHA-256 mismatch")
            out.flush()
            os.fsync(out.fileno())
        os.link(temporary, target)
        print("Verified and saved:", name)
    finally:
        os.unlink(temporary)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=pathlib.Path)
    parser.add_argument("--apply", action="store_true", help="perform network downloads")
    parser.add_argument("--with-gapps", action="store_true", help="include optional proprietary GApps")
    parser.add_argument("--file", action="append", help="select exact manifest filename(s)")
    args = parser.parse_args()
    try:
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        if manifest.get("device") != "dre" or manifest.get("schema") != 1:
            raise ValueError("unexpected device or manifest schema")
        entries = [e for e in manifest["files"]
                   if args.with_gapps or e["role"] != "optional-gapps"]
        if args.file:
            entries = [e for e in entries if e["name"] in args.file]
            if set(args.file) != {e["name"] for e in entries}:
                raise ValueError("unknown or excluded file")
        if not entries:
            raise ValueError("no selected files")
        for e in entries:
            print("Selected:", e["name"], e["size"], "bytes")
        if not args.apply:
            print("Preview only; no files or network requests made.")
            return 0
        if not args.directory.is_dir() or args.directory.is_symlink():
            raise ValueError("use an existing trusted private directory")
        opener = urllib.request.build_opener(HTTPSOnly())
        for entry in entries:
            fetch(entry, args.directory, opener)
        return 0
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print("Stopped:", exc, file=sys.stderr)
        return 1

if __name__ == "__main__":
    sys.exit(main())
