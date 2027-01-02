//! Every field that letter_page.py knows, for the editor's controls.

use crate::font::ROLES;
use crate::item::FURTHEST;
use crate::path;
use crate::voice::{EFFECTS, FRAMES, SPEECH_FILLS, STYLES, VOICES};

#[derive(Clone, Copy, PartialEq, Debug)]
enum Kind {
    Number,
    Degrees,
    Flag,
    Choice(&'static [&'static str]),
    Text,
    Lines,
    Point,
    Points,
    Box,
    Boxes,
    Size,
    Quad,
    Shapes,
    ScriptPlace,
    ScriptPage,
    Breaks,
    Indexes,
    Texts,
}

struct Field {
    name: &'static str,
    label: &'static str,
    help: &'static str,
    kind: Kind,
    /// The voices that use it. Empty means all of them.
    voices: &'static [&'static str],
    default: &'static str,
    range: Option<(f64, f64, f64)>,
    is_layout: bool,
}

const ITEM: Field = Field { name: "", label: "", help: "", kind: Kind::Flag, voices: &[], default: "false", range: None, is_layout: false };
const LAYOUT: Field = Field { default: "[]", is_layout: true, ..ITEM };

const VOICE_NAMES: [&str; VOICES.len()] = {
    let mut names = [""; VOICES.len()];
    let mut i = 0;
    while i < names.len() {
        names[i] = VOICES[i].name;
        i += 1;
    }
    names
};
const COLOURS: [&str; EFFECTS.len()] = [EFFECTS[0].0, EFFECTS[1].0, EFFECTS[2].0, EFFECTS[3].0];
const FILLS: [&str; SPEECH_FILLS.len()] = [SPEECH_FILLS[0].0, SPEECH_FILLS[1].0, SPEECH_FILLS[2].0];
const FRAME_NAMES: [&str; FRAMES.len()] = [FRAMES[0].0, FRAMES[1].0];

const BOXES: &[&str] = &["caption", "voiceover", "verse"];
const WITH_TAIL: &[&str] = &["speech", "uriel", "telepathy", "caption", "voiceover", "verse"];
const SHAPED_TAIL: &[&str] = WITH_TAIL;

