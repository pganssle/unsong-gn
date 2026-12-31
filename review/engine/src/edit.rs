//! Changes a layout's text and leaves everything else in it exactly as it was, down to the spacing.
//!
//! The rules are in review/format/README.md. scripts/review_file.py follows them too, and layout-edit-cases.json tests both.

use std::ops::Range;

use serde_json::{Map, Value};

use crate::schema;

const MOST_CHANGES: usize = 2000;

/// Where one field of a JSON object is in the text.
struct Member {
    key: String,
    start: usize,
    value: Range<usize>,
}

/// Finds the parts of text that is already known to be valid JSON.
struct Scanner<'a> {
    text: &'a str,
    at: usize,
}

const BROKEN: &str = "The layout isn't valid JSON.";

impl<'a> Scanner<'a> {
    fn new(text: &'a str, at: usize) -> Self {
        Self { text, at }
    }

    fn peek(&self) -> Option<u8> {
        self.text.as_bytes().get(self.at).copied()
    }

    fn skip_space(&mut self) {
        while self.peek().is_some_and(|c| c.is_ascii_whitespace()) {
            self.at += 1;
        }
    }

    fn string(&mut self) {
        self.at += 1;
        while let Some(c) = self.peek() {
            self.at += 1;
            match c {
                b'\\' => self.at += 1,
                b'"' => return,
                _ => {}
            }
        }
    }

    /// Move past a whole value.
    fn value(&mut self) -> Range<usize> {
        let start = self.at;
        let mut depth = 0usize;
        while let Some(c) = self.peek() {
            match c {
                b'"' => self.string(),
                b'[' | b'{' => {
                    depth += 1;
                    self.at += 1;
                }
                b']' | b'}' if depth > 0 => {
                    depth -= 1;
                    self.at += 1;
                }
                b']' | b'}' | b',' if depth == 0 => break,
                c if depth == 0 && c.is_ascii_whitespace() => break,
                _ => {
                    self.at += 1;
                    if depth == 0 {
                        continue;
                    }
                }
            }
            if depth == 0 {
                break;
            }
        }
        start..self.at.min(self.text.len())
    }

    /// Move to the next entry of a list or object. False at its end.
    fn next(&mut self) -> bool {
        self.skip_space();
        if self.peek() == Some(b',') {
            self.at += 1;
            self.skip_space();
        }
        !matches!(self.peek(), None | Some(b']' | b'}'))
    }
}

/// Each value in the JSON list that starts here.
fn elements(text: &str, start: usize) -> Vec<Range<usize>> {
    let mut scanner = Scanner::new(text, start + 1);
    let mut found = Vec::new();
    while scanner.next() {
        found.push(scanner.value());
    }
    found
}

/// The fields of the JSON object that starts here.
fn members(text: &str, start: usize) -> Result<Vec<Member>, String> {
    let mut scanner = Scanner::new(text, start + 1);
    let mut found = Vec::new();
    while scanner.next() {
        let start = scanner.at;
        scanner.string();
        let key = serde_json::from_str(text.get(start..scanner.at).ok_or(BROKEN)?).map_err(|_| BROKEN)?;
        scanner.skip_space();
        scanner.at += 1; // the colon
        scanner.skip_space();
        found.push(Member { key, start, value: scanner.value() });
    }
    Ok(found)
}

/// JSON as Python writes it on one line, with a space after each comma and colon.
fn python_json(out: &mut String, value: &Value) {
    match value {
        Value::Array(list) => {
            out.push('[');
            for (i, value) in list.iter().enumerate() {
                out.push_str(if i > 0 { ", " } else { "" });
                python_json(out, value);
            }
            out.push(']');
        }
        Value::Object(map) => {
            out.push('{');
            for (i, (key, value)) in map.iter().enumerate() {
                out.push_str(if i > 0 { ", " } else { "" });
                crate::path::string(out, key);
                out.push_str(": ");
                python_json(out, value);
            }
            out.push('}');
        }
        other => out.push_str(&other.to_string()),
    }
}

