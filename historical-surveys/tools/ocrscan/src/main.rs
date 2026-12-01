//! ocrscan: walk a corpus of OCR text files and report the places where a measurement might be.
//!
//! Built for the archive campaign. The harvest downloads thousands of OCR texts from institutional
//! repositories; this reads them back fast and prints, per file, the lines that carry a term or a
//! printed numeric quantity. No dependencies, so it compiles in seconds and runs anywhere.
//!
//! Usage:
//!   ocrscan --dir corpus --terms sickle,thalassaemia --numeric --out hits.tsv

use std::env;
use std::fs;
use std::io::Write;
use std::path::{Path, PathBuf};

#[derive(Default)]
struct Options {
    dir: String,
    terms: Vec<String>,
    numeric: bool,
    out: Option<String>,
    min_len: usize,
    max_per_file: usize,
}

fn parse_args() -> Options {
    let mut options = Options {
        min_len: 12,
        max_per_file: 25,
        ..Default::default()
    };
    let args: Vec<String> = env::args().skip(1).collect();
    let mut index = 0;
    while index < args.len() {
        match args[index].as_str() {
            "--dir" => {
                index += 1;
                options.dir = args.get(index).cloned().unwrap_or_default();
            }
            "--terms" => {
                index += 1;
                options.terms = args
                    .get(index)
                    .cloned()
                    .unwrap_or_default()
                    .split(',')
                    .map(|term| term.trim().to_lowercase())
                    .filter(|term| !term.is_empty())
                    .collect();
            }
            "--numeric" => options.numeric = true,
            "--out" => {
                index += 1;
                options.out = args.get(index).cloned();
            }
            "--min-len" => {
                index += 1;
                options.min_len = args.get(index).and_then(|v| v.parse().ok()).unwrap_or(12);
            }
            "--max-per-file" => {
                index += 1;
                options.max_per_file = args.get(index).and_then(|v| v.parse().ok()).unwrap_or(25);
            }
            _ => {}
        }
        index += 1;
    }
    options
}

fn collect_text_files(root: &Path, out: &mut Vec<PathBuf>) {
    let Ok(entries) = fs::read_dir(root) else { return };
    for entry in entries.flatten() {
        let path = entry.path();
        if path.is_dir() {
            collect_text_files(&path, out);
        } else if let Some(extension) = path.extension() {
            if extension.eq_ignore_ascii_case("txt") {
                out.push(path);
            }
        }
    }
}

/// A printed measurement is a number followed by a percent sign, a word like "per cent", or a
/// fraction-of-total phrase. The point is to surface candidates, not to decide what they mean.
fn carries_measurement(line: &str) -> bool {
    let lower = line.to_lowercase();
    if lower.contains('%') || lower.contains("per cent") || lower.contains("per 1000") {
        return true;
    }
    let words: Vec<&str> = lower.split_whitespace().collect();
    let mut digits = 0;
    for word in words.iter() {
        if word.chars().any(|c| c.is_ascii_digit()) {
            digits += 1;
        }
    }
    digits >= 2 && (lower.contains("examined") || lower.contains("tested") || lower.contains("cases")
        || lower.contains("survey") || lower.contains("carriers") || lower.contains("samples"))
}

fn main() {
    let options = parse_args();
    if options.dir.is_empty() {
        eprintln!("usage: ocrscan --dir <corpus> [--terms a,b] [--numeric] [--out hits.tsv]");
        std::process::exit(2);
    }

    let mut files = Vec::new();
    collect_text_files(Path::new(&options.dir), &mut files);
    files.sort();

    let mut rows: Vec<(String, usize, String, String)> = Vec::new();
    let mut scanned_bytes: u64 = 0;

    for path in &files {
        let Ok(text) = fs::read_to_string(path) else { continue };
        scanned_bytes += text.len() as u64;
        let relative = path
            .strip_prefix(&options.dir)
            .unwrap_or(path)
            .to_string_lossy()
            .replace('\\', "/");
        let mut kept = 0;
        for (number, line) in text.lines().enumerate() {
            if kept >= options.max_per_file {
                break;
            }
            let trimmed = line.trim();
            if trimmed.len() < options.min_len {
                continue;
            }
            let lower = trimmed.to_lowercase();
            let term_hit = options.terms.iter().find(|term| lower.contains(term.as_str()));
            let numeric_hit = options.numeric && carries_measurement(trimmed);
            if term_hit.is_none() && !numeric_hit {
                continue;
            }
            let kind = match (term_hit.is_some(), numeric_hit) {
                (true, true) => "term+number",
                (true, false) => "term",
                _ => "number",
            };
            let mut snippet: String = trimmed.chars().take(320).collect();
            snippet = snippet.replace('\t', " ");
            rows.push((relative.clone(), number + 1, kind.to_string(), snippet));
            kept += 1;
        }
    }

    let destination: Box<dyn Write> = match options.out.as_deref() {
        Some(path) => Box::new(fs::File::create(path).expect("could not create output file")),
        None => Box::new(std::io::stdout()),
    };
    let mut writer = std::io::BufWriter::new(destination);
    writeln!(writer, "file\tline\tkind\tsnippet").ok();
    for (file, line, kind, snippet) in &rows {
        writeln!(writer, "{file}\t{line}\t{kind}\t{snippet}").ok();
    }
    writer.flush().ok();

    eprintln!(
        "scanned {} files, {} bytes, {} hits",
        files.len(),
        scanned_bytes,
        rows.len()
    );
}
