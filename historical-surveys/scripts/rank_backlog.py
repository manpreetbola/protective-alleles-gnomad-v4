#!/usr/bin/env python3
"""rank_backlog: order the era backlog by how much a row from it would add.

The campaign measures its own backlog before touching any external index, but a count is not a queue.
This reads ``era_backlog.csv`` (one line per OCR line that carries a printed rate and a capitalised
token), compares it against the verified rows already on disk, and writes a ranked work queue.

The number printed is a PRIORITY, not a measurement. Every component is named and printed beside the
score so the ordering can be argued with instead of trusted:

    topic    +40 when the line carries three or more haemoglobinopathy terms, +30 for one
    doctopic +20 when the document's own title names a haemoglobinopathy
    denom    +40 when 100 or more are printed as examined, +30 for 30..99, +15 for 10..29
    rate     +10 for a decimal percentage, +6 for a whole-number percentage
    place    +25 when a capitalised token is not in the verified data's place vocabulary
    subgroup +15 when a capitalised token follows among/in/of and is not in that vocabulary
    era       +10 before 1950, +9 before 1960, +7 before 1970, +5 before 1980, +3 before 1990
    table     +5 when the line mentions a table or a figure
    clinical -15 when the line reads as a patient series rather than a population sample
    admin    -30 when the line reads as a budget, resolution or staffing document
    dupe     -20 when the same place token and the same rate already appeared earlier

The verified vocabulary is taken from data columns only (country, place, population, province, region,
sub_region, city, location), never from quote or notes columns, so a quotation cannot teach the ranker
that a place is already covered.

Why Python and not Rust: this campaign builds its tools in Rust, and the first version of this tool was
written in Rust and built cleanly, but Smart App Control on this host refuses to execute any newly
compiled binary (CodeIntegrity event 3077, policy 0283ac0f). A byte-for-byte copy of an older, already
trusted binary runs under a new name in the same folder, so the gate is binary reputation and not the
path. The ranking logic is identical; only the runtime changed.

Usage:
    python scripts/rank_backlog.py [--backlog PATH] [--data PATH ...] [--out PATH] [--top N]
    python scripts/rank_backlog.py --explain
"""
from __future__ import annotations

import argparse
import collections
import csv
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent
VAULT = REPO.parent.parent.parent

STOP = {
    "the", "this", "that", "these", "those", "table", "figure", "fig", "paper", "report",
    "world", "health", "organization", "organisation", "geneva", "sir", "dr", "professor",
    "director", "standard", "all", "there", "they", "according", "thus", "based", "enough", "since",
    "from", "with", "when", "where", "which", "while", "their", "then", "also", "but", "not", "one",
    "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "hb", "sickle",
    "thalassaemia", "thalassemia", "trait", "frequency", "percent", "cent", "male", "female", "males",
    "females", "children", "adults", "persons", "subjects", "individuals", "sample", "random", "cases",
    "patients", "unrelated", "were", "was", "had", "has", "have", "been", "being", "more", "than",
    "less", "about", "some", "other", "others", "among", "total", "range", "average", "mean", "study",
    "survey", "examined", "tested", "found", "recorded", "reported", "shown", "given", "made", "used",
    "using", "however", "although", "because", "between", "during", "after", "before", "under", "over",
    "only", "very", "much", "such", "same", "each", "both", "most", "many", "several", "certain",
    "general", "various", "different", "series", "group", "groups", "number", "numbers", "rate",
    "rates", "high", "higher", "highest", "low", "lower", "lowest", "normal", "abnormal", "present",
    "absent", "respectively", "figures", "pages", "page", "part", "parts", "first", "second", "third",
    "fourth", "fifth",
}

DENOM_WORDS = (
    "examined", "tested", "subjects", "individuals", "persons", "children", "people", "sample",
    "surveyed", "studied", "screened", "unrelated", "villagers", "students", "males", "females",
    "women", "men", "boys", "girls", "adults", "inhabitants", "recruits", "donors", "families",
    "cases", "patients", "schoolchildren", "newborns", "births", "pregnancies",
)

CLINICAL_WORDS = (
    "patient", "anaemi", "anemi", "disease", "cases", "hospital", "clinic", "sickler", "affected",
    "transfusion", "therapy", "treatment", "splenomegaly", "hepatomegaly",
)

HB_WORDS = (
    "sickle", "thalassaem", "thalassem", "haemoglobin", "hemoglobin", "haemoglobinopath",
    "hemoglobinopath", "g6pd", "glucose-6", "microcyt", "erythrocyt", "osmotic fragil",
    "electrophor", "sickl", "hb e", "hb h", "hbs", "hba", "hbf", "hb a", "carrier",
)