fn compact(value: &Value) -> String {
    let mut out = String::new();
    python_json(&mut out, value);
    out
}

/// Whether two values mean the same to JSON's readers. 1 and 1.0 do.
fn same(a: &Value, b: &Value) -> bool {
    match (a, b) {
        (Value::Number(a), Value::Number(b)) => a == b || a.as_f64() == b.as_f64(),
        (Value::Array(a), Value::Array(b)) => a.len() == b.len() && a.iter().zip(b).all(|(a, b)| same(a, b)),
        (Value::Object(a), Value::Object(b)) => a.len() == b.len() && a.iter().all(|(key, a)| b.get(key).is_some_and(|b| same(a, b))),
        _ => a == b,
    }
}

/// What stands between two entries of a list or an object, going by the first two or by the start.
fn separator_in(text: &str, spans: &[Range<usize>]) -> String {
    match spans {
        [first, second, ..] => text[first.end..second.start].to_owned(),
        [first] if first.start > 1 => format!(",{}", &text[1..first.start]),
        _ => ", ".into(),
    }
}

/// Write a value. A list gets the spacing of the list in the example, and keeps the entries that are the same.
fn write_value(value: &Value, example: &str) -> String {
    let spans = if example.starts_with('[') { elements(example, 0) } else { Vec::new() };
    let (Value::Array(list), Some(first), Some(last)) = (value, spans.first(), spans.last()) else { return compact(value) };
    if list.is_empty() {
        return "[]".into();
    }
    let written: Vec<String> = list
        .iter()
        .enumerate()
        .map(|(i, entry)| {
            let old = spans.get(i).map(|span| &example[span.clone()]);
            match old.filter(|old| serde_json::from_str::<Value>(old).is_ok_and(|was| same(&was, entry))) {
                Some(old) => old.to_owned(),
                None => write_value(entry, &example[first.clone()]),
            }
        })
        .collect();
    format!("{}{}{}", &example[..first.start], written.join(&separator_in(example, &spans)), &example[last.end..])
}

fn text_of<'a>(text: &'a str, known: &[Member], name: &str) -> &'a str {
    known.iter().find(|m| m.key == name).map_or("", |m| &text[m.value.clone()])
}

/// What stands between the first name in an object and its value.
fn colon_of<'a>(text: &'a str, first: &Member) -> &'a str {
    let mut scanner = Scanner::new(text, first.start);
    scanner.string();
    &text[scanner.at..first.value.start]
}

fn spans_of(known: &[Member]) -> Vec<Range<usize>> {
    known.iter().map(|m| m.start..m.value.end).collect()
}

/// Change one field in the text of an object. A new one goes in front of the field `before`, or of the last one, so
/// that no other line changes. `examples` are fields with a list whose spacing a new list can take over.
fn set_field(text: &str, name: &str, value: &Value, examples: &[&str], before: &str) -> Result<String, String> {
    let known = members(text, 0)?;
    let example = || examples.iter().map(|example| text_of(text, &known, example)).find(|found| !found.is_empty()).unwrap_or("");
    let Some(place) = known.iter().position(|m| m.key == name) else {
        if value.is_null() {
            return Ok(text.to_owned());
        }
        let name = compact(&Value::from(name));
        let Some(last) = known.last() else { return Ok(format!("{{{name}: {}}}", write_value(value, example()))) };
        let after = known.iter().find(|m| m.key == before).unwrap_or(last).start;
        let separator = separator_in(text, &spans_of(&known));
        return Ok(format!("{}{name}{}{}{separator}{}", &text[..after], colon_of(text, &known[0]), write_value(value, example()), &text[after..]));
    };
    let old = &known[place];
    if value.is_null() {
        return Ok(match (known.get(place + 1), place.checked_sub(1)) {
            (Some(next), _) => format!("{}{}", &text[..old.start], &text[next.start..]),
            (None, Some(last)) => format!("{}{}", &text[..known[last].value.end], &text[old.value.end..]),
            (None, None) => "{}".into(),
        });
    }
    let written = &text[old.value.clone()];
    if serde_json::from_str::<Value>(written).is_ok_and(|was| same(&was, value)) {
        return Ok(text.to_owned());
    }
    let example = if written.starts_with('[') && !elements(written, 0).is_empty() { written } else { example() };
    Ok(format!("{}{}{}", &text[..old.value.start], write_value(value, example), &text[old.value.end..]))
}

