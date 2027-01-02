//! Describes a whole page: every item, what to paint, and what letter_page.py would say about it.
//!
//! Dragging one item asks for a new scene for every frame, so anything that didn't change is kept. Items and groups have
//! numbers, and the caller only gets the contents of a number that it hasn't seen.

use std::collections::HashMap;
use std::rc::Rc;

use serde_json::Value;

use crate::draw::{self, Placed};
use crate::font::{Fonts, Role};
use crate::item::{FURTHEST, Item};
use crate::measure::{self, Block};
use crate::path::{self, Bounds, Point};
use crate::voice::{PAGE_WIDTH, Voice};
use crate::words;

/// Least distance between two boxes.
const GAP: f64 = 14.0;
/// Least distance between a box and a panel line, unless the box clearly crosses it.
const BORDER_GAP: f64 = 16.0;
const LONGEST_TAIL: f64 = 260.0;
const MOST_ITEMS: usize = 300;
/// Bytes of words on a page. A full one has about two thousand.
const MOST_TEXT: usize = 60_000;
/// Old versions of items that are kept, for example for the frames of a drag.
const MOST_KEPT: usize = 600;

/// An item with everything that only depends on itself.
pub struct Built {
    id: u32,
    item: Item,
    block: Rc<Block>,
    placed: Placed,
    name: String,
    json: String,
    problems: Vec<String>,
    /// Characters that the font lacks and other faults that need no other item.
    notes: Vec<String>,
    stranded: Vec<String>,
}

struct Group {
    id: u32,
    ops: String,
}

#[derive(Default)]
pub struct Scenes {
    items: HashMap<String, Rc<Built>>,
    blocks: HashMap<String, Rc<Block>>,
    groups: HashMap<Vec<u32>, Rc<Group>>,
    next: u32,
}

struct Note {
    text: String,
    items: Vec<usize>,
}

fn overlap(a: Bounds, b: Bounds, gap: f64) -> bool {
    a[0] < b[2] + gap && b[0] < a[2] + gap && a[1] < b[3] + gap && b[1] < a[3] + gap
}

fn is_box(value: &Value) -> Option<Bounds> {
    let list = value.as_array().filter(|list| list.len() == 4)?;
    let mut out = [0.0; 4];
    for (place, value) in out.iter_mut().zip(list) {
        *place = value.as_f64().filter(|n| n.is_finite())?.clamp(-FURTHEST, FURTHEST);
    }
    Some(out)
}

fn boxes(layout: &Value, name: &str) -> Vec<Bounds> {
    layout.get(name).and_then(Value::as_array).into_iter().flatten().take(1000).filter_map(is_box).collect()
}

fn python_list(values: impl IntoIterator<Item = String>) -> String {
    format!("[{}]", values.into_iter().collect::<Vec<_>>().join(", "))
}

impl Built {
    fn new(fonts: &mut Fonts, blocks: &mut HashMap<String, Rc<Block>>, id: u32, value: &Value, panels: Option<&[Value]>) -> Self {
        let mut item = Item::read(value, panels);
        let mut suggested = None;
        if item.needs_breaks {
            suggested = measure::first_breaks(fonts, &item);
            item.breaks = suggested.clone().unwrap_or_else(|| vec![item.script_words.len()]);
            item.break_script();
        }
        // Moving an item doesn't change its words, so they are measured once for all its places.
        let key = format!("{:?}{:?}{:?}{:?}{:?}{:?}", item.voice, item.size, item.lead, item.tracking, item.frame.is_some(), item.lines);
        let block = blocks.entry(key).or_insert_with(|| Rc::new(Block::new(fonts, &item))).clone();
        if block.unpaired {
            item.errors.push("a star or underscore has no partner".into());
        }
        let suggested = suggested.or_else(|| block.better_breaks.clone().filter(|_| !item.split));
        let placed = Placed::new(fonts, &item, &block);
        let name = item.name();
        let mut built = Self { id, name, json: String::new(), problems: Vec::new(), notes: Vec::new(), stranded: Vec::new(), item, block, placed };
        built.find_problems(fonts);
        built.find_notes();
        built.json = built.describe(suggested.as_deref());
        built
    }

