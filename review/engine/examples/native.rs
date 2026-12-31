//! Runs the engine without a browser, for tests/test_review_engine.py.
//!
//! Reads one JSON object from standard input, `{"fonts": [path or null…], "calls": [[what, request]…]}`, with the fonts in
//! the order of the roles. Writes one answer on each line.

use std::io::{Read, Write};

use serde_json::Value;

fn main() -> Result<(), Box<dyn std::error::Error>> {
    let mut input = String::new();
    std::io::stdin().read_to_string(&mut input)?;
    let input: Value = serde_json::from_str(&input)?;
    let mut engine = unsong_lettering::Engine::default();
    for (role, path) in input["fonts"].as_array().into_iter().flatten().enumerate() {
        if let Some(path) = path.as_str() {
            engine.set_font(role, std::fs::read(path)?)?;
        }
    }
    let mut out = std::io::BufWriter::new(std::io::stdout().lock());
    for call in input["calls"].as_array().into_iter().flatten() {
        let what = u32::try_from(call[0].as_u64().unwrap_or(u64::MAX)).unwrap_or(u32::MAX);
        writeln!(out, "{}", engine.call(what, call[1].to_string().as_bytes()))?;
    }
    Ok(())
}
