#!/usr/bin/env python3
"""who_fetch: get the original PDF behind a WHO IRIS handle, and render a page of it.

The campaign rule is that a table is read from the page image, never from the OCR text bundle. The
OCR locates the table; the image is the authority. This resolves a handle to its item, takes the
ORIGINAL bundle's PDF, saves it, and can render any page to PNG at a chosen resolution.

Usage:
    python scripts/who_fetch.py --handle 10665/262935 --out research/corpus/pdf
    python scripts/who_fetch.py --handle 10665/262935 --out research/corpus/pdf --page 3 --dpi 300
    python scripts/who_fetch.py --pdf <path> --find "TABLE 1"

Exit codes: 0 ok, 1 the route failed (the message says which rung).
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys
import urllib.request

BASE = "https://iris.who.int/server/api"
UA = {"User-Agent": "historical-surveys-campaign/0.1 (research; contact manpreetbolaa@gmail.com)"}


def get_json(url: str) -> dict:
    request = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(request, timeout=60) as response:
        return json.loads(response.read().decode("utf-8"))


def resolve_handle(handle: str) -> str:
    """Handle to item UUID. The pid endpoint is the shortest route; search is the fallback."""
    try:
        item = get_json(f"{BASE}/pid/find?id={handle}")
        return item["uuid"]
    except Exception as first:
        print(f"pid/find failed ({first}); trying discover search", file=sys.stderr)
    result = get_json(f"{BASE}/discover/search/objects?query={handle}&size=5")
    for entry in result.get("_embedded", {}).get("searchResult", {}).get("_embedded", {}).get("objects", []):
        item = entry.get("_embedded", {}).get("indexableObject", {})
        if item.get("handle") == handle:
            return item["uuid"]
    raise SystemExit(f"cannot resolve {handle}")


def original_bitstreams(uuid: str) -> list[dict]:
    bundles = get_json(f"{BASE}/core/items/{uuid}/bundles")
    out = []
    for bundle in bundles.get("_embedded", {}).get("bundles", []):
        if bundle.get("name") != "ORIGINAL":
            continue
        bitstreams = get_json(bundle["_links"]["bitstreams"]["href"])
        out.extend(bitstreams.get("_embedded", {}).get("bitstreams", []))
    return out


def download(url: str, path: pathlib.Path) -> int:
    request = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(request, timeout=180) as response:
        data = response.read()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return len(data)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--handle")
    parser.add_argument("--out", default="research/corpus/pdf")
    parser.add_argument("--pdf")
    parser.add_argument("--page", type=int)
    parser.add_argument("--dpi", type=int, default=300)
    parser.add_argument("--find", help="search the PDF text for this string and print the page numbers")
    args = parser.parse_args()

    if args.handle:
        uuid = resolve_handle(args.handle)
        print(f"handle {args.handle} -> item {uuid}")
        bitstreams = original_bitstreams(uuid)
        pdfs = [b for b in bitstreams if b.get("name", "").lower().endswith(".pdf")]
        if not pdfs:
            print(f"no PDF in the ORIGINAL bundle: {[b.get('name') for b in bitstreams]}", file=sys.stderr)
            return 1
        pdf = pdfs[0]
        target = pathlib.Path(args.out) / f"{args.handle.replace('/', '_')}_{pdf['name']}"
        size = download(pdf["_links"]["content"]["href"], target)
        print(f"saved {target} ({size} bytes) from {pdf['name']}")
        args.pdf = str(target)

    if not args.pdf:
        print("nothing to do: pass --handle or --pdf", file=sys.stderr)
        return 2

    import fitz  # PyMuPDF

    document = fitz.open(args.pdf)
    print(f"pages {document.page_count}")
    if args.find:
        needle = args.find.lower()
        hits = []
        for number in range(document.page_count):
            if needle in document[number].get_text().lower():
                hits.append(number + 1)
        print(f"'{args.find}' on pages {hits or 'none (no text layer?)'}")
        for number in hits:
            text = document[number - 1].get_text()
            for line in text.splitlines():
                if needle in line.lower():
                    print(f"  p{number}: {' '.join(line.split())[:110]}")
                    break
    if args.page:
        page = document[args.page - 1]
        out = pathlib.Path(args.pdf).with_name(f"{pathlib.Path(args.pdf).stem}_p{args.page:03d}.png")
        page.get_pixmap(dpi=args.dpi).save(out)
        print(f"rendered page {args.page} -> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