    fn find_problems(&mut self, fonts: &Fonts) {
        let (item, name) = (&self.item, &self.name);
        self.problems.extend(item.errors.iter().map(|error| format!("{name}: {error}")));
        let info = item.voice.info();
        let mut text = item.lines.concat();
        if info.small_caps || (item.voice.is_comic() && !item.lowercase) {
            text = text.to_uppercase();
        }
        let accent = info.accent.unwrap_or(info.regular);
        let known = |c: char| {
            (fonts.has(info.regular, c) && fonts.has(accent, c))
                || fonts.has(Role::Hebrew, c)
                || fonts.has(Role::Music, c)
                || (item.voice == Voice::Sfx && item.lowercase && fonts.has(Role::SfxLower, c))
        };
        if fonts.is_loaded(info.regular) {
            let mut missing: Vec<char> = text.chars().map(words::plain_digit).filter(|c| !"*_{}".contains(*c) && !known(*c)).collect();
            missing.sort_unstable();
            missing.dedup();
            if !missing.is_empty() {
                self.problems.push(format!("{name}: missing from the font: {}", python_list(missing.into_iter().map(|c| words::repr(&c.to_string())))));
            }
        }
        if item.voice == Voice::Telepathy && item.room.is_none() && item.frame.is_none() {
            self.problems.push(format!("{name}: needs a room or a frame"));
        }
        if !self.block.fits(item) {
            self.problems.push(format!("{name}: the words don't fit in its bubble"));
        }
        if let Some([x0, y0, x1, y1]) = item.room {
            let away = |at: f64, low: f64, high: f64, size: f64, pad: f64| (at - (low + high) / 2.0).abs() + size / 2.0 + pad > (high - low) / 2.0;
            if away(item.at[0], x0, x1, self.block.width, item.padding()[0]) || away(item.at[1], y0, y1, self.block.height, item.padding()[1]) {
                self.problems.push(format!("{name}: doesn't fit inside its frame"));
            }
        }
    }

    fn find_notes(&mut self) {
        let (item, name) = (&self.item, &self.name);
        let before_last = item.lines.len() - 1;
        self.stranded.extend(
            item.lines[..before_last]
                .iter()
                .filter(|line| words::line_strands(line))
                .map(|line| format!("{name}: a new sentence starts at the end of the line {}", words::repr(line))),
        );
        if let Some(breaks) = &self.block.better_breaks {
            self.notes.push(format!("{name}: its lines are uneven; \"breaks\": {} would be more even", python_list(breaks.iter().map(usize::to_string))));
        }
    }

    /// How far a tail reaches beyond the box of its item.
    fn tail_length(&self, tip: Point) -> f64 {
        let [x0, y0, x1, y1] = self.placed.outer;
        (tip[0] - tip[0].max(x0).min(x1)).hypot(tip[1] - tip[1].max(y0).min(y1))
    }

    fn describe(&self, suggested: Option<&[usize]>) -> String {
        let Self { item, block, placed, .. } = self;
        let mut out = String::with_capacity(1024);
        out.push_str("{\"name\":");
        path::string(&mut out, &self.name);
        out.push_str(&format!(",\"voice\":\"{}\",\"shape\":\"{}\",\"box\":", item.voice.info().name, placed.shape));
        path::numbers(&mut out, &placed.outer);
        out.push_str(",\"outline\":\"");
        out.push_str(&placed.outline);
        out.push_str("\",\"centre\":");
        path::numbers(&mut out, &placed.centre);
        out.push_str(",\"radii\":");
        if placed.shape == "balloon" {
            path::numbers(&mut out, &placed.radii)
        } else {
            out.push_str("null")
        }
        out.push_str(",\"lines\":");
        path::strings(&mut out, &item.lines);
        out.push_str(",\"widths\":");
        path::list(&mut out, &block.lines, |out, line| path::number(out, line.width));
        out.push_str(",\"scriptWords\":");
        path::strings(&mut out, &item.script_words);
        let whole = |out: &mut String, n: &usize| out.push_str(&n.to_string());
        out.push_str(",\"breaks\":");
        if item.from.is_some() && !item.breaks.is_empty() {
            path::list(&mut out, &item.breaks, whole)
        } else {
            out.push_str("null")
        }
        for (name, value) in [("size", block.size), ("lead", block.lead), ("tracking", item.tracking()), ("bend", item.bend())] {
            out.push_str(&format!(",\"{name}\":"));
            path::number(&mut out, value);
        }
        out.push_str(",\"least\":");
        path::numbers(&mut out, &block.least_bubble(item));
        out.push_str(",\"roomy\":");
        out.push_str(if block.roomy(item) { "true" } else { "false" });
        out.push_str(",\"extent\":");
        path::numbers(&mut out, &[block.width, block.height]);
        out.push_str(",\"tails\":");
        path::list(&mut out, &placed.tails, |out, tail| {
            for (name, point) in [("{\"tip\":", tail.tip), (",\"root\":", tail.root), (",\"control\":", tail.control)] {
                out.push_str(name);
                path::numbers(out, &point);
            }
            out.push_str(",\"width\":");
            path::number(out, tail.width);
            out.push_str(",\"length\":");
            path::number(out, self.tail_length(tail.tip));
            out.push('}');
        });
        out.push_str(",\"error\":");
        if item.errors.is_empty() {
            out.push_str("null")
        } else {
            path::string(&mut out, &item.errors.join("; "))
        }
        out.push_str(",\"suggestedBreaks\":");
        match suggested {
            Some(breaks) => path::list(&mut out, breaks, whole),
            None => out.push_str("null"),
        }
        out.push_str(",\"unsupported\":");
        path::strings(&mut out, &item.unsupported);
        out.push('}');
        out
    }
}

