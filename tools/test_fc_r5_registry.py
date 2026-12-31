import base64
import hashlib
import unittest
from fc_r5_registry import read_registry, write_registry

PATH = "registry/blocks.json"

def blob(raw):
    return hashlib.sha1(b"blob %d\0" % len(raw) + raw).hexdigest()

class Leader:
    def __init__(self, allowed=True):
        self.allowed = allowed
    def dispatch(self, key, send):
        if not self.allowed:
            raise RuntimeError("fenced")
        return send()

class RegistryTest(unittest.TestCase):
    def setUp(self):
        self.raw = b'{"generation":1}'
        self.writes = 0
    def api(self, method, url, token, body=None):
        if method == "GET":
            return {"sha":blob(self.raw),"content":base64.b64encode(self.raw).decode()}
        if body["sha"] != blob(self.raw):
            raise RuntimeError("CAS conflict")
        self.raw = base64.b64decode(body["content"])
        self.writes += 1
        return {"content":{"sha":blob(self.raw)}}
    def test_roundtrip(self):
        sha, data = read_registry(self.api,"token",PATH)
        data["generation"] += 1
        write_registry(self.api,"token",Leader(),PATH,sha,data)
        self.assertEqual(read_registry(self.api,"token",PATH)[1]["generation"],2)
    def test_stale(self):
        sha, data = read_registry(self.api,"token",PATH)
        with self.assertRaises(RuntimeError):
            write_registry(self.api,"token",Leader(False),PATH,sha,data)
        self.assertEqual(self.writes,0)
    def test_conflict(self):
        sha, data = read_registry(self.api,"token",PATH)
        self.raw = b'{"generation":3}'
        with self.assertRaises(RuntimeError):
            write_registry(self.api,"token",Leader(),PATH,sha,data)
        self.assertEqual(self.writes,0)
    def test_invalid_path(self):
        with self.assertRaises(ValueError):
            read_registry(self.api,"token","other.json")
    def test_bad_blob(self):
        with self.assertRaises(RuntimeError):
            read_registry(lambda *a: {"sha":"bad","content":"e30="},"token",PATH)
    def test_missing_authority(self):
        with self.assertRaises(ValueError):
            write_registry(self.api,"token",None,PATH,"x",{})
if __name__ == "__main__":
    unittest.main()
