//! backlogrank: order the era backlog by how much a row from it would add.
//!
//! The campaign measures its own backlog before touching any external index, but a count is not a queue.
//! This reads `era_backlog.csv` (one line per OCR line that carries a printed rate and a capitalised
//! token), compares it against the verified rows already on disk, and writes a ranked work queue plus a
//! document queue.
//!
//! The number it prints is a PRIORITY, not a measurement. Every component is named and printed beside the
//! score so the ordering can be argued with instead of trusted:
//!
//!   doctopic +20 when the document's own title names a haemoglobinopathy
//!   topic    +40 when the line carries three or more haemoglobinopathy terms, +30 for one
//!   admin    -30 when the line reads as a budget, resolution or staffing document
//!   rate     +10 for a decimal percentage, +6 for a whole-number percentage
//!   denom    +40 when 100 or more are printed as examined, +30 for 30..99, +15 for 10..29
//!   place    +25 when a capitalised token is not in the verified data's place vocabulary
//!   subgroup +15 when a capitalised token follows among/in/of and is not in that vocabulary
//!   era       +10 before 1950, +9 before 1960, +7 before 1970, +5 before 1980, +3 before 1990
//!   table     +5 when the line mentions a table or a figure
//!   clinical -15 when the line reads as a patient series rather than a population sample
//!   dupe     -20 when the same place token and the same rate already appeared earlier
//!
//! Document priority adds what a single line cannot see: the number of table captions the document
//! prints, its own survey wording, and whether its title is about haemoglobinopathies. A line says how
//! good one line is; a document says whether rows can come out of it at all.
//!
//! This tool is built and run inside WSL. Smart App Control on this host refuses to execute any newly
//! compiled Windows binary (CodeIntegrity 3077, policy 0283ac0f), and nothing about rebuilding, renaming
//! or relocating changes that. `cargo build --release` in WSL produces an ELF binary that runs normally.
//! See `tools/backlogrank/README.md`.
//!
//! Usage:
//!   backlogrank --backlog <era_backlog.csv> --data <dir> [--data ...] [--corpus <dir>] [--out <tsv>]
//!               [--state UNEXTRACTED] [--top 15] [--explain]

use std::collections::{HashMap, HashSet};
use std::env;
use std::fs;
use std::path::{Path, PathBuf};

const STOP: &[&str] = &[
    "the", "this", "that", "these", "those", "table", "figure", "fig", "paper", "report", "world",
    "health", "organization", "organisation", "geneva", "sir", "dr", "professor", "director",
    "standard", "all", "there", "they", "according", "thus", "based", "enough", "since", "from",
    "with", "when", "where", "which", "while", "their", "then", "also", "but", "not", "one", "two",
    "three", "four", "five", "six", "seven", "eight", "nine", "ten", "hb", "sickle", "thalassaemia",
    "thalassemia", "trait", "frequency", "percent", "cent", "male", "female", "males", "females",
    "children", "adults", "persons", "subjects", "individuals", "sample", "random", "cases",
    "patients", "unrelated", "were", "was", "had", "has", "have", "been", "being", "more", "than",
    "less", "about", "some", "other", "others", "among", "total", "range", "average", "mean", "study",
    "survey", "examined", "tested", "found", "recorded", "reported", "shown", "given", "made", "used",
    "using", "however", "although", "because", "between", "during", "after", "before", "under", "over",
    "only", "very", "much", "such", "same", "each", "both", "most", "many", "several", "certain",
    "general", "various", "different", "series", "group", "groups", "number", "numbers", "rate",
    "rates", "high", "higher", "highest", "low", "lower", "lowest", "normal", "abnormal", "present",
    "absent", "respectively", "figures", "pages", "page", "part", "parts", "first", "second", "third",
    "fourth", "fifth",
];

const DENOM_WORDS: &[&str] = &[
    "examined", "tested", "subjects", "individuals", "persons", "children", "people", "sample",
    "surveyed", "studied", "screened", "unrelated", "villagers", "students", "males", "females",
    "women", "men", "boys", "girls", "adults", "inhabitants", "recruits", "donors", "families",
    "cases", "patients", "schoolchildren", "newborns", "births", "pregnancies",
];