impl Scenes {
    /// Forget everything, because the fonts changed. The numbers go on, so that nobody confuses old and new.
    pub fn clear(&mut self) {
        self.items.clear();
        self.blocks.clear();
        self.groups.clear();
    }

    /// Everything about a page. With `all`, the caller gets every part and not only the new ones.
    pub fn scene(&mut self, fonts: &mut Fonts, request: &Value) -> Result<String, String> {
        let layout = request.get("layout").filter(|l| l.is_object()).ok_or("There is no layout.")?;
        let entries = layout.get("items").and_then(Value::as_array).ok_or("The layout has no list of items.")?;
        if entries.len() > MOST_ITEMS {
            return Err(format!("The layout has more than {MOST_ITEMS} items."));
        }
        let panels = request.get("script").and_then(Value::as_array).map(Vec::as_slice);
        let height = request.get("height").and_then(Value::as_f64).filter(|h| *h > 0.0).unwrap_or(3072.0);
        let all = request.get("all").and_then(Value::as_bool).unwrap_or(false);
        let first_new = self.next;

        let mut built: Vec<Rc<Built>> = Vec::with_capacity(entries.len());
        let mut text = 0;
        for value in entries {
            let item = self.build(fonts, value, panels);
            text += item.item.lines.iter().map(String::len).sum::<usize>();
            built.push(item);
            if text > MOST_TEXT {
                return Err("The layout has too many words.".into());
            }
        }
        let groups = self.group(fonts, &built);
        let mut out = String::with_capacity(4096);
        let is_new = |id: u32| all || id >= first_new;
        out.push_str("{\"items\":");
        path::list(&mut out, &built, |out, b| out.push_str(&b.id.to_string()));
        out.push_str(",\"groups\":");
        path::list(&mut out, &groups, |out, (group, _)| out.push_str(&group.id.to_string()));
        out.push_str(",\"fresh\":{");
        let mut first = true;
        let mut done = Vec::new();
        let mut add = |out: &mut String, id: u32, write: &dyn Fn(&mut String)| {
            if is_new(id) && !done.contains(&id) {
                out.push_str(if std::mem::take(&mut first) { "\"" } else { ",\"" });
                out.push_str(&format!("{id}\":"));
                write(out);
                done.push(id);
            }
        };
        for b in &built {
            add(&mut out, b.id, &|out| out.push_str(&b.json));
        }
        for (group, _) in &groups {
            add(&mut out, group.id, &|out| {
                out.push('[');
                out.push_str(&group.ops);
                out.push(']');
            });
        }
        out.push_str("},\"members\":");
        path::list(&mut out, &groups, |out, (_, members)| path::list(out, members, |out, i| out.push_str(&i.to_string())));
        let write_note = |out: &mut String, note: &Note| {
            out.push_str("{\"text\":");
            path::string(out, &note.text);
            out.push_str(",\"items\":");
            path::list(out, &note.items, |out, i| out.push_str(&i.to_string()));
            out.push('}');
        };
        out.push_str(",\"problems\":");
        path::list(&mut out, &problems(layout, panels, &built, height), write_note);
        out.push_str(",\"advisories\":");
        path::list(&mut out, &advisories(layout, &built), write_note);
        // Tell the caller when numbers that aren't part of this scene will never come back.
        let full = self.items.len() + self.groups.len() > MOST_KEPT;
        if full {
            self.items.retain(|_, item| built.iter().any(|b| b.id == item.id));
            self.groups.retain(|_, group| groups.iter().any(|(g, _)| g.id == group.id));
            self.blocks.retain(|_, block| built.iter().any(|b| Rc::ptr_eq(&b.block, block)));
        }
        out.push_str(&format!(",\"forget\":{full}}}"));
        Ok(out)
    }

