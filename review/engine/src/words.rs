//! Words: reading them from the script, comparing them with it, and judging where lines break.

use serde_json::Value;

use crate::voice::Voice;

/// Marks a part of a Name that has no space after it.
pub const GLUE: char = '\u{2060}';
/// A word with this many hyphens and ellipses can be broken after any of them.
const LONG_NAME: usize = 4;
const SUPERSCRIPTS: &str = "⁰¹²³⁴⁵⁶⁷⁸⁹";

pub fn is_superscript(c: char) -> bool {
    SUPERSCRIPTS.contains(c)
}

pub fn plain_digit(c: char) -> char {
    SUPERSCRIPTS.chars().position(|s| s == c).map_or(c, |i| char::from(b'0' + i as u8))
}

pub fn is_hebrew(c: char) -> bool {
    ('\u{590}'..='\u{5ff}').contains(&c)
}

/// The notes ♩ to ♬, which letter_page.py draws in gold from a font of their own.
pub fn is_music(c: char) -> bool {
    ('\u{2669}'..='\u{266c}').contains(&c)
}

/// Python's \w.
fn is_word(c: char) -> bool {
    c.is_alphanumeric() || c == '_'
}

/// Where an item's words are in the script.
#[derive(Clone, PartialEq, Debug)]
pub struct Place {
    pub panel: i64,
    pub kind: String,
    pub index: usize,
}

fn text_of(entry: &Value) -> Option<&str> {
    entry.as_str().or_else(|| entry.get("text")?.as_str())
}

pub fn script_text<'a>(panels: &'a [Value], place: &Place) -> Option<&'a str> {
    let panel = panels.iter().find(|p| p.get("panel").and_then(Value::as_i64) == Some(place.panel))?;
    text_of(panel.get(&place.kind)?.as_array()?.get(place.index)?)
}

fn without_brackets(text: &str) -> &str {
    let text = text.trim();
    let text = text.strip_prefix('[').unwrap_or(text);
    text.strip_suffix(']').unwrap_or(text)
}

fn capitalised(word: &str) -> String {
    let mut out = String::with_capacity(word.len());
    let mut done = false;
    for c in word.to_lowercase().chars() {
        if !done && c.is_alphabetic() {
            out.extend(c.to_uppercase());
            done = true;
        } else {
            out.push(c);
        }
    }
    out
}

/// The words of one line of the script, in the capitals that its voice uses.
pub fn script_words(text: &str, voice: Voice, split: bool, stress: &[usize]) -> Vec<String> {
    let text = text.replace('\'', "’");
    let text = if voice == Voice::Telepathy { without_brackets(&text) } else { &text };
    // A slash in the script marks the end of a line of verse.
    let text = text.replace(" / ", " ");
    let words = text.split_whitespace().map(|word| match voice {
        Voice::Speech | Voice::Voiceover | Voice::Sfx => word.to_uppercase(),
        Voice::Uriel => capitalised(word),
        _ => word.to_owned(),
    });
    let words = words.enumerate().map(|(i, word)| if stress.contains(&i) { format!("*{word}*") } else { word });
    if !split {
        return words.collect();
    }
    let mut parts = Vec::new();
    for word in words {
        let cut = name_parts(&word);
        let last = cut.len().saturating_sub(1);
        parts.extend(cut.into_iter().enumerate().map(|(i, part)| if i < last { format!("{part}{GLUE}") } else { part }));
    }
    parts
}

/// Cut a long hyphenated Name after each hyphen or ellipsis. Other words stay whole.
fn name_parts(word: &str) -> Vec<String> {
    let is_mark = |c: &char| matches!(c, '-' | '…');
    if word.chars().filter(is_mark).count() < LONG_NAME {
        return vec![word.to_owned()];
    }
    let letters: Vec<char> = word.chars().collect();
    let (mut parts, mut at) = (Vec::new(), 0);
    while at < letters.len() {
        let first = at + usize::from(letters[at] == '…');
        let mut end = first;
        while end < letters.len() && !is_mark(&letters[end]) {
            end += 1;
        }
        if end == first {
            at += 1;
            continue;
        }
        end += usize::from(end < letters.len());
        parts.push(letters[at..end].iter().collect());
        at = end;
    }
    parts
}

