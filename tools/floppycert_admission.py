#!/usr/bin/env python3
"""Fail-closed admission policy for FloppyCert public CI.

This policy does not grant authorization for private input. It deliberately
rejects every profile except the single documented public demo fixture.
"""
import hashlib

PUBLIC_PROFILE = "public-demo-v1"
PUBLIC_FIXTURE = b"FLCERT01-public-evidence-fixture-v1\n"
PUBLIC_SHA256 = hashlib.sha256(PUBLIC_FIXTURE).hexdigest()


def admit(profile, payload, *, private=False, key_material=None):
    if private is not False:
        raise ValueError("private inputs prohibited in public CI")
    if key_material is not None:
        raise ValueError("key material prohibited in public CI")
    if profile != PUBLIC_PROFILE:
        raise ValueError("unsupported public-only profile")
    if type(payload) is not bytes:
        raise ValueError("payload must be exact bytes")
    if len(payload) != len(PUBLIC_FIXTURE):
        raise ValueError("unexpected public fixture size")
    if hashlib.sha256(payload).hexdigest() != PUBLIC_SHA256:
        raise ValueError("unapproved fixture")
    if payload != PUBLIC_FIXTURE:
        raise ValueError("unapproved fixture")
    return True
