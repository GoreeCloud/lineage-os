import copy
import datetime
import json
import pathlib
import unittest
from tools.upstream import candidate, identity

ROOT=pathlib.Path(__file__).resolve().parents[1]

class UpstreamTests(unittest.TestCase):
    def setUp(self):
        self.pin=json.loads((ROOT/"packages.json").read_text())
        files=[]
        for f in self.pin["files"]:
            if f["role"]=="optional-gapps":
                self.gapps={"tag_name":f["name"][:-4],"assets":[{"name":f["name"],"size":f["size"],"digest":"sha256:"+f["sha256"],"browser_download_url":f["url"]}]}
            else:
                files.append({"filename":f["name"],"size":f["size"],"sha256":f["sha256"],"url":f["url"],"os_sdk_level":37})
        self.builds=[{"date":self.pin["build_date"],"datetime":int(datetime.datetime.fromisoformat(self.pin["build_date"]).replace(tzinfo=datetime.timezone.utc).timestamp()),"version":"24.0","files":files}]

    def test_exact(self):
        self.assertEqual(identity(self.pin),identity(candidate(self.builds,self.gapps)))

    def test_gapps_changed(self):
        self.gapps["assets"][0]["digest"]="sha256:"+"0"*64
        self.assertNotEqual(identity(self.pin),identity(candidate(self.builds,self.gapps)))

    def test_major_change(self):
        self.builds[0]["version"]="25.0"
        with self.assertRaises(ValueError):
            candidate(self.builds,self.gapps)

    def test_missing_boot_stack(self):
        self.builds[0]["files"].pop()
        with self.assertRaises(ValueError):
            candidate(self.builds,self.gapps)

    def test_wrong_sdk(self):
        self.builds[0]["files"][0]["os_sdk_level"]=36
        with self.assertRaises(ValueError):
            candidate(self.builds,self.gapps)