ADMIN_WORDS = (
    "contribution", "budget", "biennium", "resolution", "agenda", "delegat", "financial", "salary",
    "committee", "proposed programme", "regular programme", "expenditure", "appropriation",
    "recruitment", "vacancy", "honorarium", "credit", "audit", "travel expenses",
)

NUMBER = re.compile(r"\d[\d,]*(?:\.\d+)?")


def scan_numbers(text: str) -> list[dict]:
    out = []
    for match in NUMBER.finditer(text):
        raw = match.group(0).replace(",", "")
        decimals = len(match.group(0).split(".")[1]) if "." in match.group(0) else 0
        try:
            value = float(raw)
        except ValueError:
            continue
        after = text[match.end():match.end() + 40]
        trimmed = after.lstrip()
        lowered = trimmed.lower()
        is_pct = (
            trimmed.startswith("%")
            or lowered.startswith("per cent")
            or lowered.startswith("percent")
            or lowered.startswith("per 1000")
            or lowered.startswith("per thousand")
        )
        out.append({"value": value, "decimals": decimals, "is_pct": is_pct, "after": after})
    return out


def has_denom_word(after: str) -> bool:
    lowered = after.lower()
    return any(word in lowered for word in DENOM_WORDS)


def tokens_in(text: str) -> list[str]:
    return [token.lower() for token in re.split(r"[^0-9A-Za-z]+", text) if len(token) >= 3]


def load_vocab(paths: list[pathlib.Path]) -> set[str]:
    wanted_keys = ("country", "place", "population", "province", "region", "sub_region", "city", "location")
    vocab: set[str] = set()
    for path in paths:
        files = sorted(path.iterdir()) if path.is_dir() else [path]
        for file in files:
            if file.suffix.lower() not in (".csv", ".tsv"):
                continue
            delimiter = "\t" if file.suffix.lower() == ".tsv" else ","
            try:
                with file.open(encoding="utf-8", newline="") as handle:
                    reader = csv.reader(handle, delimiter=delimiter)
                    header = next(reader, None)
                    if not header:
                        continue
                    wanted = [
                        index for index, cell in enumerate(header)
                        if cell.strip().lower() in wanted_keys
                        or any(cell.strip().lower().startswith(key + "_") for key in wanted_keys)
                    ]
                    if not wanted:
                        continue
                    for row in reader:
                        for index in wanted:
                            if index < len(row):
                                vocab.update(tokens_in(row[index]))
            except OSError:
                continue
    return vocab


def names_subgroup(snippet: str, vocab: set[str]) -> bool:
    words = snippet.split()
    for index, word in enumerate(words):
        trigger = word.strip(".,;:()[]\"'").lower()
        if trigger not in ("among", "in", "of", "from", "at"):
            continue
        for following in words[index + 1:index + 4]:
            cleaned = following.strip(".,;:()[]\"'")
            if len(cleaned) < 4 or not cleaned[0].isupper():
                continue
            lowered = cleaned.lower()
            if lowered in vocab or lowered in STOP:
                continue
            return True
    return False


