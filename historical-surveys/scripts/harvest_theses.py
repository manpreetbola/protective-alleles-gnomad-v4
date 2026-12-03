#!/usr/bin/env python3
"""Harvest OCR text for the dissertation source class and rank it for reading.

The class is archive.org collection:(theses-and-dissertations), 415,754 items, of which
2,888 are lending-restricted. The topic groups below return zero restricted items, so
every _djvu.txt downloads without a key, a login or a borrow.

    python scripts/harvest_theses.py --groups HLA THALASS
    python scripts/harvest_theses.py --groups BLOOD --corpus D:/corpus/theses

Writes <corpus>/<identifier>.txt and ../data/thesis_candidates.csv.

The score is an ordering for reading, not a verdict. It counts percentage-bearing lines,
table captions and frequency words, so a book that prints many percentages about something
other than the topic will rank high. Read the captions before trusting the order.
"""
import argparse
import csv
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/131.0 Safari/537.36"}

COLLECTION = "collection:(theses-and-dissertations)"

GROUPS = {
    "HLA": 'title:(HLA) OR title:("HL-A")',
    "THALASS": 'title:(thalass*)',
    "SICKLE": 'title:(sichelzell*) OR title:(drepano*) OR title:(sickle)',
    "FAVISME": 'title:(favisme) OR title:(glucose-6-phosphat*)',
    "BLOOD": 'title:(Blutgruppe*) OR title:(blood group*)',
    "HAEMOCHROMATOSIS": 'title:(H?mochromatose) OR title:(hemochromato*)',
    "CYTOKINE": 'title:(Interleukin*) OR title:(Zytokin*)',
    "POLYMORPHISM": 'title:(Polymorphismus) OR title:(polymorphism*) OR title:(polymorphisme)',
}

FIELDS = ["identifier", "group", "year", "language", "title", "chars", "pct_lines",
          "table_lines", "freq_hits", "antigen_hits", "n_hits", "score"]


def get_json(url, timeout=90):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())


def collect(groups):
    items = {}
    for gname in groups:
        q = GROUPS[gname]
        url = ("https://archive.org/advancedsearch.php?q=" +
               urllib.parse.quote(f"{COLLECTION} AND ({q})") +
               "&fl%5B%5D=identifier&fl%5B%5D=title&fl%5B%5D=date&fl%5B%5D=year"
               "&fl%5B%5D=language&fl%5B%5D=access-restricted-item&rows=400&output=json")
        docs = get_json(url)["response"]["docs"]
        kept = 0
        for d in docs:
            if d.get("access-restricted-item"):
                continue
            iid = d["identifier"]
            kept += 1
            if iid not in items:
                items[iid] = {
                    "identifier": iid,
                    "group": gname,
                    "year": d.get("year") or (str(d.get("date"))[:4] if d.get("date") else ""),
                    "language": d.get("language") or "",
                    "title": d.get("title") or "",
                }
        print(f"{gname:18} {len(docs):3} returned, {kept:3} unrestricted")
    return items


def measure(rec, corpus):
    iid = rec["identifier"]
    path = os.path.join(corpus, iid + ".txt")
    if not (os.path.exists(path) and os.path.getsize(path) > 500):
        try:
            req = urllib.request.Request(f"https://archive.org/download/{iid}/{iid}_djvu.txt",
                                         headers=UA)
            with urllib.request.urlopen(req, timeout=180) as r:
                data = r.read()
            if len(data) < 200:
                return None
            with open(path, "wb") as f:
                f.write(data)
        except Exception as e:
            rec["error"] = str(e)[:80]
            return None
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            t = f.read()
    except Exception:
        return None
    low = t.lower()
    lines = t.split("\n")
    rec["chars"] = len(t)
    rec["pct_lines"] = sum(1 for ln in lines if "%" in ln)
    rec["table_lines"] = sum(1 for ln in lines if re.search(r"tabelle|tab\.|tableau|^table", ln.lower()))
    rec["freq_hits"] = len(re.findall(r"frequenz|frequence|fr[eé]quence|häufigkeit|haeufigkeit", low))
    rec["antigen_hits"] = low.count("antigen")
    rec["n_hits"] = len(re.findall(r"\buntersucht|\bexamin|\bfälle\b|\bcas\b|\bprobanden|\bdonneurs|\bspender", low))
    rec["score"] = rec["pct_lines"] + 3 * rec["table_lines"] + (2 * rec["freq_hits"]) // 10
    return rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--groups", nargs="+", default=["HLA", "THALASS", "SICKLE", "FAVISME"],
                    choices=sorted(GROUPS))
    ap.add_argument("--corpus", default=None, help="where the OCR text goes")
    ap.add_argument("--out", default=None, help="queue csv name, default thesis_candidates.csv")
    ap.add_argument("--workers", type=int, default=8)
    args = ap.parse_args()

    here = os.path.dirname(os.path.abspath(__file__))
    corpus = args.corpus or os.path.join(here, "..", "..", "..", "research", "corpus", "theses")
    corpus = os.path.normpath(corpus)
    os.makedirs(corpus, exist_ok=True)

    items = collect(args.groups)
    print("unique items:", len(items))

    t0 = time.time()
    with ThreadPoolExecutor(max_workers=args.workers) as ex:
        recs = [r for r in ex.map(lambda r: measure(r, corpus), list(items.values())) if r]
    print(f"harvested {len(recs)} of {len(items)} in {time.time() - t0:.0f}s")

    out = os.path.join(here, "..", "queues", args.out or "thesis_candidates.csv")
    out = os.path.normpath(out)
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS)
        w.writeheader()
        for r in sorted(recs, key=lambda x: -x.get("score", 0)):
            w.writerow({k: r.get(k, "") for k in FIELDS})
    print("wrote", out, "with", len(recs), "rows")

    print("\ntop 25 by score, captions unchecked:")
    for r in sorted(recs, key=lambda x: -x.get("score", 0))[:25]:
        print("  %-22s %-5s %-9s pct=%-4d tab=%-3d %s" % (
            r["identifier"], r["year"], r["group"], r.get("pct_lines", 0),
            r.get("table_lines", 0), str(r["title"])[:50]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