const FIELDS: &[Field] = &[
    Field {
        name: "voice",
        label: "Voice",
        help: "Who is heard, which decides the typeface and the kind of balloon or box.",
        kind: Kind::Choice(&VOICE_NAMES),
        default: "null",
        ..ITEM
    },
    Field {
        name: "at",
        label: "Position",
        help: "The top left corner of a caption, voiceover, verse or flat scripture, and the center of everything else.",
        kind: Kind::Point,
        default: "null",
        ..ITEM
    },
    // Words
    Field {
        name: "lines",
        label: "Lines",
        help: "The words, line by line. *Stars* make bold italic in speech, _underscores_ make italic in captions and telepathy, and {braces} make red in scripture.",
        kind: Kind::Lines,
        default: "null",
        ..ITEM
    },
    Field {
        name: "from",
        label: "Script line",
        help: "Takes the words from the page's script: the panel, the list and the position in it, counted from 0.",
        kind: Kind::ScriptPlace,
        default: "null",
        ..ITEM
    },
    Field { name: "breaks", label: "Line breaks", help: "How many words of the script line are on each line.", kind: Kind::Breaks, default: "null", ..ITEM },
    Field { name: "split", label: "Split long Names", help: "Counts each part of a long hyphenated Name as a word, so that a line can end inside it.", ..ITEM },
    Field {
        name: "shout",
        label: "Shout",
        help: "Sets every word from the script in the voice's second font, which is bold italic in speech.",
        voices: &["speech", "voiceover", "caption", "telepathy", "verse", "scripture"],
        ..ITEM
    },
    Field {
        name: "stress",
        label: "Stressed words",
        help: "Single words of the script line to set in the voice's second font, counted from 0.",
        kind: Kind::Indexes,
        default: "[]",
        voices: &["speech", "voiceover", "caption", "telepathy", "verse", "scripture"],
        ..ITEM
    },
    Field {
        name: "stands_for",
        label: "Stands for",
        help: "The script line that this replaces, if its words were changed on purpose. Empty if it was added and isn't in the script.",
        kind: Kind::Text,
        default: "null",
        ..ITEM
    },
    // Type
    Field {
        name: "size",
        label: "Type size",
        help: "Height of the type in page pixels. Unset, it is the voice's usual size.",
        kind: Kind::Number,
        default: "null",
        range: Some((6.0, 400.0, 1.0)),
        ..ITEM
    },
    Field {
        name: "lead",
        label: "Line spacing",
        help: "Distance between two baselines in page pixels. Unset, it is the voice's usual spacing.",
        kind: Kind::Number,
        default: "null",
        range: Some((6.0, 400.0, 1.0)),
        voices: &["speech", "caption", "voiceover", "telepathy", "uriel", "verse", "scripture"],
        ..ITEM
    },
    Field {
        name: "tracking",
        label: "Letter spacing",
        help: "Extra space after each letter, as a share of the type size.",
        kind: Kind::Number,
        default: "null",
        range: Some((-0.2, 1.0, 0.005)),
        ..ITEM
    },
    Field {
        name: "centred",
        label: "Centered lines",
        help: "Centers each line instead of starting all of them at the left, or the other way round.",
        default: "null",
        voices: &["speech", "caption", "voiceover", "telepathy", "uriel", "verse", "scripture"],
        ..ITEM
    },
    Field { name: "lowercase", label: "Lower case", help: "Sets a sound effect in ink in small italic letters, as written.", voices: &["sfx"], ..ITEM },
    // Shape
    Field {
        name: "bubble",
        label: "Bubble size",
        help: "Width and height of the whole balloon or box. Unset, it fits its words.",
        kind: Kind::Size,
        default: "null",
        range: Some((10.0, FURTHEST, 1.0)),
        voices: &["speech", "caption", "voiceover", "telepathy", "uriel", "verse", "scripture"],
        ..ITEM
    },
    Field {
        name: "margin",
        label: "Margin",
        help: "Space around the words, as a share of the usual margin. In a balloon with a fixed size, the editor changes the text size to match.",
        kind: Kind::Number,
        default: "1",
        range: Some((0.1, 3.0, 0.01)),
        voices: &["speech", "caption", "voiceover", "telepathy", "uriel", "verse", "scripture"],
        ..ITEM
    },
    Field {
        name: "join",
        label: "Joined with",
        help: "Speech balloons with the same name here share one outline. They are always plain and white.",
        kind: Kind::Text,
        default: "null",
        voices: &["speech"],
        ..ITEM
    },
    Field {
        name: "radio",
        label: "Radio",
        help: "Jagged edges and a lightning tail, for a voice from a radio or loudspeaker.",
        voices: &["speech", "caption", "voiceover", "verse"],
        ..ITEM
    },
    Field { name: "burst", label: "Burst", help: "A spiky balloon for a shout.", voices: &["speech"], ..ITEM },
    Field { name: "thought", label: "Thought", help: "A cloud, with dots instead of a tail.", voices: &["speech"], ..ITEM },
    Field { name: "sms", label: "Text message", help: "A blue message bubble with white words.", voices: BOXES, ..ITEM },
    Field {
        name: "fill",
        label: "Balloon color",
        help: "The color inside a balloon.",
        kind: Kind::Choice(&FILLS),
        default: "\"white\"",
        voices: &["speech"],
        ..ITEM
    },
    Field {
        name: "style",
        label: "Box style",
        help: "Parchment is aged paper, and borderless is only the words with a light edge. Verse is a ribbon unless it is filigree.",
        kind: Kind::Choice(&STYLES),
        default: "null",
        voices: BOXES,
        ..ITEM
    },
    Field {
        name: "frame",
        label: "Telepathy frame",
        help: "Draws a frame: cream for Aaron, blue for Ana.",
        kind: Kind::Choice(&FRAME_NAMES),
        default: "null",
        voices: &["telepathy"],
        ..ITEM
    },
    Field {
        name: "room",
        label: "Room in the art",
        help: "The inside of a frame that is already in the art. The words must fit in it.",
        kind: Kind::Box,
        default: "null",
        voices: &["telepathy"],
        ..ITEM
    },
    Field {
        name: "cover",
        label: "Cover",
        help: "An old box in the art that the plaque grows to hide.",
        kind: Kind::Box,
        default: "null",
        voices: &["uriel", "telepathy"],
        ..ITEM
    },
    Field {
        name: "behind",
        label: "Behind the art",
        help: "Outlines of the parts of the art that are in front. Nothing of the item is drawn inside them.",
        kind: Kind::Shapes,
        default: "null",
        ..ITEM
    },
    Field {
        name: "quad",
        label: "Perspective",
        help: "The four corners of the surface that the words lie on: top left, top right, bottom right, bottom left.",
        kind: Kind::Quad,
        default: "null",
        voices: &["scripture"],
        ..ITEM
    },
    Field {
        name: "radius",
        label: "Radius",
        help: "Of the circle that the words run around. The first line is along the top, and the second along the bottom.",
        kind: Kind::Number,
        default: "240",
        range: Some((20.0, 2000.0, 1.0)),
        voices: &["ring"],
        ..ITEM
    },
    // Tail
    Field {
        name: "tail",
        label: "Tail",
        help: "Where the tail ends. On a caption, voiceover or verse it only shows with \"Radio\", and in telepathy only with a frame.",
        kind: Kind::Point,
        default: "null",
        voices: WITH_TAIL,
        ..ITEM
    },
    Field {
        name: "tails",
        label: "Several tails",
        help: "Where each tail ends, if one balloon has several speakers. Used instead of \"Tail\", except on joined balloons.",
        kind: Kind::Points,
        default: "null",
        voices: &["speech"],
        ..ITEM
    },
    Field {
        name: "tail_from",
        label: "Tail starts toward",
        help: "A point that the base of the tail faces, if that isn't the tip.",
        kind: Kind::Point,
        default: "null",
        voices: SHAPED_TAIL,
        ..ITEM
    },
    Field {
        name: "tail_width",
        label: "Tail width",
        help: "How wide the opening in the outline is, in page pixels. For a thought, how wide its largest dot is.",
        kind: Kind::Number,
        default: "null",
        range: Some((1.0, 400.0, 1.0)),
        voices: SHAPED_TAIL,
        ..ITEM
    },
    Field {
        name: "bend",
        label: "Tail bend",
        help: "How far the tail curves to either side, or how much a scripture page arches, as a share of its length or width. At 0 it is straight.",
        kind: Kind::Number,
        default: "null",
        range: Some((-2.0, 2.0, 0.01)),
        voices: &["speech", "uriel", "telepathy", "scripture"],
        ..ITEM
    },
    Field {
        name: "tail_behind",
        label: "Tail behind others",
        help: "Lets the tail pass over or under other balloons without a warning.",
        voices: SHAPED_TAIL,
        ..ITEM
    },
    // Sound effects
    Field {
        name: "angle",
        label: "Angle",
        help: "Turns a sound effect to the left, in degrees.",
        kind: Kind::Degrees,
        default: "8",
        range: Some((-360.0, 360.0, 1.0)),
        voices: &["sfx"],
        ..ITEM
    },
    Field {
        name: "colour",
        label: "Color",
        help: "Cream for ordinary sounds, gold for supernatural ones, siren for red to blue, and ink for writing in the scene.",
        kind: Kind::Choice(&COLOURS),
        default: "\"cream\"",
        voices: &["sfx"],
        ..ITEM
    },
    Field {
        name: "swell",
        label: "Swell",
        help: "How much the letters grow from the first to the last. Ink doesn't swell.",
        kind: Kind::Number,
        default: "0.2",
        range: Some((-1.0, 5.0, 0.05)),
        voices: &["sfx"],
        ..ITEM
    },
    // The page
    Field { name: "art", label: "Art", help: "The clean art that the words go on.", kind: Kind::Text, default: "null", ..LAYOUT },
    Field { name: "script", label: "Script page", help: "The chapter and the page of the script.", kind: Kind::ScriptPage, default: "null", ..LAYOUT },
    Field {
        name: "panels",
        label: "Panels",
        help: "The panel boxes. An item must stay clear of their lines or clearly cross them.",
        kind: Kind::Boxes,
        ..LAYOUT
    },
    Field { name: "keep_clear", label: "Keep clear", help: "Faces and other places that no item may cover.", kind: Kind::Boxes, ..LAYOUT },
    Field {
        name: "elsewhere",
        label: "Lettered elsewhere",
        help: "Script lines that are lettered in some other way, such as in an open book.",
        kind: Kind::Texts,
        ..LAYOUT
    },
];

