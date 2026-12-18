#!/usr/bin/env python3
"""FloppyCert public demo: authenticated encrypted package, no private inputs."""
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import tarfile

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

MAGIC = b"FLCERT01"
VERSION = b"\x01"
PROFILE = b"public-demo-v1"
AAD = MAGIC + VERSION + PROFILE
MAX_FILE = 1024 * 1024
MAX_TOTAL = 4 * 1024 * 1024


def _check_name(name):
    if (not name or "\\" in name or name.startswith("/")
            or any(part in ("", ".", "..") for part in name.split("/"))
            or len(PurePosixPath(name).parts) > 8):
        raise ValueError("unsafe path")
    return name


def archive(files):
    """Deterministic tar of explicitly supplied, non-sensitive bytes."""
    if "manifest.json" in files:
        raise ValueError("reserved name")
    if len(files) > 256:
        raise ValueError("too many files")
    total = 0
    for name, data in files.items():
        _check_name(name)
        if not isinstance(data, bytes) or len(data) > MAX_FILE:
            raise ValueError("invalid file")
        total += len(data)
    if total > MAX_TOTAL:
        raise ValueError("too large")
    manifest = {"format": 1, "files": {
        name: hashlib.sha256(data).hexdigest()
        for name, data in sorted(files.items())
    }}
    entries = dict(files)
    entries["manifest.json"] = json.dumps(manifest, sort_keys=True, separators=(",", ":")).encode()
    output = io.BytesIO()
    with tarfile.open(fileobj=output, mode="w") as tar:
        for name, data in sorted(entries.items()):
            info = tarfile.TarInfo(name)
            info.size = len(data)
            info.mode = 0o600
            info.mtime = 0
            tar.addfile(info, io.BytesIO(data))
    return output.getvalue()


def encrypt(plaintext, key):
    nonce = os.urandom(12)
    return MAGIC + VERSION + nonce + AESGCM(key).encrypt(nonce, plaintext, AAD)


def decrypt(package, key):
    if len(package) < 8 + 1 + 12 + 16 or package[:9] != MAGIC + VERSION:
        raise ValueError("invalid header")
    nonce = package[9:21]
    return AESGCM(key).decrypt(nonce, package[21:], AAD)


def unpack(plaintext, destination):
    """Validate all entries before writing any file; only regular files allowed."""
    entries = {}
    total = 0
    with tarfile.open(fileobj=io.BytesIO(plaintext), mode="r:") as tar:
        for member in tar:
            name = _check_name(member.name)
            if not member.isfile() or name in entries or member.size > MAX_FILE:
                raise ValueError("unsafe entry")
            total += member.size
            if total > MAX_TOTAL or len(entries) >= 257:
                raise ValueError("archive limit")
            entries[name] = tar.extractfile(member).read()
    if "manifest.json" not in entries:
        raise ValueError("manifest missing")
    manifest = json.loads(entries.pop("manifest.json"))
    if (manifest.get("format") != 1 or
            manifest.get("files") != {
                name: hashlib.sha256(data).hexdigest()
                for name, data in sorted(entries.items())
            }):
        raise ValueError("manifest mismatch")
    root = Path(destination)
    if root.is_symlink() or (root.exists() and not root.is_dir()):
        raise ValueError("unsafe destination")
    if root.exists() and any(root.iterdir()):
        raise ValueError("destination must be empty")
    root.mkdir(parents=True, exist_ok=True)
    for name, data in entries.items():
        target = root.joinpath(*PurePosixPath(name).parts)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    return sorted(entries)
