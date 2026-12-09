"""Read public publisher metadata; emit a candidate, never promote or flash."""
import datetime
import json
import pathlib
import re
import sys
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
ROM_API = "https://download.lineageos.org/api/v2/devices/dre/builds"
GAPPS_API = "https://api.github.com/repos/MindTheGapps/17.0.0-arm64/releases/latest"
ROLES = {"boot.img":"recovery-boot","dtbo.img":"boot-stack","vbmeta.img":"boot-stack",
         "vendor_boot.img":"boot-stack","super_empty.img":"reference-only-not-install-step",
         "build-manifest.xml":"source-provenance"}

def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent":"GoreeCloud-Lineage-Metadata/1"}), timeout=30) as r:
        if not r.geturl().startswith("https://"):
            raise ValueError("unexpected transport")
        data = r.read(4 * 1024 * 1024 + 1)
        if len(data) > 4 * 1024 * 1024:
            raise ValueError("metadata too large")
        return json.loads(data)

def entry(name, size, digest, url, role):
    if (not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", name)
            or type(size) is not int or size <= 0
            or not re.fullmatch(r"[0-9a-f]{64}", digest)):
        raise ValueError("invalid package metadata")
    return dict(name=name,size=size,sha256=digest,url=url,role=role)

def candidate(builds, gapps):
    if not builds:
        raise ValueError("no upstream builds")
    build = max(builds, key=lambda b: (b["date"], b["datetime"]))
    date = datetime.date.fromisoformat(build["date"])
    if build["version"] != "24.0":
        raise ValueError("new or unexpected LineageOS version: manual Android/GApps mapping review required")
    stamp = date.strftime("%Y%m%d")
    rom = f"lineage-24.0-{stamp}-nightly-dre-signed.zip"
    roles = {**ROLES,rom:"rom"}
    files = []
    for f in build["files"]:
        name = f["filename"]
        if name not in roles:
            continue
        url = f"https://mirrorbits.lineageos.org/full/dre/{stamp}/{name}"
        if f["url"] != url or (name == rom and f["os_sdk_level"] != 37):
            raise ValueError("unexpected ROM URL or Android SDK")
        files.append(entry(name,f["size"],f["sha256"],url,roles[name]))
    if sorted(f["name"] for f in files) != sorted(roles):
        raise ValueError("incomplete or duplicate boot stack")
    tag = gapps["tag_name"]
    if gapps.get("draft") or gapps.get("prerelease") or not re.fullmatch(r"MindTheGapps-17\.0\.0-arm64-\d{8}_\d{6}", tag):
        raise ValueError("unexpected GApps release")
    name = tag + ".zip"
    assets = [a for a in gapps["assets"] if a["name"] == name]
    if len(assets) != 1:
        raise ValueError("missing or duplicate GApps ZIP")
    a = assets[0]
    url = f"https://github.com/MindTheGapps/17.0.0-arm64/releases/download/{tag}/{name}"
    if a["browser_download_url"] != url or not a["digest"].startswith("sha256:"):
        raise ValueError("unexpected GApps source or digest")
    files.append(entry(name,a["size"],a["digest"][7:],url,"optional-gapps"))
    return dict(schema=1,device="dre",model="DE2117",architecture="arm64",lineage="24.0",android=17,
                build_date=str(date),metadata_observed=str(datetime.datetime.now(datetime.timezone.utc).date()),
                status="candidate metadata only; NOT qualified to flash",sources=[ROM_API,"https://github.com/MindTheGapps/17.0.0-arm64/releases/tag/"+tag],files=files)

def identity(m):
    return (tuple(m[k] for k in ("schema","device","model","architecture","lineage","android","build_date")),
            sorted((f["name"],f["size"],f["sha256"],f["url"],f["role"]) for f in m["files"]))

def main():
    try:
        pinned = json.loads((ROOT/"packages.json").read_text())
        new = candidate(get(ROM_API),get(GAPPS_API))
        if identity(pinned) == identity(new):
            print("Pinned upstream package identities are current; not device-qualified.")
            return 0
        print("Candidate differs; review all hashes, signatures and compatibility before promotion.")
        print(json.dumps(new,indent=2))
        return 3
    except (OSError,ValueError,KeyError,TypeError) as e:
        print("Upstream observation failed; retain existing pins and review publisher state.",file=sys.stderr)
        print(type(e).__name__,file=sys.stderr)
        return 2

if __name__ == "__main__":
    sys.exit(main())