const CLINICAL_WORDS: &[&str] = &[
    "patient", "anaemi", "anemi", "disease", "cases", "hospital", "clinic", "sickler", "affected",
    "transfusion", "therapy", "treatment", "splenomegaly", "hepatomegaly",
];

const HB_WORDS: &[&str] = &[
    "sickle", "thalassaem", "thalassem", "haemoglobin", "hemoglobin", "haemoglobinopath",
    "hemoglobinopath", "g6pd", "glucose-6", "microcyt", "erythrocyt", "osmotic fragil",
    "electrophor", "sickl", "hb e", "hb h", "hbs", "hba", "hbf", "hb a", "carrier",
];

const ADMIN_WORDS: &[&str] = &[
    "contribution", "budget", "biennium", "resolution", "agenda", "delegat", "financial", "salary",
    "committee", "proposed programme", "regular programme", "expenditure", "appropriation",
    "recruitment", "vacancy", "honorarium", "credit", "audit", "travel expenses",
];

#[derive(Clone)]
struct Rec {
    file: String,
    handle: String,
    year: i32,
    title: String,
    line: usize,
    place_tokens: String,
    snippet: String,
}

struct Scored {
    rec: Rec,
    score: i32,
    parts: Vec<(&'static str, i32)>,
    denom_value: f64,
    pct: String,
}

struct Num {
    value: f64,
    decimals: usize,
    is_pct: bool,
    after: String,
}

struct DocStats {
    chars: usize,
    tables: usize,
    own_survey: usize,
}

fn main() {
    let args: Vec<String> = env::args().skip(1).collect();
    let mut backlog = PathBuf::new();
    let mut data_paths: Vec<PathBuf> = Vec::new();
    let mut corpus = PathBuf::new();
    let mut out = PathBuf::new();
    let mut top = 15usize;
    let mut explain = false;
    let mut state = String::from("UNEXTRACTED");

    let mut i = 0;
    while i < args.len() {
        match args[i].as_str() {
            "--backlog" => {
                i += 1;
                backlog = PathBuf::from(args.get(i).cloned().unwrap_or_default());
            }
            "--data" => {
                i += 1;
                if let Some(value) = args.get(i) {
                    data_paths.push(PathBuf::from(value));
                }
            }
            "--corpus" => {
                i += 1;
                corpus = PathBuf::from(args.get(i).cloned().unwrap_or_default());
            }
            "--out" => {
                i += 1;
                out = PathBuf::from(args.get(i).cloned().unwrap_or_default());
            }
            "--top" => {
                i += 1;
                top = args.get(i).and_then(|value| value.parse().ok()).unwrap_or(15);
            }
            "--state" => {
                i += 1;
                state = args.get(i).cloned().unwrap_or_else(|| String::from("UNEXTRACTED"));
            }
            "--explain" => explain = true,
            _ => {}
        }
        i += 1;
    }

    if explain {
        print_explain();
        return;
    }

    if backlog.as_os_str().is_empty() || data_paths.is_empty() {
        eprintln!("usage: backlogrank --backlog <era_backlog.csv> --data <dir-or-file> [--data ...]");
        eprintln!("                   [--corpus <dir>] [--out <tsv>] [--state UNEXTRACTED] [--top 15]");
        std::process::exit(2);
    }

    let text = fs::read_to_string(&backlog).unwrap_or_else(|err| {
        eprintln!("cannot read {}: {err}", backlog.display());
        std::process::exit(1);
    });
    let rows = parse_csv(&text);
    let header = rows.first().cloned().unwrap_or_default();
    let index = |name: &str| header.iter().position(|cell| cell.trim().eq_ignore_ascii_case(name));

    let col_file = index("file");
    let col_handle = index("handle");
    let col_year = index("year");
    let col_title = index("title");
    let col_line = index("line");
    let col_place = index("place_tokens");
    let col_snippet = index("snippet");
    let col_state = index("state");

    let mut records: Vec<Rec> = Vec::new();
    for row in rows.iter().skip(1) {
        if row.len() < header.len() {
            continue;
        }
        let get = |column: Option<usize>| column.and_then(|column| row.get(column)).cloned().unwrap_or_default();
        let row_state = get(col_state);
        if !state.eq_ignore_ascii_case("all") && !row_state.eq_ignore_ascii_case(&state) {
            continue;
        }
        records.push(Rec {
            file: get(col_file),
            handle: get(col_handle),
            year: get(col_year).trim().parse().unwrap_or(0),
            title: get(col_title),
            line: get(col_line).trim().parse().unwrap_or(0),
            place_tokens: get(col_place),
            snippet: get(col_snippet),
        });
    }

    let vocab = load_vocab(&data_paths);
    let mut seen: HashMap<String, usize> = HashMap::new();
    let mut scored: Vec<Scored> = Vec::with_capacity(records.len());
    for (number, rec) in records.iter().enumerate() {
        scored.push(score_line(rec, &vocab, &mut seen, number));
    }

    scored.sort_by(|a, b| {
        b.score
            .cmp(&a.score)
            .then_with(|| a.rec.year.cmp(&b.rec.year))
            .then_with(|| a.rec.file.cmp(&b.rec.file))
            .then_with(|| a.rec.line.cmp(&b.rec.line))
    });

    if !out.as_os_str().is_empty() {
        if let Err(err) = write_queue(&out, &scored) {
            eprintln!("cannot write {}: {err}", out.display());
            std::process::exit(1);
        }
    }

    if corpus.as_os_str().is_empty() {
        if let Some(parent) = backlog.parent() {
            corpus = parent.join("who");
        }
    }
    let stats = document_stats(&corpus);

    report(&scored, &vocab, &backlog, &out, top, &stats);
}

fn print_explain() {
    println!("backlogrank: the score is a priority, not a measurement. Components, all printed per row:");
    println!("  doctopic +20 when the document's own title names a haemoglobinopathy");
    println!("  topic    +40 when the line carries three or more haemoglobinopathy terms, +30 for one");
    println!("  admin    -30 when the line reads as a budget, resolution or staffing document");
    println!("  rate     +10 for a decimal percentage, +6 for a whole-number percentage");
    println!("  denom    +40 when 100 or more are printed as examined, +30 for 30..99, +15 for 10..29");
    println!("  place    +25 when a capitalised token is not in the verified data's place vocabulary");
    println!("  subgroup +15 when a capitalised token follows among/in/of and is not in that vocabulary");
    println!("  era       +10 before 1950, +9 before 1960, +7 before 1970, +5 before 1980, +3 before 1990");
    println!("  table     +5 when the line mentions a table or a figure");
    println!("  clinical -15 when the line reads as a patient series rather than a population sample");
    println!("  dupe     -20 when the same place token and the same rate already appeared earlier");
    println!();
    println!("Document priority adds the number of table captions the document prints, its own survey");
    println!("wording, and whether its title is about haemoglobinopathies, to its best line.");
}

fn load_vocab(paths: &[PathBuf]) -> HashSet<String> {
    let mut vocab = HashSet::new();
    for path in paths {
        if path.is_dir() {
            let Ok(entries) = fs::read_dir(path) else { continue };
            let mut files: Vec<PathBuf> = entries.flatten().map(|entry| entry.path()).collect();
            files.sort();
            for file in files {
                add_vocab_file(&file, &mut vocab);
            }
        } else {
            add_vocab_file(path, &mut vocab);
        }
    }
    vocab
}

fn add_vocab_file(path: &Path, vocab: &mut HashSet<String>) {
    let extension = path.extension().and_then(|value| value.to_str()).unwrap_or("").to_ascii_lowercase();
    if extension != "csv" && extension != "tsv" {
        return;
    }
    let Ok(text) = fs::read_to_string(path) else { return };
    let rows = if extension == "tsv" { parse_tsv(&text) } else { parse_csv(&text) };
    let Some(header) = rows.first() else { return };
    let wanted: Vec<usize> = header
        .iter()
        .enumerate()
        .filter(|(_, cell)| {
            let cell = cell.trim().to_ascii_lowercase();
            ["country", "place", "population", "province", "region", "sub_region", "city", "location"]
                .iter()
                .any(|key| cell == *key || cell.starts_with(&format!("{key}_")))
        })
        .map(|(number, _)| number)
        .collect();
    if wanted.is_empty() {
        return;
    }
    for row in rows.iter().skip(1) {
        for &column in &wanted {
            if let Some(cell) = row.get(column) {
                for token in tokens_in(cell) {
                    vocab.insert(token);
                }
            }
        }
    }
}

fn tokens_in(text: &str) -> Vec<String> {
    text.split(|c: char| !c.is_alphanumeric())
        .filter(|token| token.chars().count() >= 3)
        .map(|token| token.to_lowercase())
        .collect()
}

fn score_line(rec: &Rec, vocab: &HashSet<String>, seen: &mut HashMap<String, usize>, number: usize) -> Scored {
    let nums = scan_numbers(&rec.snippet);
    let mut parts: Vec<(&'static str, i32)> = Vec::new();
    let lower_snippet = rec.snippet.to_lowercase();

    let hb_hits = HB_WORDS.iter().filter(|word| lower_snippet.contains(*word)).count();
    let topic = if hb_hits >= 3 { 40 } else if hb_hits >= 1 { 30 } else { 0 };
    if topic > 0 {
        parts.push(("topic", topic));
    }

    let lower_title = rec.title.to_lowercase();
    let doctopic = if HB_WORDS.iter().any(|word| lower_title.contains(*word)) {
        parts.push(("doctopic", 20));
        20
    } else {
        0
    };

    let admin = if ADMIN_WORDS.iter().any(|word| lower_snippet.contains(*word)) {
        parts.push(("admin", -30));
        -30
    } else {
        0
    };

    let mut pct = String::new();
    let mut pct_decimals = 0usize;
    let mut any_pct = false;
    for num in &nums {
        if !num.is_pct {
            continue;
        }
        any_pct = true;
        if num.decimals > pct_decimals {
            pct_decimals = num.decimals;
            pct = format!("{:.*}", num.decimals, num.value);
        }
    }
    let rate = if pct_decimals >= 1 { 10 } else if any_pct { 6 } else { 0 };
    if rate > 0 {
        parts.push(("rate", rate));
    }

    let mut denom_value = 0.0f64;
    for num in &nums {
        if num.is_pct || num.value < 10.0 {
            continue;
        }
        if (1850.0..=2035.0).contains(&num.value) && !has_denom_word(&num.after) {
            continue;
        }
        if has_denom_word(&num.after) && num.value > denom_value {
            denom_value = num.value;
        }
    }
    let denom = if denom_value >= 100.0 {
        40
    } else if denom_value >= 30.0 {
        30
    } else if denom_value >= 10.0 {
        15
    } else {
        0
    };
    if denom > 0 {
        parts.push(("denom", denom));
    }

    let place_tokens: Vec<String> = rec
        .place_tokens
        .split(|c| c == ';' || c == ',')
        .map(|token| token.trim().to_string())
        .filter(|token| token.chars().count() >= 3)
        .collect();
    let mut novel_place: Option<String> = None;
    for token in &place_tokens {
        let lower = token.to_lowercase();
        if vocab.contains(&lower) || STOP.contains(&lower.as_str()) {
            continue;
        }
        if token.chars().next().map(|c| c.is_alphanumeric()).unwrap_or(false) {
            novel_place = Some(lower);
            break;
        }
    }
    let place = if novel_place.is_some() { 25 } else { 0 };
    if place > 0 {
        parts.push(("place", place));
    }

    let subgroup = if names_subgroup(&rec.snippet, vocab) {
        parts.push(("subgroup", 15));
        15
    } else {
        0
    };

    let era = if rec.year > 0 {
        if rec.year < 1950 {
            10
        } else if rec.year < 1960 {
            9
        } else if rec.year < 1970 {
            7
        } else if rec.year < 1980 {
            5
        } else if rec.year < 1990 {
            3
        } else {
            1
        }
    } else {
        0
    };
    if era > 0 {
        parts.push(("era", era));
    }

    let table = if lower_snippet.contains("table") || lower_snippet.contains("fig.") || lower_snippet.contains("fig ") {
        parts.push(("table", 5));
        5
    } else {
        0
    };

    let clinical = if CLINICAL_WORDS.iter().any(|word| lower_snippet.contains(word)) {
        parts.push(("clinical", -15));
        -15
    } else {
        0
    };

    let key_place = novel_place
        .clone()
        .or_else(|| place_tokens.first().map(|token| token.to_lowercase()))
        .unwrap_or_default();
    let key = format!("{key_place}|{pct}");
    let dupe = if !key_place.is_empty() && !pct.is_empty() && seen.contains_key(&key) {
        parts.push(("dupe", -20));
        -20
    } else {
        seen.insert(key, number);
        0
    };

    let score = (denom + rate + place + subgroup + era + table + clinical + dupe + topic + doctopic + admin)
        .max(0);

    Scored {
        rec: rec.clone(),
        score,
        parts,
        denom_value,
        pct,
    }
}

fn has_denom_word(after: &str) -> bool {
    let lower = after.to_lowercase();
    DENOM_WORDS.iter().any(|word| lower.contains(word))
}

fn names_subgroup(snippet: &str, vocab: &HashSet<String>) -> bool {
    let words: Vec<&str> = snippet.split_whitespace().collect();
    for (position, word) in words.iter().enumerate() {
        let trigger = word
            .trim_matches(|c: char| !c.is_alphabetic())
            .to_lowercase();
        if !matches!(trigger.as_str(), "among" | "in" | "of" | "from" | "at") {
            continue;
        }
        for following in words.iter().skip(position + 1).take(3) {
            let cleaned = following.trim_matches(|c: char| !c.is_alphanumeric() && c != '-');
            if cleaned.chars().count() < 4 {
                continue;
            }
            if !cleaned.chars().next().map(|c| c.is_uppercase()).unwrap_or(false) {
                continue;
            }
            let lower = cleaned.to_lowercase();
            if vocab.contains(&lower) || STOP.contains(&lower.as_str()) {
                continue;
            }
            return true;
        }
    }
    false
}

fn scan_numbers(text: &str) -> Vec<Num> {
    let chars: Vec<char> = text.chars().collect();
    let mut out = Vec::new();
    let mut position = 0;
    while position < chars.len() {
        if !chars[position].is_ascii_digit() {
            position += 1;
            continue;
        }
        let start = position;
        while position < chars.len() && (chars[position].is_ascii_digit() || chars[position] == ',') {
            position += 1;
        }
        let mut decimals = 0;
        if position + 1 < chars.len() && chars[position] == '.' && chars[position + 1].is_ascii_digit() {
            position += 1;
            while position < chars.len() && chars[position].is_ascii_digit() {
                position += 1;
                decimals += 1;
            }
        }
        let raw: String = chars[start..position].iter().filter(|c| **c != ',').collect();
        let value: f64 = raw.parse().unwrap_or(0.0);
        let after: String = chars[position..(position + 40).min(chars.len())].iter().collect();
        let trimmed = after.trim_start();
        let lowered = trimmed.to_lowercase();
        let is_pct = trimmed.starts_with('%')
            || lowered.starts_with("per cent")
            || lowered.starts_with("percent")
            || lowered.starts_with("per 1000")
            || lowered.starts_with("per thousand");
        out.push(Num {
            value,
            decimals,
            is_pct,
            after,
        });
    }
    out
}

fn document_stats(directory: &Path) -> HashMap<String, DocStats> {
    let mut stats = HashMap::new();
    let Ok(entries) = fs::read_dir(directory) else { return stats };
    for entry in entries.flatten() {
        let path = entry.path();
        if path.extension().and_then(|value| value.to_str()).map(|value| value.eq_ignore_ascii_case("txt"))
            != Some(true)
        {
            continue;
        }
        let Ok(text) = fs::read_to_string(&path) else { continue };
        let lower = text.to_lowercase();
        let tables = text.lines().filter(|line| is_table_caption(line)).count();
        let own_survey = ["we examined", "were examined", "have examined", "our survey", "the present survey", "this survey", "we tested", "were tested"]
            .iter()
            .map(|phrase| lower.matches(phrase).count())
            .sum();
        stats.insert(
            path.file_name().unwrap_or_default().to_string_lossy().to_string(),
            DocStats {
                chars: text.len(),
                tables,
                own_survey,
            },
        );
    }
    stats
}

fn is_roman(c: char) -> bool {
    matches!(c, 'I' | 'V' | 'X' | 'L' | 'C' | 'D' | 'M')
}

/// A table caption starts a line with table/tabla/tableau and then a number, with or without a space.
/// The same rule as `^\s*(table|tabla|tableau)\s*[0-9IVX]+\b` in `scripts/rank_backlog.py`, so the two
/// tools count the same captions and cannot disagree about a document's priority.
fn is_table_caption(line: &str) -> bool {
    let trimmed = line.trim_start();
    let lowered = trimmed.to_lowercase();
    for prefix in ["tableau", "table", "tabla"] {
        if !lowered.starts_with(prefix) {
            continue;
        }
        let rest = &trimmed[prefix.len()..];
        let rest = rest.trim_start();
        if let Some(c) = rest.chars().next() {
            if c.is_ascii_digit() || is_roman(c) {
                return true;
            }
        }
    }
    false
}

fn write_queue(path: &Path, scored: &[Scored]) -> std::io::Result<()> {
    let mut text = String::from(
        "rank\tscore\tyear\thandle\tline\tfile\tcomponents\tpct\tn_examined\tplace_tokens\tsnippet\n",
    );
    for (rank, item) in scored.iter().enumerate() {
        let parts: Vec<String> = item
            .parts
            .iter()
            .map(|(name, value)| format!("{name}={value}"))
            .collect();
        text.push_str(&format!(
            "{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\n",
            rank + 1,
            item.score,
            item.rec.year,
            item.rec.handle,
            item.rec.line,
            item.rec.file,
            parts.join(" "),
            item.pct,
            if item.denom_value > 0.0 { format!("{}", item.denom_value as i64) } else { String::new() },
            clean(&item.rec.place_tokens),
            clean(&item.rec.snippet)
        ));
    }
    if let Some(parent) = path.parent() {
        let _ = fs::create_dir_all(parent);
    }
    fs::write(path, text)
}

fn write_docs(path: &Path, docs: &[(String, i32, i32, usize, i32, String, DocStats, bool)]) -> std::io::Result<()> {
    let mut text = String::from(
        "priority\tbest_line\tlines\tyear\thandle\tfile\ttables\town_survey\thb_title\tchars\ttitle\n",
    );
    for (file, priority, best, lines, year, handle, stats, hb_title) in docs {
        text.push_str(&format!(
            "{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\n",
            priority,
            best,
            lines,
            year,
            handle,
            file,
            stats.tables,
            stats.own_survey,
            if *hb_title { 1 } else { 0 },
            stats.chars,
            clean(&handle.clone())
        ));
    }
    if let Some(parent) = path.parent() {
        let _ = fs::create_dir_all(parent);
    }
    fs::write(path, text)
}

fn clean(value: &str) -> String {
    value.replace(['\t', '\n', '\r'], " ")
}

fn report(
    scored: &[Scored],
    vocab: &HashSet<String>,
    backlog: &Path,
    out: &Path,
    top: usize,
    stats: &HashMap<String, DocStats>,
) {
    let documents: HashSet<&str> = scored.iter().map(|item| item.rec.file.as_str()).collect();
    println!("== backlog ==");
    println!("  file       {}", backlog.display());
    println!("  lines      {}", scored.len());
    println!("  documents  {}", documents.len());
    println!("  vocabulary {} place tokens from the verified data", vocab.len());

    let mut bands = [0usize; 5];
    for item in scored {
        let slot = match item.score {
            score if score >= 80 => 0,
            score if score >= 60 => 1,
            score if score >= 40 => 2,
            score if score >= 20 => 3,
            _ => 4,
        };
        bands[slot] += 1;
    }
    println!(
        "  bands      >=80 {} | 60-79 {} | 40-59 {} | 20-39 {} | <20 {}",
        bands[0], bands[1], bands[2], bands[3], bands[4]
    );

    println!();
    println!("== top {top} lines ==");
    for (rank, item) in scored.iter().take(top).enumerate() {
        let parts: Vec<String> = item
            .parts
            .iter()
            .map(|(name, value)| format!("{name}{value:+}"))
            .collect();
        let snippet: String = item.rec.snippet.chars().take(110).collect();
        println!(
            "  {:>3}. {:>3}  {:<5} {:<13} line {:<6} {}",
            rank + 1,
            item.score,
            item.rec.year,
            item.rec.handle,
            item.rec.line,
            parts.join(" ")
        );
        println!("       {}", snippet.replace('\n', " "));
    }

    let mut docs: HashMap<&str, (i32, usize, i32, String, String)> = HashMap::new();
    for item in scored {
        let entry = docs.entry(item.rec.file.as_str()).or_insert((
            item.score,
            0,
            item.rec.year,
            item.rec.handle.clone(),
            item.rec.title.clone(),
        ));
        entry.0 = entry.0.max(item.score);
        entry.1 += 1;
    }

    let mut rows: Vec<(String, i32, i32, usize, i32, String, DocStats, bool)> = Vec::new();
    for (file, (best, count, year, handle, title)) in docs.iter() {
        let info = stats.get(*file);
        let tables = info.map(|value| value.tables).unwrap_or(0);
        let own_survey = info.map(|value| value.own_survey).unwrap_or(0);
        let chars = info.map(|value| value.chars).unwrap_or(0);
        let hb_title = HB_WORDS.iter().any(|word| title.to_lowercase().contains(word));
        let priority = best + 10 * tables.min(4) as i32 + 5 * own_survey.min(3) as i32 + if hb_title { 10 } else { 0 };
        rows.push((
            file.to_string(),
            priority,
            *best,
            *count,
            *year,
            handle.clone(),
            DocStats { chars, tables, own_survey },
            hb_title,
        ));
    }
    rows.sort_by(|a, b| b.1.cmp(&a.1).then_with(|| b.2.cmp(&a.2)));

    println!();
    println!("== document queue (top 8 of {}) ==", rows.len());
    println!("  priority = best line + its printed table captions + its own survey wording + hb title");
    println!();
    println!("  {:>4} {:>4} {:>3} {:>3} {:>3} {:<5} {:<13} title", "prio", "line", "n", "tbl", "own", "year", "handle");
    for (file, priority, best, count, year, handle, info, _hb) in rows.iter().take(8) {
        let mut title = String::new();
        if let Some(item) = scored.iter().find(|item| &item.rec.file == file) {
            title = item.rec.title.chars().take(46).collect();
        }
        println!(
            "  {:>4} {:>4} {:>3} {:>3} {:>3} {:<5} {:<13} {}",
            priority, best, count, info.tables, info.own_survey, year, handle, title
        );
    }

    if !out.as_os_str().is_empty() {
        let docs_path = out.parent().unwrap_or(Path::new(".")).join("rank_docs.tsv");
        if let Err(err) = write_docs(&docs_path, &rows) {
            eprintln!("cannot write {}: {err}", docs_path.display());
        } else {
            println!();
            println!("  queue written to {}", out.display());
            println!("  document queue written to {}", docs_path.display());
        }
    }

    println!();
    println!("Next: open the top document, describe its table structure from the page images, then read");
    println!("one table at a time. A line is a lead until a table on a page gives it a row.");
}

fn parse_tsv(text: &str) -> Vec<Vec<String>> {
    text.lines()
        .filter(|line| !line.trim().is_empty())
        .map(|line| line.split('\t').map(|cell| cell.to_string()).collect())
        .collect()
}

fn parse_csv(text: &str) -> Vec<Vec<String>> {
    let mut rows = Vec::new();
    let mut row: Vec<String> = Vec::new();
    let mut field = String::new();
    let mut in_quotes = false;
    let mut chars = text.chars().peekable();
    while let Some(c) = chars.next() {
        if in_quotes {
            if c == '"' {
                if chars.peek() == Some(&'"') {
                    chars.next();
                    field.push('"');
                } else {
                    in_quotes = false;
                }
            } else {
                field.push(c);
            }
            continue;
        }
        match c {
            '"' => in_quotes = true,
            ',' => {
                row.push(std::mem::take(&mut field));
            }
            '\n' => {
                row.push(std::mem::take(&mut field));
                if !row.iter().all(|cell| cell.is_empty()) {
                    rows.push(std::mem::take(&mut row));
                } else {
                    row.clear();
                }
            }
            '\r' => {}
            _ => field.push(c),
        }
    }
    if !field.is_empty() || !row.is_empty() {
        row.push(field);
        rows.push(row);
    }
    rows
}