fn find(name: &str, is_layout: bool) -> Option<&'static Field> {
    FIELDS.iter().find(|f| f.name == name && f.is_layout == is_layout)
}

/// Whether changes may touch this field of a layout.
pub fn is_changeable(name: &str) -> bool {
    find(name, true).is_some_and(|field| !field.is_fixed())
}

pub fn is_item_field(name: &str) -> bool {
    find(name, false).is_some()
}

impl Kind {
    fn name(self) -> &'static str {
        match self {
            Self::Number => "number",
            Self::Degrees => "degrees",
            Self::Flag => "flag",
            Self::Choice(_) => "choice",
            Self::Text => "text",
            Self::Lines | Self::Texts => "lines",
            Self::Point => "point",
            Self::Points => "points",
            Self::Box => "box",
            Self::Boxes => "boxes",
            Self::Size => "size",
            Self::Quad => "quad",
            Self::Shapes => "shapes",
            Self::ScriptPlace => "script-place",
            Self::ScriptPage => "script-page",
            Self::Breaks => "breaks",
            Self::Indexes => "indexes",
        }
    }
}

impl Field {
    /// Changes may not touch which page a layout is for.
    fn is_fixed(&self) -> bool {
        matches!(self.name, "art" | "script")
    }

    fn write(&self, out: &mut String) {
        for (name, text) in [("{\"name\":", self.name), (",\"label\":", self.label), (",\"help\":", self.help), (",\"type\":", self.kind.name())] {
            out.push_str(name);
            path::string(out, text);
        }
        let texts = |out: &mut String, list: &[&str]| path::list(out, list, |out, text| path::string(out, text));
        out.push_str(",\"voices\":");
        if self.voices.is_empty() {
            out.push_str("null")
        } else {
            texts(out, self.voices)
        }
        out.push_str(&format!(",\"default\":{}", self.default));
        if let Some((low, high, step)) = self.range {
            out.push_str(&format!(",\"min\":{low},\"max\":{high},\"step\":{step}"));
        }
        if let Kind::Choice(options) = self.kind {
            out.push_str(",\"options\":");
            texts(out, options);
        }
        out.push_str(if self.is_layout { ",\"scope\":\"layout\"" } else { ",\"scope\":\"item\"" });
        if self.is_fixed() {
            out.push_str(",\"fixed\":true");
        }
        out.push('}');
    }
}

