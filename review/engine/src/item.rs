//! One item of a layout: reading it from untrusted JSON, and its words from the script.
//!
//! letter_page.py stops at the first mistake. Here the item is still drawn as well as it can be, and says what is wrong.

use serde_json::{Map, Value};

use crate::path::{Bounds, Point};
use crate::schema;
use crate::voice::{EFFECTS, FRAMES, SPEECH_FILLS, STYLES, Voice};
use crate::words::{self, Place};

/// No position on a page is further out than this.
pub const FURTHEST: f64 = 10_000.0;
pub const LONGEST_TEXT: usize = 2000;
pub const MOST_LINES: usize = 100;
pub const MOST_WORDS: usize = 600;
pub const MOST_TAILS: usize = 20;
pub const MOST_SHAPES: usize = 20;
pub const MOST_CORNERS: usize = 500;

#[derive(Clone, Debug)]
pub struct Item {
    pub voice: Voice,
    pub at: Point,
    pub lines: Vec<String>,
    pub tail: Option<Point>,
    pub tails: Vec<Point>,
    pub tail_from: Option<Point>,
    pub bend: Option<f64>,
    pub tail_width: Option<f64>,
    pub room: Option<Bounds>,
    pub cover: Option<Bounds>,
    pub frame: Option<usize>,
    pub size: Option<f64>,
    pub lead: Option<f64>,
    pub tracking: Option<f64>,
    pub bubble: Option<Point>,
    /// Around the words, as a share of the usual one.
    pub margin: f64,
    pub angle: f64,
    pub colour: usize,
    pub swell: f64,
    pub join: Option<String>,
    pub stands_for: Option<String>,
    pub radio: bool,
    pub burst: bool,
    pub thought: bool,
    pub sms: bool,
    pub tail_behind: bool,
    pub style: Option<&'static str>,
    pub fill: usize,
    pub centred: Option<bool>,
    pub lowercase: bool,
    pub quad: Option<[Point; 4]>,
    pub radius: Option<f64>,
    /// Outlines of what is in front of the item in the art.
    pub behind: Vec<Vec<Point>>,
    // How the words come from the script.
    pub from: Option<Place>,
    pub breaks: Vec<usize>,
    pub split: bool,
    pub shout: bool,
    pub stress: Vec<usize>,
    // What reading it found.
    pub script_words: Vec<String>,
    pub errors: Vec<String>,
    pub unsupported: Vec<String>,
    /// Set when the breaks don't add up, so better ones have to be worked out once the words can be measured.
    pub needs_breaks: bool,
}

fn number(value: &Value) -> Option<f64> {
    value.as_f64().filter(|n| n.is_finite() && n.abs() <= FURTHEST)
}

fn numbers<const N: usize>(value: &Value) -> Option<[f64; N]> {
    let list = value.as_array().filter(|list| list.len() == N)?;
    let mut out = [0.0; N];
    for (place, value) in out.iter_mut().zip(list) {
        *place = number(value)?;
    }
    Some(out)
}

fn indexes(value: &Value) -> Option<Vec<usize>> {
    let list = value.as_array().filter(|list| list.len() <= MOST_WORDS)?;
    list.iter().map(|n| number(n).filter(|n| *n >= 0.0 && n.fract() == 0.0).map(|n| n as usize)).collect()
}

/// The fields of an item, and a note of each one that can't be used.
struct Reader<'a> {
    fields: &'a Map<String, Value>,
    errors: Vec<String>,
}

