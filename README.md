# LeetAuto

## refresh.py - incrementally archive accepted LeetCode submissions to disk

Usage:
    python refresh.py

Saves the first and latest accepted submission for each problem and every language used.

Cookies are read from the default Firefox profile: log in to leetcode.com in Firefox and
leave it open. Values in `config.json` under `cookies` are used as a fallback for anything
Firefox does not provide.

`config.json` (see `config_template.json`) also holds `latest_id`, the newest submission
already archived. Set it to `0` to rebuild the whole archive.