    fn build(&mut self, fonts: &mut Fonts, value: &Value, panels: Option<&[Value]>) -> Rc<Built> {
        // The script line is part of the key, because the words come from there.
        let place = value.get("from").and_then(Value::as_array).and_then(|from| {
            let [panel, kind, index] = from.as_slice() else { return None };
            let place = words::Place { panel: panel.as_i64()?, kind: kind.as_str()?.to_owned(), index: usize::try_from(index.as_u64()?).ok()? };
            words::script_text(panels?, &place)
        });
        let mut key = value.to_string();
        key.push_str(if panels.is_some() { "\n+" } else { "\n-" });
        key.push_str(place.unwrap_or("\n"));
        if let Some(found) = self.items.get(&key) {
            return found.clone();
        }
        let built = Rc::new(Built::new(fonts, &mut self.blocks, self.next, value, panels));
        self.next += 1;
        self.items.insert(key, built.clone());
        built
    }

    /// What to paint, in order. Joined balloons are painted together, in the place of the first one.
    fn group(&mut self, fonts: &mut Fonts, built: &[Rc<Built>]) -> Vec<(Rc<Group>, Vec<usize>)> {
        let mut out = Vec::with_capacity(built.len());
        for (i, first) in built.iter().enumerate() {
            let members = match first.item.group() {
                None => vec![i],
                Some(name) => {
                    let all: Vec<usize> = (0..built.len()).filter(|k| built[*k].item.group() == Some(name)).collect();
                    if all[0] != i {
                        continue;
                    }
                    all
                }
            };
            let key: Vec<u32> = members.iter().map(|k| built[*k].id).collect();
            if !self.groups.contains_key(&key) {
                let mut ops = if first.item.group().is_some() {
                    draw::draw_joined(fonts, &members.iter().map(|k| (&built[*k].item, &*built[*k].block, &built[*k].placed)).collect::<Vec<_>>())
                } else {
                    first.placed.draw(fonts, &first.item, &first.block)
                };
                ops.behind(members.iter().flat_map(|k| &built[*k].item.behind));
                self.groups.insert(key.clone(), Rc::new(Group { id: self.next, ops: ops.into_text() }));
                self.next += 1;
            }
            out.push((self.groups[&key].clone(), members));
        }
        out
    }
}

/// Reasons for letter_page.py to refuse the page.
fn problems(layout: &Value, panels: Option<&[Value]>, built: &[Rc<Built>], height: f64) -> Vec<Note> {
    let keep_clear = boxes(layout, "keep_clear");
    let mut found = Vec::new();
    for (i, b) in built.iter().enumerate() {
        let outer = b.placed.outer;
        found.extend(b.problems.iter().map(|text| Note { text: text.clone(), items: vec![i] }));
        if !(outer[0] >= 0.0 && outer[1] >= 0.0 && outer[2] <= PAGE_WIDTH && outer[3] <= height) {
            found.push(Note { text: format!("{}: runs off the page", b.name), items: vec![i] });
        }
        found.extend(
            keep_clear
                .iter()
                .filter(|clear| overlap(outer, **clear, 0.0) && !b.item.behind.iter().any(|shape| overlap(path::bounds(shape), **clear, 0.0)))
                .map(|clear| {
                    let [x0, y0, x1, y1] = clear.map(f64::round_ties_even);
                    Note { text: format!("{}: covers ({x0}, {y0}, {x1}, {y1}), which must stay clear", b.name), items: vec![i] }
                }),
        );
    }
    for (i, b) in built.iter().enumerate().filter(|(_, b)| !b.item.tail_behind && !b.placed.checked.is_empty()) {
        let reach = path::bounds(&b.placed.checked);
        for (k, other) in built.iter().enumerate().filter(|(k, _)| *k != i) {
            let together = b.item.join.is_some() && b.item.join == other.item.join;
            let outer = other.placed.outer;
            if !together && overlap(reach, outer, 4.0) && b.placed.checked.iter().any(|[x, y]| overlap([*x, *y, *x, *y], outer, 4.0)) {
                found.push(Note { text: format!("the tail of {} touches {}", b.name, other.name), items: vec![i, k] });
            }
        }
    }
    if let Some(panels) = panels.filter(|_| layout.get("script").is_some_and(|s| !s.is_null())) {
        found.extend(compare_script(layout, panels, built));
    }
    found
}