impl<'a> Reader<'a> {
    fn read<T>(&mut self, name: &str, check: impl FnOnce(&'a Value) -> Option<T>) -> Option<T> {
        let value = self.fields.get(name).filter(|value| !value.is_null())?;
        let found = check(value);
        if found.is_none() {
            self.errors.push(format!("its \"{name}\" can't be used"));
        }
        found
    }

    fn number(&mut self, name: &str) -> Option<f64> {
        self.read(name, number)
    }

    /// A number that must not be negative. Python takes 0 to mean the usual value here.
    fn size(&mut self, name: &str) -> Option<f64> {
        self.read(name, |v| number(v).filter(|n| *n >= 0.0)).filter(|n| *n > 0.0).map(|n| n.max(1.0))
    }

    fn flag(&mut self, name: &str) -> bool {
        self.read(name, Value::as_bool).unwrap_or(false)
    }

    fn choice<const N: usize>(&mut self, name: &str, options: [&str; N]) -> Option<usize> {
        self.read(name, |v| options.iter().position(|option| Some(*option) == v.as_str()))
    }

    fn text(&mut self, name: &str) -> Option<String> {
        self.read(name, |v| v.as_str().filter(|s| s.len() <= LONGEST_TEXT * 4).map(str::to_owned))
    }
}

fn read_place(value: &Value) -> Option<Place> {
    let [panel, kind, index] = value.as_array()?.as_slice() else { return None };
    Some(Place { panel: panel.as_i64()?, kind: kind.as_str()?.to_owned(), index: usize::try_from(index.as_u64()?).ok()? })
}

fn read_lines(value: &Value) -> Option<Vec<String>> {
    let list = value.as_array().filter(|list| !list.is_empty() && list.len() <= MOST_LINES)?;
    let mut left = LONGEST_TEXT * 4;
    list.iter()
        .map(|line| {
            line.as_str()
                .filter(|s| {
                    let fits = s.len() <= left;
                    left = left.saturating_sub(s.len());
                    fits
                })
                .map(str::to_owned)
        })
        .collect()
}

fn read_points(value: &Value) -> Option<Vec<Point>> {
    value.as_array().filter(|list| list.len() <= MOST_TAILS)?.iter().map(numbers::<2>).collect()
}

fn read_shapes(value: &Value) -> Option<Vec<Vec<Point>>> {
    let shapes = value.as_array().filter(|list| list.len() <= MOST_SHAPES)?;
    shapes.iter().map(|shape| shape.as_array().filter(|list| (3..=MOST_CORNERS).contains(&list.len()))?.iter().map(numbers::<2>).collect()).collect()
}

impl Item {
    /// Read an item. `panels` is the page's script, if there is one.
    pub fn read(value: &Value, panels: Option<&[Value]>) -> Self {
        let empty = Map::new();
        let mut r = Reader { fields: value.as_object().unwrap_or(&empty), errors: Vec::new() };
        let voice = r.read("voice", |v| Voice::named(v.as_str()?));
        if voice.is_none() && r.errors.is_empty() {
            r.errors.push("it has no \"voice\"".into());
        }
        let at = r.read("at", numbers::<2>);
        if at.is_none() && !r.fields.contains_key("at") {
            r.errors.push("it has no \"at\"".into());
        }
        let quad = r.read("quad", |v| {
            let points = read_points(v)?;
            <[Point; 4]>::try_from(points).ok()
        });
        let mut item = Self {
            voice: voice.unwrap_or(Voice::Caption),
            at: at.unwrap_or([0.0, 0.0]),
            lines: Vec::new(),
            tail: r.read("tail", numbers::<2>),
            tails: r.read("tails", read_points).unwrap_or_default(),
            tail_from: r.read("tail_from", numbers::<2>),
            bend: r.number("bend").map(|n| n.clamp(-20.0, 20.0)),
            tail_width: r.read("tail_width", |v| number(v).filter(|n| *n >= 0.0)),
            room: r.read("room", numbers::<4>),
            cover: r.read("cover", numbers::<4>),
            frame: r.choice("frame", FRAMES.map(|f| f.0)),
            size: r.size("size"),
            lead: r.size("lead"),
            tracking: r.number("tracking").map(|n| n.clamp(-1.0, 20.0)),
            bubble: r.read("bubble", |v| numbers::<2>(v).filter(|b| b.iter().all(|n| *n >= 1.0))),
            margin: r.number("margin").unwrap_or(1.0).clamp(0.1, 3.0),
            angle: r.number("angle").unwrap_or(8.0),
            colour: r.choice("colour", EFFECTS.map(|e| e.0)).unwrap_or(0),
            swell: r.number("swell").map_or(0.2, |n| n.clamp(-20.0, 20.0)),
            join: r.text("join").filter(|name| !name.is_empty()),
            stands_for: r.text("stands_for"),
            radio: r.flag("radio"),
            burst: r.flag("burst"),
            thought: r.flag("thought"),
            sms: r.flag("sms"),
            tail_behind: r.flag("tail_behind"),
            style: r.choice("style", STYLES).map(|i| STYLES[i]),
            fill: r.choice("fill", SPEECH_FILLS.map(|f| f.0)).unwrap_or(0),
            centred: r.read("centred", Value::as_bool),
            lowercase: r.flag("lowercase"),
            quad,
            radius: r.size("radius"),
            behind: r.read("behind", read_shapes).unwrap_or_default(),
            from: r.read("from", read_place),
            breaks: r.read("breaks", indexes).unwrap_or_default(),
            split: r.flag("split"),
            shout: r.flag("shout"),
            stress: r.read("stress", indexes).unwrap_or_default(),
            script_words: Vec::new(),
            errors: Vec::new(),
            unsupported: r.fields.keys().filter(|name| !schema::is_item_field(name)).cloned().collect(),
            needs_breaks: false,
        };
        if item.from.is_none() {
            item.lines = r.read("lines", read_lines).unwrap_or_default();
        }
        item.errors = r.errors;
        item.take_words(panels);
        if item.lines.is_empty() {
            if item.errors.is_empty() {
                item.errors.push("it has no words".into());
            }
            item.lines.push(String::new());
        }
        item
    }