/// Write a new item in the style of the first one in the file.
fn write_item(item: &Map<String, Value>, sibling: &str) -> Result<String, String> {
    let known = if sibling.contains('\n') { members(sibling, 0)? } else { Vec::new() };
    let (Some(first), Some(last)) = (known.first(), known.last()) else { return Ok(compact(&Value::Object(item.clone()))) };
    let (colon, example) = (colon_of(sibling, first), text_of(sibling, &known, "at"));
    let written: Vec<String> =
        item.iter().map(|(name, value)| format!("{}{colon}{}", compact(&Value::from(name.as_str())), write_value(value, example))).collect();
    Ok(format!("{}{}{}", &sibling[..first.start], written.join(&separator_in(sibling, &spans_of(&known))), &sibling[last.value.end..]))
}

enum Change<'a> {
    Fields(usize, &'a Map<String, Value>),
    Remove(usize),
    Insert(usize, Map<String, Value>),
    Layout(&'a Map<String, Value>),
}

fn read_change(change: &Value, count: usize) -> Result<Change<'_>, String> {
    let index = |name: &str, most: usize| {
        let at = change.get(name).and_then(Value::as_u64).and_then(|n| usize::try_from(n).ok()).ok_or_else(|| format!("A change has no usable \"{name}\"."))?;
        if at < most { Ok(at) } else { Err(format!("The layout has no item {at}.")) }
    };
    if let Some(fields) = change.get("layout").and_then(Value::as_object) {
        // Changing the art or the script page would make it a layout for something else.
        if let Some(name) = fields.keys().find(|name| !schema::is_changeable(name)) {
            return Err(format!("\"{name}\" can't be changed here."));
        }
        return Ok(Change::Layout(fields));
    }
    if let Some(item) = change.get("insert") {
        let fields = item.as_object().ok_or("An item must be an object.")?;
        let fields = fields.iter().filter(|(_, value)| !value.is_null()).map(|(name, value)| (name.clone(), value.clone())).collect();
        is_complete(&fields)?;
        return Ok(Change::Insert(index("at", count + 1)?, fields));
    }
    if change.get("remove").and_then(Value::as_bool) == Some(true) {
        return Ok(Change::Remove(index("index", count)?));
    }
    let fields = change.get("fields").and_then(Value::as_object).ok_or("A change has nothing to do.")?;
    Ok(Change::Fields(index("index", count)?, fields))
}

fn is_complete(item: &Map<String, Value>) -> Result<(), String> {
    let has = |name| item.get(name).is_some_and(|value| !value.is_null());
    if !has("voice") || !has("at") {
        return Err("An item would have no voice or no position.".into());
    }
    if has("lines") || has("from") { Ok(()) } else { Err("An item would have no words.".into()) }
}

fn merge(target: &mut Map<String, Value>, fields: &Map<String, Value>) {
    for (name, value) in fields {
        if value.is_null() {
            target.shift_remove(name);
        } else {
            target.insert(name.clone(), value.clone());
        }
    }
}

