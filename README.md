# LeetAuto

## refresh.py - incrementally archive accepted LeetCode submissions to disk

Usage:
    python refresh.py

Saves the first and latest accepted submission for each problem and every language used.

`config.json` (see `config_template.json`): cookies copied from a logged-in browser
(`LEETCODE_SESSION`, `csrftoken`, `cf_clearance`) and `latest_id`, the newest submission
already archived. Set `latest_id` to `0` to rebuild the whole archive.