    fn take_words(&mut self, panels: Option<&[Value]>) {
        let Some(place) = &self.from else { return };
        let where_ = format!("panel {}, {} {}", place.panel, place.kind, place.index);
        let Some(panels) = panels else {
            self.errors.push("it takes its words from the script, but the script of this page isn't known".into());
            self.lines = vec!["MISSING LINE".into()];
            return;
        };
        let Some(text) = words::script_text(panels, place) else {
            self.errors.push(format!("the script has no {where_}"));
            self.lines = vec!["MISSING LINE".into()];
            return;
        };
        let text: String = text.chars().take(LONGEST_TEXT * 2).collect();
        self.script_words = words::script_words(&text, self.voice, self.split, &[]);
        self.script_words.truncate(MOST_WORDS);
        let sum = self.breaks.iter().sum::<usize>();
        if sum == self.script_words.len() && !self.breaks.is_empty() && self.breaks.len() <= MOST_LINES {
            self.break_script();
        } else if !self.script_words.is_empty() {
            self.errors.push(format!("{where_} has {} words, but the breaks add up to {sum}", self.script_words.len()));
            self.needs_breaks = true;
        }
    }

    /// Cut the script's words into lines with the item's breaks.
    pub fn break_script(&mut self) {
        let mut stressed = self.script_words.clone();
        for i in self.stress.iter().filter(|_| !self.split) {
            if let Some(word) = stressed.get_mut(*i) {
                *word = format!("*{word}*");
            }
        }
        if self.split && !self.stress.is_empty() {
            // The stress counts whole words, and the breaks count the parts of split ones.
            let whole = words::together(&self.script_words);
            stressed = words::script_words(&whole, self.voice, true, &self.stress);
        }
        self.lines = words::broken(&stressed, &self.breaks, self.shout);
    }

    pub fn name(&self) -> String {
        format!("{} {}", self.voice.info().name, words::repr(&self.lines[0]))
    }

    /// Beside and above the words.
    pub fn padding(&self) -> Point {
        self.voice.info().pad.map(|length| length * self.margin)
    }

    /// The type size and the line spacing.
    pub fn type_size(&self) -> (f64, f64) {
        let voice = self.voice.info();
        let single = voice.one_line_size.filter(|_| self.lines.len() == 1);
        (self.size.or(single).unwrap_or(voice.size).max(1.0), self.lead.unwrap_or(voice.lead))
    }

    pub fn tracking(&self) -> f64 {
        self.tracking.unwrap_or(self.voice.info().tracking)
    }

    pub fn bend(&self) -> f64 {
        // The dots of a thought are in a straight line unless they are told otherwise.
        let usual = if self.has_dots() { None } else { self.voice.info().bend };
        self.bend.or(usual).unwrap_or(0.0)
    }

    /// Whether the tail is a trail of dots. Joined balloons are always plain.
    pub fn has_dots(&self) -> bool {
        match self.voice {
            Voice::Speech => self.thought && self.group().is_none(),
            Voice::Telepathy => self.frame.is_some(),
            _ => false,
        }
    }

    pub fn is_centred(&self) -> bool {
        self.centred.unwrap_or(self.voice.info().centred)
    }

    /// Every tail to draw. "tails" replaces "tail".
    pub fn all_tails(&self) -> Vec<Point> {
        if self.tails.is_empty() { self.tail.into_iter().collect() } else { self.tails.clone() }
    }

    /// The name of the balloons that this one is drawn together with.
    pub fn group(&self) -> Option<&str> {
        self.join.as_deref().filter(|_| self.voice == Voice::Speech)
    }

    /// The words, to break them again. Emphasis that runs over several words is given to each of them.
    pub fn loose_words(&self) -> Vec<String> {
        if self.from.is_some() && !self.script_words.is_empty() {
            return self.script_words.clone();
        }
        let has_accent = self.voice.info().accent.is_some();
        let mut open: Option<char> = None;
        let text = self.lines.join(" ");
        text.split_whitespace()
            .take(MOST_WORDS)
            .map(|word| {
                if !has_accent {
                    return word.to_owned();
                }
                let mut out: String = open.into_iter().collect();
                out.push_str(word);
                for mark in word.chars().filter(|c| matches!(c, '*' | '_')) {
                    open = if open.is_some() { None } else { Some(mark) };
                }
                out.extend(open);
                out
            })
            .collect()
    }
}