def score_row(row: dict, vocab: set[str], seen: dict[str, int], index: int) -> dict:
    snippet = row.get("snippet", "") or ""
    pieces: list[tuple[str, int]] = []

    # relevance first: a line that is not about a haemoglobinopathy cannot become a carrier row
    lowered_snippet = snippet.lower()
    hits = sum(1 for word in HB_WORDS if word in lowered_snippet)
    topic = 40 if hits >= 3 else 30 if hits else 0
    if topic:
        pieces.append(("topic", topic))

    lowered_title = (row.get("title", "") or "").lower()
    doctopic = 20 if any(word in lowered_title for word in HB_WORDS) else 0
    if doctopic:
        pieces.append(("doctopic", doctopic))

    admin = -30 if any(word in lowered_snippet for word in ADMIN_WORDS) else 0
    if admin:
        pieces.append(("admin", admin))

    numbers = scan_numbers(snippet)

    pct = ""
    pct_decimals = 0
    any_pct = False
    for number in numbers:
        if not number["is_pct"]:
            continue
        any_pct = True
        if number["decimals"] > pct_decimals:
            pct_decimals = number["decimals"]
            pct = f"{number['value']:.{number['decimals']}f}"
    rate = 10 if pct_decimals >= 1 else 6 if any_pct else 0
    if rate:
        pieces.append(("rate", rate))

    denom_value = 0.0
    for number in numbers:
        if number["is_pct"] or number["value"] < 10:
            continue
        if 1850 <= number["value"] <= 2035 and not has_denom_word(number["after"]):
            continue
        if has_denom_word(number["after"]) and number["value"] > denom_value:
            denom_value = number["value"]
    denom = 40 if denom_value >= 100 else 30 if denom_value >= 30 else 15 if denom_value >= 10 else 0
    if denom:
        pieces.append(("denom", denom))

    place_tokens = [
        token.strip() for token in re.split(r"[;,]|\s{2,}", row.get("place_tokens", "") or "")
        if len(token.strip()) >= 3
    ]
    novel_place = None
    for token in place_tokens:
        lowered = token.lower()
        if lowered in vocab or lowered in STOP:
            continue
        if token[0].isalnum():
            novel_place = lowered
            break
    place = 25 if novel_place else 0
    if place:
        pieces.append(("place", place))

    subgroup = 15 if names_subgroup(snippet, vocab) else 0
    if subgroup:
        pieces.append(("subgroup", subgroup))

    try:
        year = int(row.get("year", "0") or 0)
    except ValueError:
        year = 0
    if year <= 0:
        era = 0
    elif year < 1950:
        era = 10
    elif year < 1960:
        era = 9
    elif year < 1970:
        era = 7
    elif year < 1980:
        era = 5
    elif year < 1990:
        era = 3
    else:
        era = 1
    if era:
        pieces.append(("era", era))

    table = 5 if ("table" in lowered_snippet or "fig." in lowered_snippet or "fig " in lowered_snippet) else 0
    if table:
        pieces.append(("table", table))

    clinical = -15 if any(word in lowered_snippet for word in CLINICAL_WORDS) else 0
    if clinical:
        pieces.append(("clinical", clinical))

    key_place = novel_place or (place_tokens[0].lower() if place_tokens else "")
    key = f"{key_place}|{pct}"
    dupe = 0
    if key_place and pct and key in seen:
        dupe = -20
        pieces.append(("dupe", dupe))
    else:
        seen.setdefault(key, index)

    total = max(0, sum(value for _, value in pieces))
    return {
        **row,
        "score": total,
        "components": " ".join(f"{name}={value}" for name, value in pieces),
        "pct": pct,
        "n_examined": str(int(denom_value)) if denom_value else "",
    }


def find_backlog(explicit: str | None) -> pathlib.Path:
    if explicit:
        return pathlib.Path(explicit)
    for candidate in (
        VAULT / "research" / "corpus" / "era_backlog.csv",
        REPO / "research" / "corpus" / "era_backlog.csv",
    ):
        if candidate.exists():
            return candidate
    raise SystemExit("cannot find era_backlog.csv; pass --backlog")