fn compare_script(layout: &Value, panels: &[Value], built: &[Rc<Built>]) -> Vec<Note> {
    // In the order that they first appear, with how often they do and which items they are.
    #[derive(Default)]
    struct Count {
        order: Vec<String>,
        times: HashMap<String, (usize, Vec<usize>)>,
    }
    impl Count {
        fn add(&mut self, text: String, item: Option<usize>) {
            let entry = self.times.entry(text.clone()).or_insert_with(|| {
                self.order.push(text);
                (0, Vec::new())
            });
            entry.0 += 1;
            entry.1.extend(item);
        }
        fn beyond(&self, other: &Self) -> impl Iterator<Item = (&String, &Vec<usize>)> {
            self.order.iter().filter(|text| self.times[*text].0 > other.times.get(*text).map_or(0, |t| t.0)).map(|text| (text, &self.times[text].1))
        }
    }
    let (mut wanted, mut got) = (Count::default(), Count::default());
    for line in words::script_lines(panels) {
        wanted.add(words::plain(&line), None);
    }
    let own = built.iter().enumerate().map(|(i, b)| (b.item.stands_for.clone().unwrap_or_else(|| words::joined(&b.item.lines)), Some(i)));
    let elsewhere = layout.get("elsewhere").and_then(Value::as_array).into_iter().flatten().take(1000).filter_map(|v| Some((v.as_str()?.to_owned(), None)));
    for (text, item) in own.chain(elsewhere) {
        let text = words::plain(&text);
        if !text.is_empty() {
            got.add(text, item);
        }
    }
    let missing = wanted.beyond(&got).map(|(text, _)| Note { text: format!("in the script but not on the page: {text}"), items: Vec::new() });
    let extra = got.beyond(&wanted).map(|(text, items)| Note { text: format!("on the page but not in the script: {text}"), items: items.clone() });
    missing.chain(extra).collect()
}

/// What letter_page.py notes without refusing the page.
fn advisories(layout: &Value, built: &[Rc<Built>]) -> Vec<Note> {
    let panels = boxes(layout, "panels");
    let has_script = layout.get("script").is_some_and(|s| !s.is_null());
    let mut notes = Vec::new();
    for (i, b) in built.iter().enumerate() {
        notes.extend(b.stranded.iter().map(|text| Note { text: text.clone(), items: vec![i] }));
    }
    for (i, a) in built.iter().enumerate() {
        for (k, b) in built.iter().enumerate().skip(i + 1) {
            let together = a.item.join.is_some() && a.item.join == b.item.join;
            if !together && overlap(a.placed.outer, b.placed.outer, GAP) {
                notes.push(Note { text: format!("{} and {} are too close", a.name, b.name), items: vec![i, k] });
            }
        }
    }
    for (i, b) in built.iter().enumerate() {
        let (item, name, outer) = (&b.item, &b.name, b.placed.outer);
        let mut note = |text: String| notes.push(Note { text, items: vec![i] });
        b.notes.iter().cloned().for_each(&mut note);
        if let Some(line) = item.stands_for.as_ref().filter(|_| has_script) {
            note(if line.is_empty() {
                format!("{name}: it isn't in the script")
            } else {
                format!("{name}: its words were changed from the script's {}", words::repr(line))
            });
        }
        if let Some(tip) = item.tail.filter(|_| item.frame.is_none()) {
            let length = b.tail_length(tip);
            if length > LONGEST_TAIL {
                note(format!("{name}: its tail is {length:.0} px long, over {LONGEST_TAIL}"));
            }
        }
        if matches!(item.voice, Voice::Sfx | Voice::Ring) {
            continue;
        }
        let middle = [(outer[0] + outer[2]) / 2.0, (outer[1] + outer[3]) / 2.0];
        for panel in panels.iter().filter(|p| p[0] <= middle[0] && middle[0] <= p[2] && p[1] <= middle[1] && middle[1] <= p[3]) {
            let gaps = [("left", outer[0] - panel[0]), ("top", outer[1] - panel[1]), ("right", panel[2] - outer[2]), ("bottom", panel[3] - outer[3])];
            for (side, gap) in gaps.into_iter().filter(|(_, gap)| gap.abs() < BORDER_GAP) {
                note(format!("{name}: {gap:.0} px from the {side} panel line"));
            }
        }
    }
    notes
}
