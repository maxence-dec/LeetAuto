#!/usr/bin/env python3

import json
import sys
import time
from pathlib import Path

import requests

import firefox_cookies
import langue_map
from error_handling import ConfigError, FetchError, report

CONFIG_PATH = "config.json"
OUT_DIR = "out"

COOKIE_DOMAIN = "leetcode.com"
SUBMISSIONS_URL = "https://leetcode.com/api/submissions/"
USER_AGENT = "Mozilla/5.0 (X11; Linux x86_64; rv:157.0) Gecko/20100101 Firefox/157.0"
PAGE_SIZE = 10
REQUEST_DELAY_SECONDS = 8
REQUEST_TIMEOUT_SECONDS = 15


def load_config(path):
    try:
        with open(path) as f:
            config = json.load(f)
    except FileNotFoundError:
        raise ConfigError(f"config file not found: {path}")
    except json.JSONDecodeError as e:
        raise ConfigError(f"config file is not valid JSON: {e}")

    if not isinstance(config.get("latest_id"), int) or config["latest_id"] < 0:
        raise ConfigError("config.latest_id must be present and a non-negative integer")

    return config


def save_config(path, config):
    with open(path, "w") as f:
        json.dump(config, f, indent=2)


def load_cookies(config):
    cookies = config.get("cookies", {}) | firefox_cookies.read(COOKIE_DOMAIN)
    if not cookies.get("LEETCODE_SESSION"):
        raise ConfigError(
            "no LEETCODE_SESSION cookie — log in to leetcode.com in Firefox, "
            "or fill config.cookies"
        )
    return cookies


def fetch_page(cookies, offset):
    sent_cookies = [name for name, value in cookies.items() if value]
    try:
        response = requests.get(
            SUBMISSIONS_URL,
            params={"offset": offset, "limit": PAGE_SIZE},
            headers={
                "Cookie": "; ".join(f"{name}={cookies[name]}" for name in sent_cookies),
                "User-Agent": USER_AGENT,
            },
            timeout=REQUEST_TIMEOUT_SECONDS,
        )
    except requests.RequestException as e:
        raise FetchError(f"network error for offset={offset}: {e!r}") from e

    if response.status_code != 200:
        raise FetchError.from_response(response, sent_cookies)

    try:
        page = response.json()
    except json.JSONDecodeError:
        raise FetchError("response was not JSON", response, sent_cookies)

    if "submissions_dump" not in page:
        raise FetchError("response has no submissions_dump", response, sent_cookies)

    return page


class Archive:
    def __init__(self, out_dir, trust_existing):
        self.out_dir = Path(out_dir)
        self.trust_existing = trust_existing
        self.latest_written = set()
        self.first_written = set()

    def store(self, submission):
        slug = submission["title_slug"]
        ext = langue_map.extension(submission["lang"])
        problem_dir = self.out_dir / f"{submission['question_id']}-{slug}"
        latest = problem_dir / f"{slug}.latest.{ext}"
        first = problem_dir / f"{slug}.first.{ext}"

        if latest not in self.latest_written:
            if self.trust_existing and latest.exists() and not first.exists():
                latest.rename(first)
            self.write(latest, submission["code"])
            self.latest_written.add(latest)
        elif first in self.first_written or not (self.trust_existing and first.exists()):
            self.write(first, submission["code"])
            self.first_written.add(first)

    @staticmethod
    def write(path, code):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(code)


def store_page(archive, page, stop_id):
    for submission in page["submissions_dump"]:
        if submission["id"] == stop_id:
            return False
        if submission["status_display"] == "Accepted":
            archive.store(submission)
    return bool(page["has_next"])


def run(config_path, out_dir):
    config = load_config(config_path)
    cookies = load_cookies(config)
    stop_id = config["latest_id"]
    archive = Archive(out_dir, trust_existing=stop_id > 0)

    offset = 0
    page = fetch_page(cookies, offset)
    if not page["submissions_dump"]:
        print("no submissions")
        return
    newest_id = page["submissions_dump"][0]["id"]

    while store_page(archive, page, stop_id):
        print(f"stored page at offset {offset}")
        offset += PAGE_SIZE
        time.sleep(REQUEST_DELAY_SECONDS)
        page = fetch_page(cookies, offset)
    print(f"stored page at offset {offset}")

    config["latest_id"] = newest_id
    save_config(config_path, config)
    print("done")


if __name__ == "__main__":
    try:
        run(CONFIG_PATH, OUT_DIR)
    except Exception as e:
        sys.exit(report(e))