/// Put words on one line. Parts of a Name join up without a space.
pub fn together(words: &[String]) -> String {
    let mut line = words.join(" ").replace("\u{2060} ", "");
    if line.ends_with(GLUE) {
        line.pop();
    }
    line
}

/// Break words into lines. The breaks must add up to the number of words.
pub fn broken(words: &[String], breaks: &[usize], shout: bool) -> Vec<String> {
    let mut start = 0;
    breaks
        .iter()
        .map(|count| {
            let end = (start + count).min(words.len());
            let line = together(&words[start.min(end)..end]);
            start = end;
            if shout { format!("*{line}*") } else { line }
        })
        .collect()
}

/// Every line of the page's script.
pub fn script_lines(panels: &[Value]) -> Vec<String> {
    let entries = |kind: &'static str| panels.iter().flat_map(move |p| p.get(kind).and_then(Value::as_array).into_iter().flatten());
    let spoken = entries("dialogue").filter_map(|entry| {
        let text = text_of(entry)?;
        Some(if entry.get("type").and_then(Value::as_str) == Some("telepathy") { without_brackets(text) } else { text }.to_owned())
    });
    spoken.chain(entries("captions").chain(entries("sfx")).filter_map(|entry| text_of(entry).map(str::to_owned))).collect()
}

/// Reduce a line to what must match between the page and the script.
pub fn plain(text: &str) -> String {
    let mut simple = String::with_capacity(text.len());
    for c in text.chars() {
        match c {
            '’' | '‘' => simple.push('\''),
            '“' | '”' => simple.push('"'),
            '…' => simple.push_str("..."),
            '–' | '—' => simple.push('-'),
            _ => simple.push(c),
        }
    }
    let simple = simple.replace("--", "-").replace(['*', '_', '{', '}', '♪'], "").replace(" / ", " ");
    // No spaces around an ellipsis, and single spaces elsewhere.
    let mut out = String::with_capacity(simple.len());
    let mut rest = simple.as_str();
    while let Some(at) = rest.find("...") {
        out.push_str(rest[..at].trim_end());
        out.push_str("...");
        rest = rest[at + 3..].trim_start();
    }
    out.push_str(rest);
    let spaced = out.split_whitespace().collect::<Vec<_>>().join(" ").to_uppercase();
    spaced.strip_suffix('.').map(str::to_owned).unwrap_or(spaced)
}

/// The lines as one text. A word broken at its hyphen is whole again.
pub fn joined(lines: &[String]) -> String {
    let text: Vec<char> = lines.join(" ").chars().collect();
    let at = |i: usize| text.get(i).copied().unwrap_or(' ');
    text.iter().enumerate().filter(|&(i, &c)| !(c == ' ' && i >= 2 && at(i - 1) == '-' && is_word(at(i - 2)) && is_word(at(i + 1)))).map(|(_, c)| c).collect()
}

fn ends_sentence(word: &str) -> bool {
    let word = word.strip_suffix(['”', '’', '"', '\'']).unwrap_or(word);
    word.ends_with(['.', '!', '?', '…'])
}

fn has_stop(word: &str) -> bool {
    word.contains(['.', '!', '?', '…'])
}

/// Whether these words, on one line, end with the first one to three words of a new sentence.
pub fn strands<S: AsRef<str>>(words: &[S]) -> bool {
    let mut words = words.iter().rev().map(AsRef::as_ref);
    for count in 0..4 {
        let Some(word) = words.next() else { return false };
        if count > 0 && ends_sentence(word) {
            return true;
        }
        if has_stop(word) || word.is_empty() || word.contains(char::is_whitespace) {
            return false;
        }
    }
    false
}

pub fn line_strands(line: &str) -> bool {
    strands(&line.split(' ').collect::<Vec<_>>())
}

