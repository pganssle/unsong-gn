//! The voices and the other fixed tables of letter_page.py.

use crate::font::Role;

pub const PAGE_WIDTH: f64 = 2048.0;
/// Whether to follow the shapes that the branch of issues 15 to 18 (PR 18) gives letter_page.py: teeth on radio balloons,
/// boxes around thoughts that fit the cloud, dots further from it, and one line of a sound effect under another.
/// Set this to true once that version is the one on main. tests/test_review_engine.py fails until they agree.
pub const NEWER_SHAPES: bool = false;

pub const INK: &str = "#1e1916";
pub const WHITE: &str = "#fffdf8";
pub const PARCHMENT: &str = "#f6ecd8";
pub const COOL_WHITE: &str = "#e8f0f7";
pub const VERSE_PARCHMENT: &str = "#f4e6c4";
pub const VERSE_EDGE: &str = "#e0ca9e";
pub const VERSE_FOLD: &str = "#ceb384";
pub const SEPIA_INK: &str = "#2c221a";
pub const RUBRIC: &str = "#9e241e";
pub const MUSIC_GOLD: &str = "#b68226";
pub const IVORY: &str = "#f8f2e2";
pub const GOLD: &str = "#ac8434";
pub const THIN_GOLD: &str = "#c2a05c";
pub const SMS_BLUE: &str = "#1982fc";

#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum Voice {
    Speech,
    Caption,
    Voiceover,
    Telepathy,
    Uriel,
    Verse,
    Scripture,
    Sfx,
    Ring,
}

pub struct VoiceInfo {
    pub voice: Voice,
    pub name: &'static str,
    pub label: &'static str,
    pub regular: Role,
    pub accent: Option<Role>,
    pub size: f64,
    pub lead: f64,
    pub pad: [f64; 2],
    pub centred: bool,
    pub small_caps: bool,
    pub one_line_size: Option<f64>,
    pub tracking: f64,
    /// The usual curve of a tail. None if a tail of this voice never bends.
    pub bend: Option<f64>,
    /// The fill of a plain box.
    pub fill: Option<&'static str>,
}

const PLAIN: VoiceInfo = VoiceInfo {
    voice: Voice::Speech,
    name: "speech",
    label: "Speech",
    regular: Role::Speech,
    accent: Some(Role::SpeechAccent),
    size: 29.0,
    lead: 34.0,
    pad: [20.0, 24.0],
    centred: true,
    small_caps: false,
    one_line_size: None,
    tracking: 0.0,
    bend: None,
    fill: None,
};

pub const VOICES: [VoiceInfo; 9] = [
    VoiceInfo { bend: Some(0.18), ..PLAIN },
    VoiceInfo {
        voice: Voice::Caption,
        name: "caption",
        label: "Caption",
        regular: Role::Caption,
        accent: Some(Role::CaptionItalic),
        size: 31.0,
        lead: 39.0,
        pad: [36.0, 28.0],
        centred: false,
        fill: Some(PARCHMENT),
        ..PLAIN
    },
    VoiceInfo { voice: Voice::Voiceover, name: "voiceover", label: "Voiceover", pad: [32.0, 26.0], centred: false, fill: Some(COOL_WHITE), ..PLAIN },
    VoiceInfo {
        voice: Voice::Telepathy,
        name: "telepathy",
        label: "Telepathy",
        regular: Role::Telepathy,
        accent: Some(Role::TelepathyItalic),
        size: 36.0,
        lead: 42.0,
        pad: [16.0, 12.0],
        ..PLAIN
    },
    VoiceInfo {
        voice: Voice::Uriel,
        name: "uriel",
        label: "Uriel",
        regular: Role::Uriel,
        accent: None,
        size: 42.0,
        lead: 50.0,
        pad: [22.0, 18.0],
        small_caps: true,
        one_line_size: Some(46.0),
        tracking: 0.03,
        bend: Some(0.0),
        ..PLAIN
    },
    VoiceInfo {
        voice: Voice::Verse,
        name: "verse",
        label: "Verse",
        regular: Role::Verse,
        accent: Some(Role::VerseRoman),
        size: 33.0,
        lead: 42.0,
        pad: [56.0, 36.0],
        centred: false,
        fill: Some(VERSE_PARCHMENT),
        ..PLAIN
    },
    VoiceInfo {
        voice: Voice::Scripture,
        name: "scripture",
        label: "Scripture",
        regular: Role::Scripture,
        accent: Some(Role::ScriptureRoman),
        size: 30.0,
        lead: 36.0,
        pad: [12.0, 10.0],
        centred: false,
        ..PLAIN
    },
    VoiceInfo {
        voice: Voice::Sfx,
        name: "sfx",
        label: "Sound effect",
        regular: Role::SpeechAccent,
        accent: None,
        size: 90.0,
        lead: 100.0,
        pad: [0.0, 0.0],
        tracking: 0.075,
        ..PLAIN
    },
    VoiceInfo { voice: Voice::Ring, name: "ring", label: "Ring text", regular: Role::Uriel, accent: None, size: 25.0, lead: 30.0, pad: [0.0, 0.0], ..PLAIN },
];

impl Voice {
    pub fn info(self) -> &'static VoiceInfo {
        &VOICES[self as usize]
    }

    pub fn named(name: &str) -> Option<Self> {
        VOICES.iter().find(|v| v.name == name).map(|v| v.voice)
    }

    /// Plain boxes: narration, voiceover and verse.
    pub fn is_box(self) -> bool {
        self.info().fill.is_some()
    }

    /// Whether the voice uses the comic's own typeface, which is always in capitals.
    pub fn is_comic(self) -> bool {
        matches!(self.info().regular, Role::Speech | Role::SpeechAccent)
    }
}

/// Sound effects: the colour at the top of the letters, and at the bottom.
pub const EFFECTS: [(&str, [u8; 3], [u8; 3]); 4] = [
    ("cream", [255, 252, 243], [247, 233, 204]),
    ("gold", [255, 246, 200], [238, 146, 48]),
    ("siren", [228, 62, 48], [48, 118, 232]),
    ("ink", [36, 32, 29], [36, 32, 29]),
];
pub const SPEECH_FILLS: [(&str, &str); 3] = [("white", WHITE), ("cool", COOL_WHITE), ("cream", PARCHMENT)];
pub const STYLES: [&str; 4] = ["parchment", "borderless", "ribbon", "filigree"];
pub const FRAMES: [(&str, &str); 2] = [("cream", "#f9edd4"), ("blue", "#d6eefb")];
/// The size of the frame drawings, and the part of them that is safe for words.
pub const FRAME_SIZE: [f64; 2] = [1536.0, 1024.0];
pub const FRAME_INSIDE: [f64; 4] = [185.0, 230.0, 1350.0, 790.0];
