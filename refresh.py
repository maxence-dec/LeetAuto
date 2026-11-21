#!/usr/bin/env python3

import argparse
import itertools
import json
import sys
import time
from pathlib import Path

import requests

import firefox_cookies
import langue_map
from error_handling import ConfigError, ExportError, FetchError, report

CONFIG_PATH = "config.json"
OUT_DIR = "out"
EXPORT_DIR = Path.home() / "Downloads"
EXPORT_GLOB = "leetcode_submissions*.json"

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


def http_batches(cookies):
    offset = 0
    while True:
        page = fetch_page(cookies, offset)
        yield page["submissions_dump"]
        if not page["has_next"] or not page["submissions_dump"]:
            return
        offset += len(page["submissions_dump"])
        time.sleep(REQUEST_DELAY_SECONDS)


def find_latest_export():
    exports = sorted(EXPORT_DIR.glob(EXPORT_GLOB), key=lambda path: path.stat().st_mtime)
    if not exports:
        raise ExportError(
            f"no {EXPORT_GLOB} in {EXPORT_DIR} — run export_submissions.js in a "
            "leetcode.com tab, pass the export path, or use --http"
        )
    return exports[-1]


def load_export(path, stop_id):
    try:
        with open(path) as f:
            export = json.load(f)
        export_stop_id = export["stop_id"]
        submissions = export["submissions"]
    except FileNotFoundError:
        raise ExportError(f"export file not found: {path}")
    except (json.JSONDecodeError, KeyError, TypeError) as e:
        raise ExportError(f"{path} is not a valid export: {e!r}")

    if export_stop_id != stop_id and stop_id not in {s["id"] for s in submissions}:
        raise ExportError(
            f"{path} was exported with latest_id={export_stop_id} but config.json has "
            f"latest_id={stop_id} — re-export with {stop_id}"
        )
    return submissions


def new_submissions(submissions, stop_id):
    return list(itertools.takewhile(lambda s: s["id"] != stop_id, submissions))


def store_accepted(archive, submissions):
    for submission in submissions:
        if submission["status_display"] == "Accepted":
            archive.store(submission)


def run(config_path, out_dir, export_path=None):
    config = load_config(config_path)
    stop_id = config["latest_id"]
    archive = Archive(out_dir, trust_existing=stop_id > 0)

    if export_path is None:
        batches = http_batches(load_cookies(config))
    else:
        print(f"reading {export_path}")
        batches = [load_export(export_path, stop_id)]

    newest_id = None
    for batch in batches:
        if newest_id is None and batch:
            newest_id = batch[0]["id"]
        new = new_submissions(batch, stop_id)
        store_accepted(archive, new)
        print(f"stored {len(new)} new submissions")
        if len(new) < len(batch):
            break

    if newest_id is None:
        print("no submissions")
        return
    config["latest_id"] = newest_id
    save_config(config_path, config)
    print("done")


def parse_args():
    parser = argparse.ArgumentParser(description="Archive accepted LeetCode submissions.")
    source = parser.add_mutually_exclusive_group()
    source.add_argument(
        "export", nargs="?", type=Path,
        help=f"file saved by export_submissions.js (default: newest {EXPORT_DIR}/{EXPORT_GLOB})",
    )
    source.add_argument(
        "--http", action="store_true",
        help="fetch directly with Firefox's cookies (may be blocked by Cloudflare)",
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    try:
        export_path = None if args.http else args.export or find_latest_export()
        run(CONFIG_PATH, OUT_DIR, export_path)
    except Exception as e:
        sys.exit(report(e))