/// Make the changes in the text of a layout, and check that nothing else changed with them.
/// The indexes in the changes count the items as they are before any of them. The values aren't checked here: a field
/// that can't be used shows up as an error of its item in the next scene.
pub fn apply_changes(text: &str, changes: &[Value]) -> Result<String, String> {
    if changes.len() > MOST_CHANGES {
        return Err("There are too many changes.".into());
    }
    let mut wanted: Value = serde_json::from_str(text).map_err(|error| format!("The layout isn't valid JSON: {error}."))?;
    let count = wanted.get("items").and_then(Value::as_array).map(Vec::len).ok_or("The layout has no list of items.")?;
    let changes: Vec<Change> = changes.iter().map(|change| read_change(change, count)).collect::<Result<_, _>>()?;

    let start = text.find('{').ok_or(BROKEN)?;
    let place = members(text, start)?.into_iter().find(|m| m.key == "items").ok_or(BROKEN)?.value;
    let list = &text[place.clone()];
    if !list.starts_with('[') {
        return Err(BROKEN.into());
    }
    let mut result = format!("{}{}{}", &text[start..place.start], new_items(list, &changes, &mut wanted)?, &text[place.end..]);
    for change in &changes {
        if let Change::Layout(fields) = change {
            merge(wanted.as_object_mut().ok_or(BROKEN)?, fields);
            for (name, value) in *fields {
                result = set_field(&result, name, value, &["panels", "keep_clear"], "items")?;
            }
        }
    }
    result.insert_str(0, &text[..start]);
    let written: Value = serde_json::from_str(&result).map_err(|_| "The change could not be written cleanly.")?;
    if same(&written, &wanted) { Ok(result) } else { Err("The change could not be written cleanly.".into()) }
}

/// The text of the list of items after the changes. `wanted` gets the same changes as data.
fn new_items(list: &str, changes: &[Change], wanted: &mut Value) -> Result<String, String> {
    let spans = elements(list, 0);
    let items = wanted["items"].as_array_mut().filter(|items| items.len() == spans.len()).ok_or(BROKEN)?;
    let mut written: Vec<String> = spans.iter().map(|span| list[span.clone()].to_owned()).collect();
    let first = written.first().cloned().unwrap_or_default();
    let mut removed = vec![false; items.len()];
    let mut inserted: Vec<Vec<&Map<String, Value>>> = vec![Vec::new(); items.len() + 1];
    let mut changed = vec![false; items.len()];
    for change in changes {
        match change {
            Change::Remove(index) => removed[*index] = true,
            Change::Insert(index, item) => inserted[*index].push(item),
            Change::Fields(index, fields) => {
                changed[*index] = true;
                merge(items[*index].as_object_mut().ok_or("An item isn't an object.")?, fields);
                for (name, value) in *fields {
                    written[*index] = set_field(&written[*index], name, value, &["at"], "tail")?;
                }
            }
            Change::Layout(_) => {}
        }
    }
    for (index, item) in items.iter().enumerate().filter(|(index, _)| changed[*index] && !removed[*index]) {
        is_complete(item.as_object().ok_or("An item isn't an object.")?).map_err(|error| format!("Item {index}: {error}"))?;
    }
    // Each entry comes with what stood in front of it in the file, if anything did.
    let separator = if spans.is_empty() { ", ".into() } else { separator_in(list, &spans) };
    let mut entries: Vec<(&str, String)> = Vec::new();
    let mut data = Vec::new();
    let mut old = std::mem::take(items).into_iter().zip(written);
    for (index, new) in inserted.iter().enumerate() {
        for item in new {
            entries.push((&separator, write_item(item, &first)?));
            data.push(Value::Object((*item).clone()));
        }
        if let Some((item, text)) = old.next().filter(|_| !removed[index]) {
            entries.push((index.checked_sub(1).map_or(&separator, |before| &list[spans[before].end..spans[index].start]), text));
            data.push(item);
        }
    }
    *items = data;
    if entries.is_empty() {
        return Ok(if spans.is_empty() { list.to_owned() } else { "[]".into() });
    }
    let mut out = spans.first().map_or("[", |span| &list[..span.start]).to_owned();
    for (i, (gap, text)) in entries.iter().enumerate() {
        out.push_str(if i > 0 { gap } else { "" });
        out.push_str(text);
    }
    out.push_str(spans.last().map_or("]", |span| &list[span.end..]));
    Ok(out)
}

#[cfg(test)]
mod tests {
    use serde_json::json;

    use super::*;