def document_stats(corpus: pathlib.Path) -> dict[str, dict]:
    """What each document is, measured from its own OCR text.

    A line score says how good one line is. It cannot say whether the document prints its own
    tables, which is the difference between a survey that can give rows and a review that can only
    give leads. This counts table captions and haemoglobinopathy terms per file so the work order
    can be built document first, line second.
    """
    stats: dict[str, dict] = {}
    if not corpus.is_dir():
        return stats
    caption = re.compile(r"(?im)^\s*(?:table|tabla|tableau)\s*[0-9IVX]+\b")
    for path in sorted(corpus.iterdir()):
        if path.suffix.lower() != ".txt":
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        lowered = text.lower()
        stats[path.name] = {
            "chars": len(text),
            "tables": len(caption.findall(text)),
            "hb_terms": sum(1 for word in HB_WORDS if word in lowered),
            "own_survey": sum(
                lowered.count(phrase)
                for phrase in ("we examined", "were examined", "have examined", "our survey",
                               "the present survey", "this survey", "we tested", "were tested")
            ),
        }
    return stats


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--backlog", default=None)
    parser.add_argument("--data", action="append", default=None)
    parser.add_argument("--out", default=None)
    parser.add_argument("--top", type=int, default=15)
    parser.add_argument("--corpus", default=None)
    parser.add_argument("--state", default="UNEXTRACTED", help="state to rank; 'all' ranks every row")
    parser.add_argument("--explain", action="store_true")
    args = parser.parse_args()

    if args.explain:
        print(__doc__)
        return 0

    backlog = find_backlog(args.backlog)
    data_paths = [pathlib.Path(item) for item in (args.data or [REPO / "data"])]
    out = pathlib.Path(args.out) if args.out else backlog.parent / "rank_queue.tsv"

    with backlog.open(encoding="utf-8", newline="") as handle:
        rows = [
            row for row in csv.DictReader(handle)
            if args.state.lower() == "all" or (row.get("state") or "").upper() == args.state.upper()
        ]

    vocab = load_vocab(data_paths)
    seen: dict[str, int] = {}
    scored = [score_row(row, vocab, seen, index) for index, row in enumerate(rows)]
    scored.sort(key=lambda item: (-item["score"], int(item.get("year") or 0), item["file"], int(item.get("line") or 0)))

    columns = ["rank", "score", "year", "handle", "line", "file", "components", "pct", "n_examined",
               "place_tokens", "snippet"]
    with out.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns, delimiter="\t", extrasaction="ignore")
        writer.writeheader()
        for rank, item in enumerate(scored, start=1):
            writer.writerow({**item, "rank": rank})

    documents = {item["file"] for item in scored}
    print("== backlog ==")
    print(f"  file       {backlog}")
    print(f"  lines      {len(scored)}")
    print(f"  documents  {len(documents)}")
    print(f"  vocabulary {len(vocab)} place tokens from the verified data")

    bands = collections.Counter()
    for item in scored:
        score = item["score"]
        bands["top" if score >= 80 else "60" if score >= 60 else "40" if score >= 40 else "20" if score >= 20 else "low"] += 1
    print(f"  bands      >=80 {bands['top']} | 60-79 {bands['60']} | 40-59 {bands['40']} | 20-39 {bands['20']} | <20 {bands['low']}")

    print(f"\n== top {args.top} lines ==")
    for rank, item in enumerate(scored[:args.top], start=1):
        snippet = " ".join(item["snippet"].split())[:110]
        print(f"  {rank:>3}. {item['score']:>3}  {item.get('year',''):<5} {item['handle']:<13} line {item['line']:<6} {item['components']}")
        print(f"       {snippet}")

    roll: dict[str, list] = {}
    for item in scored:
        entry = roll.setdefault(item["file"], [item["score"], 0, item["handle"], item.get("year", ""), item["title"]])
        entry[0] = max(entry[0], item["score"])
        entry[1] += 1

    stats = document_stats(pathlib.Path(args.corpus) if args.corpus else backlog.parent / "who")
    doc_rows = []
    for file, (best, count, handle, year, title) in roll.items():
        info = stats.get(file, {"chars": 0, "tables": 0, "hb_terms": 0, "own_survey": 0})
        hb_title = any(word in title.lower() for word in HB_WORDS)
        priority = (
            best
            + 10 * min(info["tables"], 4)
            + 5 * min(info["own_survey"], 3)
            + (10 if hb_title else 0)
        )
        doc_rows.append({
            "priority": priority,
            "best_line": best,
            "lines": count,
            "year": year,
            "handle": handle,
            "file": file,
            "tables": info["tables"],
            "own_survey": info["own_survey"],
            "hb_title": int(hb_title),
            "chars": info["chars"],
            "title": title,
        })
    doc_rows.sort(key=lambda item: (-item["priority"], -item["best_line"]))

    docs_out = out.parent / "rank_docs.tsv"
    with docs_out.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(
            handle, delimiter="\t",
            fieldnames=["priority", "best_line", "lines", "year", "handle", "file", "tables",
                        "own_survey", "hb_title", "chars", "title"],
            extrasaction="ignore",
        )
        writer.writeheader()
        writer.writerows(doc_rows)

    print(f"\n== document queue (top 8 of {len(doc_rows)}) ==")
    print("  document priority is the best line plus its own printed tables, its own survey wording and")
    print("  whether its title is about haemoglobinopathies. tables = caption count in the OCR text.")
    print()
    print(f"  {'prio':>4} {'line':>4} {'n':>3} {'tbl':>3} {'own':>3} {'year':<5} {'handle':<13} title")
    for item in doc_rows[:8]:
        print(f"  {item['priority']:>4} {item['best_line']:>4} {item['lines']:>3} {item['tables']:>3} "
              f"{item['own_survey']:>3} {item['year']:<5} {item['handle']:<13} {item['title'][:46]}")

    print(f"\n  queue written to {out}")
    print(f"  document queue written to {docs_out}")
    print("\nNext: open the top document, describe its table structure from the page images, then read")
    print("one table at a time. A line is a lead until a table on a page gives it a row.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
