# LeetAuto

## refresh.py - incrementally archive accepted LeetCode submissions to disk

Saves the first and latest accepted submission for each problem and every language used.

### Usage

1. In Firefox, on any leetcode.com page while logged in, run `export_submissions.js`
   (paste it in the devtools console, or use the bookmarklet below). Enter `latest_id`
   from `config.json` when asked. It pages through your submissions (8 s between
   requests) and saves `leetcode_submissions.json` to Downloads.
2. Run:

       python refresh.py                  # newest ~/Downloads/leetcode_submissions*.json
       python refresh.py path/to/export.json
       python refresh.py --http           # fallback: fetch directly, see below

The export runs inside the browser, so Cloudflare treats it as normal browsing. `--http`
fetches from Python with Firefox's cookies (read from the default profile, with
`config.json`'s `cookies` as a fallback). Cloudflare often challenges these requests, so
use it only when the browser export is not an option.

**Bookmarklet:** create a bookmark and paste `javascript:` followed by the content of
`export_submissions.js` as its URL. Firefox joins the lines, which the script supports.
The first paste in the devtools console needs typing `allow pasting`.

`config.json` (see `config_template.json`) holds `latest_id`, the newest submission
already archived. Set it to `0` to rebuild the whole archive. An export only matches the
`latest_id` it was made with; `refresh.py` refuses a mismatched or stale export instead
of writing wrong `.first`/`.latest` files.

## How a run works

```mermaid
flowchart TD
    browser(["export_submissions.js\nin a leetcode.com tab"]) -- "0: leetcode_submissions.json\nin ~/Downloads" --> find_export
    main([__main__]) --1--> find_export["parse_args\nfind_latest_export"] --2--> run

    subgraph refresh.py
        run --3--> load_config
        load_config -- "4a: export (default)" --> load_export["load_export\n(export latest_id must match)"]
        load_config -- "4b: --http" --> load_cookies --5b--> http_batches["http_batches\nfetch_page, sleep 8 s, repeat"]
        load_export --6--> batch["each batch:\nnew_submissions (stop at latest_id)\nstore_accepted"]
        http_batches --6--> batch
        batch --6.1--> store["Archive.store\n(see below)"]
        batch --7--> save_config["save_config\nlatest_id = newest_id"]
    end

    subgraph firefox_cookies.py
        read["read(domain)"] --> stored["stored_cookies\ncookies.sqlite + wal"]
        read --> session["session_cookies\nrecovery.jsonlz4 (lz4)"]
    end
    load_cookies -- "5a: config.cookies | firefox" --> read

    subgraph langue_map.py
        extension
    end
    store --> extension

    subgraph error_handling.py
        report["report(error)\nmessage + response dump\n+ traceback → exit code"]
    end
    find_export -. ExportError .-> report
    load_export -. ExportError .-> report
    load_config -. ConfigError .-> report
    load_cookies -. ConfigError .-> report
    http_batches -. "FetchError\n(403 Cloudflare / rate limit,\nnon-JSON, network)" .-> report
    main -. "any exception" .-> report
    save_config --> done([exit 0])
```

`latest_id` is written only after every batch was stored, so a failed run can be
re-launched as is.

## How `.first` / `.latest` are chosen

Pages arrive newest → oldest. `Archive` remembers which files this run has already
written. `trust_existing` is `latest_id > 0`: on an incremental run everything on disk is
older than anything fetched, so it must be preserved; on a rebuild (`latest_id = 0`) the
disk is stale and gets overwritten.

```mermaid
flowchart TD
    sub([accepted submission\nproblem + language]) --> seen{"latest already written\nin this run?"}

    seen -- no --> rename{"trust_existing\nand latest exists\nand first missing?"}
    rename -- yes --> mv["rename latest → first\n(old latest becomes the first)"] --> wl
    rename -- no --> wl["write latest\nremember in latest_written"]

    seen -- yes --> owned{"first written\nin this run?"}
    owned -- no --> keep{"trust_existing\nand first exists?"}
    keep -- no --> wf
    keep -- yes --> skip["skip\n(disk first is older)"]
    owned -- yes --> wf["write first\n(older one replaces it)"]
```

Net effect per (problem, language): `.latest` is the newest accepted submission ever
seen, `.first` the oldest; a single submission produces only `.latest`.