    const TEXT: &str = r#"{
  "art": "a.png",
  "panels": [
    [1, 2,  3, 4],
    [5,6,7,8]
  ],
  "items": [
    {"voice": "speech", "at": [600, 300], "lines": ["HELLO"], "tail": [640,480]},
    {"voice": "caption",  "at":[1, 2], "lines": ["Hi", "there"]}
  ]
}
"#;

    fn apply(changes: Value) -> String {
        apply_changes(TEXT, changes.as_array().unwrap()).unwrap()
    }

    #[test]
    fn follows_the_shared_cases() {
        let cases: Value = serde_json::from_str(include_str!("../../format/layout-edit-cases.json")).unwrap();
        for case in cases.as_array().unwrap() {
            let result = apply_changes(case["text"].as_str().unwrap(), case["changes"].as_array().unwrap());
            match case["expected"].as_str() {
                Some(expected) => assert_eq!(result.as_deref(), Ok(expected), "{}", case["name"]),
                None => assert!(result.is_err(), "{}", case["name"]),
            }
        }
    }

    #[test]
    fn no_change_keeps_the_text() {
        assert_eq!(apply(json!([])), TEXT);
        assert_eq!(apply(json!([{"index": 0, "fields": {"at": [600.0, 300]}}])), TEXT);
    }

    #[test]
    fn a_change_touches_only_its_value() {
        assert_eq!(apply(json!([{"index": 1, "fields": {"at": [5, 6]}}])), TEXT.replace("\"at\":[1, 2]", "\"at\":[5, 6]"));
        assert_eq!(apply(json!([{"index": 0, "fields": {"bend": 0.5}}])), TEXT.replace("\"tail\"", "\"bend\": 0.5, \"tail\""));
        assert_eq!(apply(json!([{"index": 0, "fields": {"tail": null}}])), TEXT.replace(", \"tail\": [640,480]", ""));
    }

    #[test]
    fn boxes_that_stay_keep_their_spacing() {
        let changed = apply(json!([{"layout": {"panels": [[1, 2, 3, 4], [9, 9, 9, 9], [5, 6, 7, 8]]}}]));
        assert!(changed.contains("[1, 2,  3, 4],\n    [9, 9, 9, 9],\n    [5, 6, 7, 8]\n"), "{changed}");
    }

    #[test]
    fn indexes_count_the_items_before_the_changes() {
        let new = json!({"voice": "sfx", "at": [1, 1], "lines": ["BANG"]});
        let changed = apply(json!([{"index": 0, "remove": true}, {"insert": new, "at": 2}, {"insert": new, "at": 0}, {"index": 1, "fields": {"size": 40}}]));
        let after: Value = serde_json::from_str(&changed).unwrap();
        let voices: Vec<&str> = after["items"].as_array().unwrap().iter().map(|i| i["voice"].as_str().unwrap()).collect();
        assert_eq!(voices, ["sfx", "caption", "sfx"]);
        assert_eq!(after["items"][1]["size"], 40);
    }

    #[test]
    fn everything_can_go() {
        let changed = apply(json!([{"index": 0, "remove": true}, {"index": 1, "remove": true}]));
        assert_eq!(serde_json::from_str::<Value>(&changed).unwrap()["items"], json!([]));
    }

    #[test]
    fn bad_changes_are_refused() {
        for change in [
            json!({"index": 9, "remove": true}),
            json!({"index": 0, "fields": {"at": null}}),
            json!({"index": 0, "fields": {"lines": null}}),
            json!({"layout": {"art": "../../secret.png"}}),
            json!({"insert": {"voice": "speech"}, "at": 0}),
            json!({}),
            json!(3),
        ] {
            assert!(apply_changes(TEXT, std::slice::from_ref(&change)).is_err(), "{change}");
        }
        assert!(apply_changes("{", &[]).is_err());
        assert!(apply_changes("[]", &[]).is_err());
        assert!(apply_changes("{\"items\": 3}", &[]).is_err());
    }
}
