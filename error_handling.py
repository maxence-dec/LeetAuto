import sys
import traceback

BODY_DUMP_CHARS = 1000
DUMP_HEADERS = (
    "server", "content-type", "cf-mitigated", "cf-ray", "cf-cache-status",
    "retry-after", "x-ratelimit-remaining", "date",
)


class RefreshError(RuntimeError):
    exit_code = 1
    show_traceback = True


class ConfigError(RefreshError):
    show_traceback = False


class ExportError(RefreshError):
    show_traceback = False


class FetchError(RefreshError):
    def __init__(self, message, response=None, sent_cookies=()):
        super().__init__(message)
        self.response = response
        self.sent_cookies = sent_cookies

    @classmethod
    def from_response(cls, response, sent_cookies):
        offset = response.request.url.split("offset=")[-1].split("&")[0]
        return cls(
            f"LeetCode returned HTTP {response.status_code} for offset={offset} "
            f"— {explain_status(response)}",
            response,
            sent_cookies,
        )


def explain_status(response):
    if response.headers.get("cf-mitigated") == "challenge":
        return "Cloudflare challenge — cf_clearance is missing/expired, or User-Agent/IP changed"
    if response.status_code == 403:
        return "request refused — rate limited, or LEETCODE_SESSION is invalid/expired"
    return "unexpected status"


def describe_response(response, sent_cookies=()):
    lines = [
        f"request:  GET {response.request.url}",
        f"sent cookies: {', '.join(sent_cookies) or '(none)'}",
        f"status:   {response.status_code} {response.reason}",
        f"elapsed:  {response.elapsed.total_seconds():.2f}s",
    ]
    for name in DUMP_HEADERS:
        if name in response.headers:
            lines.append(f"header:   {name}: {response.headers[name]}")
    set_cookies = [c.split("=", 1)[0] for c in response.raw.headers.getlist("Set-Cookie")]
    if set_cookies:
        lines.append(f"set-cookie names: {', '.join(set_cookies)}")
    body = response.text[:BODY_DUMP_CHARS]
    suffix = "..." if len(response.text) > BODY_DUMP_CHARS else ""
    lines.append(f"body[:{BODY_DUMP_CHARS}]: {body}{suffix}")
    return "\n".join(lines)


def report(error):
    if isinstance(error, RefreshError):
        print(f"error: {error}", file=sys.stderr)
    else:
        print(f"error: unexpected {type(error).__name__}: {error}", file=sys.stderr)

    if getattr(error, "response", None) is not None:
        print("--- response dump ---", file=sys.stderr)
        print(describe_response(error.response, error.sent_cookies), file=sys.stderr)

    if getattr(error, "show_traceback", True):
        print("--- traceback ---", file=sys.stderr)
        print("".join(traceback.format_exception(error)), file=sys.stderr, end="")

    return getattr(error, "exit_code", 2)