pub fn schema() -> String {
    let mut out = String::from("{\"voices\":");
    path::list(&mut out, &VOICES, |out, v| {
        out.push_str(&format!(
            "{{\"name\":\"{}\",\"label\":\"{}\",\"size\":{},\"lead\":{},\"tracking\":{},\"centred\":{},\"padding\":[{},{}]",
            v.name, v.label, v.size, v.lead, v.tracking, v.centred, v.pad[0], v.pad[1]
        ));
        let or_null = |value: Option<f64>| value.map_or("null".to_owned(), |v| v.to_string());
        out.push_str(&format!(",\"oneLineSize\":{},\"bend\":{}}}", or_null(v.one_line_size), or_null(v.bend)));
    });
    out.push_str(",\"fields\":");
    path::list(&mut out, FIELDS, |out, field| field.write(out));
    out.push('}');
    out
}

pub fn font_roles() -> String {
    let mut out = String::new();
    path::list(&mut out, &ROLES, |out, r| {
        out.push_str(&format!("{{\"role\":\"{}\",\"label\":\"{}\",\"postscriptNames\":", r.name, r.label));
        path::list(out, r.postscript_names, |out, name| path::string(out, name));
        out.push_str(&format!(",\"fallback\":\"{}\",\"bundled\":{}}}", r.fallback, r.bundled));
    });
    out
}