/// How many lines before the last end at a pause, such as a sentence or a line of verse. Those breaks are usually meant.
pub fn pauses(lines: &[String]) -> usize {
    let before_last = lines.len().saturating_sub(1);
    lines[..before_last].iter().filter(|line| line.trim_end_matches(['”', '’', '"', '\'']).ends_with(['.', '!', '?', '…', ',', ';', ':', '–', '—'])).count()
}

pub fn opens_quote(line: &str) -> bool {
    let last = line.rsplit(' ').next().unwrap_or(line);
    let mut letters = last.chars();
    matches!(letters.next(), Some('“' | '‘')) && !letters.as_str().is_empty() && !letters.as_str().contains(['”', '’'])
}

/// Python's repr() of a text, which letter_page.py uses to name items.
pub fn repr(text: &str) -> String {
    let quote = if text.contains('\'') && !text.contains('"') { '"' } else { '\'' };
    let mut out = String::from(quote);
    for c in text.chars() {
        match c {
            '\n' => out.push_str("\\n"),
            '\r' => out.push_str("\\r"),
            '\t' => out.push_str("\\t"),
            '\\' => out.push_str("\\\\"),
            c if c == quote => out.extend(['\\', c]),
            GLUE => out.push_str("\\u2060"),
            c if c.is_control() => out.push_str(&if (c as u32) < 256 { format!("\\x{:02x}", c as u32) } else { format!("\\u{:04x}", c as u32) }),
            c => out.push(c),
        }
    }
    out.push(quote);
    out
}

#[cfg(test)]
mod tests {
    use super::*;

    fn words(text: &str) -> Vec<String> {
        text.split(' ').map(str::to_owned).collect()
    }

    #[test]
    fn plain_ignores_typography() {
        assert_eq!(plain("“It’s — *so* ”"), "\"IT'S - SO \"");
        assert_eq!(plain("Wait … what?"), "WAIT...WHAT?");
        assert_eq!(plain("The end."), "THE END");
        assert_eq!(plain("one / two"), "ONE TWO");
        assert_eq!(plain("{And} ♪ sing"), "AND SING");
    }

    #[test]
    fn names_break_after_hyphens() {
        assert_eq!(name_parts("ROS-AILE-KAPHILUTON-MIRAKOI-KALANI"), ["ROS-", "AILE-", "KAPHILUTON-", "MIRAKOI-", "KALANI"]);
        assert_eq!(name_parts("A-B…C-D-E"), ["A-", "B…", "C-", "D-", "E"]);
        assert_eq!(name_parts("WELL-KNOWN"), ["WELL-KNOWN"]);
        assert_eq!(name_parts("-----"), Vec::<String>::new());
    }

    #[test]
    fn glued_words_join() {
        let cut = script_words("say A-B-C-D-E now", Voice::Speech, true, &[]);
        assert_eq!(cut.len(), 7);
        assert_eq!(broken(&cut, &[3, 4], false), ["SAY A-B-", "C-D-E NOW"]);
    }

    #[test]
    fn stranded_sentences() {
        assert!(line_strands("It ended. Then"));
        assert!(line_strands("“It ended.” Then we all"));
        assert!(!line_strands("It ended. Then we all left"));
        assert!(!line_strands("It ended."));
        assert!(!line_strands("Then we"));
        assert!(strands(&words("Go! And so")));
    }

    #[test]
    fn uriel_capitals() {
        assert_eq!(script_words("i AM “busy”", Voice::Uriel, false, &[]), ["I", "Am", "“Busy”"]);
    }

    #[test]
    fn names_are_quoted_like_python() {
        assert_eq!(repr("it's"), "\"it's\"");
        assert_eq!(repr("it's \"x\""), "'it\\'s \"x\"'");
        assert_eq!(repr("a’b"), "'a’b'");
    }

    #[test]
    fn hyphenated_lines_join() {
        assert_eq!(joined(&["WELL-".into(), "KNOWN - YES".into()]), "WELL-KNOWN - YES");
    }
}
