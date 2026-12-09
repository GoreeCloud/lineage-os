"""Verify local bytes against a reviewed manifest. Never flashes or extracts."""
import argparse
import hashlib
import json
import pathlib
import re
import stat
import sys

def verify(manifest, directory):
    if manifest.get("schema") != 1 or manifest.get("device") != "dre":
        raise ValueError("unsupported manifest")
    files = manifest["files"]
    if not isinstance(files, list) or not files:
        raise ValueError("empty or invalid manifest")
    seen = set()
    ok = True
    for entry in files:
        name, size, digest = entry["name"], entry["size"], entry["sha256"]
        if (not isinstance(name, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", name)
                or name in seen or type(size) is not int or size <= 0
                or not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest)):
            raise ValueError("invalid manifest entry")
        seen.add(name)
        p = directory / name
        try:
            st = p.lstat()
            if not stat.S_ISREG(st.st_mode) or st.st_size != size:
                raise ValueError("not a regular file or size mismatch")
            h = hashlib.sha256()
            count = 0
            with p.open("rb") as f:
                for block in iter(lambda: f.read(1024 * 1024), b""):
                    count += len(block)
                    if count > size:
                        raise ValueError("file grew")
                    h.update(block)
            if count != size or h.hexdigest() != digest:
                raise ValueError("digest mismatch")
            print("OK", name)
        except (OSError, ValueError) as exc:
            print("FAIL", name, str(exc), file=sys.stderr)
            ok = False
    return ok

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=pathlib.Path)
    parser.add_argument("directory", type=pathlib.Path)
    args = parser.parse_args()
    try:
        return 0 if verify(json.loads(args.manifest.read_text(encoding="utf-8")), args.directory) else 1
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        print("Invalid input:", exc, file=sys.stderr)
        return 2

if __name__ == "__main__":
    sys.exit(main())
