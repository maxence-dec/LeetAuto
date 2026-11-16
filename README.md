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

## How a run works

```mermaid
flowchart TD
    main([__main__]) --1--> run

    subgraph firefox_cookies.py
        read["read(domain)"] --4.1--> stored["stored_cookies\ncookies.sqlite + wal"]
        read --4.2--> session["session_cookies\nrecovery.jsonlz4 (lz4)"]
    end

    subgraph refresh.py
        run --2--> load_config --3--> load_cookies
        load_cookies --5--> fetch_page
        fetch_page -- "6" --> loop["page + newest_id -> store_page"] --loop6&7--> has_next{"has_next\nand stop_id \nnot reached?"}
        store_page["store_page\n(skip non-Accepted,\nstop at latest_id)"] --> store["Archive.store\n(see below)"]
        has_next -- no --> save_config["save_config\nlatest_id = newest_id"]
        has_next -- yes --> sleep["sleep 8 s\noffset += 10"] --> fetch_page
        loop -.7.- store_page
    end
    load_cookies -- "4: config.cookies | firefox" --> read

    subgraph langue_map.py
        extension
    end
    store --> extension

    subgraph error_handling.py
        report["report(error)\nmessage + response dump\n+ traceback → exit code"]
    end
    load_config -. ConfigError .-> report
    load_cookies -. ConfigError .-> report
    fetch_page -. "FetchError\n(403 Cloudflare / rate limit,\nnon-JSON, network)" .-> report
    main -. "any exception" .-> report
    save_config --> done([exit 0])
```

`latest_id` is written only after every page succeeded, so a failed run can be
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
