import configparser
import json
import shutil
import sqlite3
import tempfile
from pathlib import Path

PROFILE_ROOTS = (
    Path.home() / ".config/mozilla/firefox",
    Path.home() / ".mozilla/firefox",
)


def default_profile():
    for root in PROFILE_ROOTS:
        ini = root / "profiles.ini"
        if not ini.exists():
            continue
        parser = configparser.ConfigParser()
        parser.read(ini)
        for section in parser.sections():
            if section.startswith("Install") and "Default" in parser[section]:
                return root / parser[section]["Default"]
        for section in parser.sections():
            if parser[section].get("Default") == "1":
                return root / parser[section]["Path"]
    return None


def read(domain):
    profile = default_profile()
    if profile is None:
        return {}
    cookies = stored_cookies(profile, domain)
    cookies.update(session_cookies(profile, domain))
    return cookies


def stored_cookies(profile, domain):
    with tempfile.TemporaryDirectory() as tmp:
        for suffix in ("", "-wal", "-shm"):
            source = profile / f"cookies.sqlite{suffix}"
            if source.exists():
                shutil.copy(source, Path(tmp) / f"cookies.sqlite{suffix}")
        db = sqlite3.connect(Path(tmp) / "cookies.sqlite")
        rows = db.execute(
            "select name, value from moz_cookies where host = ? or host = ?",
            (domain, f".{domain}"),
        ).fetchall()
        db.close()
    return dict(rows)


def session_cookies(profile, domain):
    store = profile / "sessionstore-backups/recovery.jsonlz4"
    if not store.exists():
        return {}
    state = json.loads(decompress_mozlz4(store.read_bytes()))
    return {
        c["name"]: c["value"]
        for c in state.get("cookies", [])
        if c.get("host") in (domain, f".{domain}")
    }


def decompress_mozlz4(data):
    assert data[:8] == b"mozLz40\0"
    size = int.from_bytes(data[8:12], "little")
    return lz4_block_decompress(data[12:], size)


def lz4_block_decompress(src, size):
    out = bytearray()
    i = 0
    while i < len(src):
        token = src[i]
        i += 1
        literal_len = token >> 4
        if literal_len == 15:
            while src[i] == 255:
                literal_len += 255
                i += 1
            literal_len += src[i]
            i += 1
        out += src[i:i + literal_len]
        i += literal_len
        if i >= len(src):
            break
        offset = int.from_bytes(src[i:i + 2], "little")
        i += 2
        match_len = (token & 15) + 4
        if match_len == 19:
            while src[i] == 255:
                match_len += 255
                i += 1
            match_len += src[i]
            i += 1
        start = len(out) - offset
        for k in range(match_len):
            out.append(out[start + k])
    assert len(out) == size
    return bytes(out)
