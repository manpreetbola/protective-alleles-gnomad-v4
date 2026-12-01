//! memstate: print where the archive campaign stands, from the files themselves.
//!
//! A session that starts cold loses the conversation but not the files. This reads the campaign plan, the
//! research log and the data directory, and prints one compact report: state table, last log lines, the
//! data inventory and the next steps. It is the boot step that replaces asking "where were we".
//!
//! Usage:
//!   memstate --repo <path-to-historical-surveys> [--tail 12] [--json]

use std::env;
use std::fs;
use std::path::{Path, PathBuf};

fn main() {
    let args: Vec<String> = env::args().skip(1).collect();
    let mut repo = String::from(".");
    let mut tail = 12usize;
    let mut as_json = false;
    let mut index = 0;
    while index < args.len() {
        match args[index].as_str() {
            "--repo" => {
                index += 1;
                repo = args.get(index).cloned().unwrap_or_default();
            }
            "--tail" => {
                index += 1;
                tail = args.get(index).and_then(|v| v.parse().ok()).unwrap_or(12);
            }
            "--json" => as_json = true,
            _ => {}
        }
        index += 1;
    }

    let root = PathBuf::from(&repo);
    let plan = root.join("PLAN.md");
    let log = root.join("docs").join("RESEARCH_LOG.md");
    let data_dir = root.join("data");

    let plan_text = fs::read_to_string(&plan).unwrap_or_default();
    let log_text = fs::read_to_string(&log).unwrap_or_default();

    let states = state_rows(&plan_text);
    let tail_lines = last_lines(&log_text, tail);
    let data_files = list_data(&data_dir);

    if as_json {
        println!("{{");
        println!("  \"repo\": {:?},", root.display().to_string());
        println!("  \"plan_present\": {},", !plan_text.is_empty());
        println!("  \"log_lines\": {},", log_text.lines().count());
        println!("  \"states\": [{}],", states
            .iter()
            .map(|(target, state)| format!("{{\"target\": {:?}, \"state\": {:?}}}", target, state))
            .collect::<Vec<_>>()
            .join(", "));
        println!("  \"data_files\": [{}],", data_files
            .iter()
            .map(|(name, rows)| format!("{{\"file\": {:?}, \"rows\": {}}}", name, rows))
            .collect::<Vec<_>>()
            .join(", "));
        println!("  \"recent\": [{}]", tail_lines
            .iter()
            .map(|line| format!("{:?}", line))
            .collect::<Vec<_>>()
            .join(", "));
        println!("}}");
        return;
    }

    println!("== campaign state ==");
    if states.is_empty() {
        println!("  no state table found in {}", plan.display());
    } else {
        for (target, state) in &states {
            println!("  {target:<34} {state}");
        }
    }

    println!();
    println!("== data on disk ==");
    if data_files.is_empty() {
        println!("  no data files");
    } else {
        let mut total = 0usize;
        for (name, rows) in &data_files {
            println!("  {name:<42} {rows:>4} rows");
            total += rows;
        }
        println!("  {:<42} {:>4} rows total", "all files", total);
    }

    println!();
    println!("== last {tail} log lines ==");
    for line in &tail_lines {
        println!("  {line}");
    }

    println!();
    println!("Next: read PLAN.md's \"next three steps\", then continue the lowest-numbered target that is not done.");
}

fn state_rows(plan: &str) -> Vec<(String, String)> {
    let mut rows = Vec::new();
    for line in plan.lines() {
        let trimmed = line.trim();
        if !trimmed.starts_with("| ") {
            continue;
        }
        let cells: Vec<&str> = trimmed.trim_matches('|').split('|').map(|c| c.trim()).collect();
        if cells.len() < 4 {
            continue;
        }
        // target rows have a leading number, a name, a description and a state
        let first = cells[0];
        if !first.chars().next().map(|c| c.is_ascii_digit()).unwrap_or(false) {
            continue;
        }
        let name: String = cells[1].chars().take(32).collect();
        let state: String = cells[3].chars().take(70).collect();
        rows.push((name, state));
    }
    rows
}

fn last_lines(text: &str, count: usize) -> Vec<String> {
    let mut lines: Vec<String> = text
        .lines()
        .filter(|line| line.trim_start().starts_with("- `"))
        .map(|line| line.trim_start_matches("- ").chars().take(190).collect())
        .collect();
    if lines.len() > count {
        lines = lines.split_off(lines.len() - count);
    }
    lines
}

fn list_data(dir: &Path) -> Vec<(String, usize)> {
    let mut files = Vec::new();
    let Ok(entries) = fs::read_dir(dir) else { return files };
    for entry in entries.flatten() {
        let path = entry.path();
        if path.extension().map(|e| e.eq_ignore_ascii_case("csv")).unwrap_or(false) {
            let rows = fs::read_to_string(&path)
                .map(|text| text.lines().count().saturating_sub(1))
                .unwrap_or(0);
            files.push((path.file_name().unwrap_or_default().to_string_lossy().to_string(), rows));
        }
    }
    files.sort();
    files
}
