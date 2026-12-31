//! Fonts: loading, shaping and glyph outlines, with the same rounding as FreeType and Pillow.
//!
//! Pillow shapes text with HarfBuzz through Raqm, at four times the size of the page. FreeType rounds each
//! advance to 1/64 of a pixel at that size. We shape in font units, where the result is the same at
//! every size and can be kept, and round afterwards.

use std::collections::HashMap;
use std::mem::ManuallyDrop;
use std::rc::Rc;

use rustybuzz::ttf_parser::{GlyphId, OutlineBuilder};
use rustybuzz::{Direction, Face, Script, ShapePlan, UnicodeBuffer};

use crate::cap_heights;

/// Everything is measured at this many times the page's size, as in letter_page.py.
pub const SS: f64 = 4.0;
/// Runs that are remembered. A page has a few hundred.
const MOST_RUNS: usize = 8192;
const MOST_OUTLINES: usize = 8192;
const LARGEST_FONT: usize = 32 << 20;

#[derive(Clone, Copy, PartialEq, Eq, Hash, Debug)]
#[repr(u8)]
pub enum Role {
    Speech,
    SpeechAccent,
    Caption,
    CaptionItalic,
    Telepathy,
    TelepathyItalic,
    Uriel,
    Verse,
    VerseRoman,
    Scripture,
    ScriptureRoman,
    Hebrew,
    Music,
    SfxLower,
}

pub struct RoleInfo {
    pub role: Role,
    pub name: &'static str,
    pub label: &'static str,
    /// In the order that letter_page.py prefers them.
    pub postscript_names: &'static [&'static str],
    pub fallback: &'static str,
    /// Whether the fallback is the very font that letter_page.py uses.
    pub bundled: bool,
}

pub const ROLES: [RoleInfo; 14] = [
    RoleInfo {
        role: Role::Speech,
        name: "speech",
        label: "Speech",
        postscript_names: &["UnsongComic-Regular"],
        fallback: "fonts/UnsongComic-Regular.ttf",
        bundled: true,
    },
    RoleInfo {
        role: Role::SpeechAccent,
        name: "speech-accent",
        label: "Speech, bold italic",
        postscript_names: &["UnsongComic-BoldItalic"],
        fallback: "fonts/UnsongComic-BoldItalic.ttf",
        bundled: true,
    },
    RoleInfo {
        role: Role::Caption,
        name: "caption",
        label: "Captions",
        postscript_names: &["FuturaStd-Book", "FuturaBT-Book", "Futura-Book", "Futura-Medium", "Jost-Regular"],
        fallback: "fonts/Jost-Regular.ttf",
        bundled: false,
    },
    RoleInfo {
        role: Role::CaptionItalic,
        name: "caption-italic",
        label: "Captions, italic",
        postscript_names: &["FuturaStd-BookOblique", "FuturaBT-BookItalic", "Futura-BookOblique", "Futura-MediumItalic", "Jost-Italic"],
        fallback: "fonts/Jost-Italic.ttf",
        bundled: false,
    },
    RoleInfo {
        role: Role::Telepathy,
        name: "telepathy",
        label: "Telepathy",
        postscript_names: &["ACaslonPro-Semibold", "ACaslonPro-Bold", "ACaslonPro-Regular", "LibreCaslonText-Bold"],
        fallback: "fonts/LibreCaslonText-Bold.ttf",
        bundled: false,
    },
    RoleInfo {
        role: Role::TelepathyItalic,
        name: "telepathy-italic",
        label: "Telepathy, italic",
        postscript_names: &["ACaslonPro-SemiboldItalic", "ACaslonPro-BoldItalic", "ACaslonPro-Italic", "LibreCaslonText-Italic"],
        fallback: "fonts/LibreCaslonText-Italic.ttf",
        bundled: false,
    },
    RoleInfo {
        role: Role::Uriel,
        name: "uriel",
        label: "Uriel and ring text",
        postscript_names: &["ACaslonPro-Bold", "ACaslonPro-Semibold", "LibreCaslonText-Bold"],
        fallback: "fonts/LibreCaslonText-Bold.ttf",
        bundled: false,
    },
    RoleInfo {
        role: Role::Verse,
        name: "verse",
        label: "Verse",
        postscript_names: &["ACaslonPro-Italic", "ACaslonPro-SemiboldItalic", "LibreCaslonText-Italic"],
        fallback: "fonts/LibreCaslonText-Italic.ttf",
        bundled: false,
    },
    RoleInfo {
        role: Role::VerseRoman,
        name: "verse-roman",
        label: "Verse, upright",
        postscript_names: &["ACaslonPro-Regular", "ACaslonPro-Semibold", "LibreCaslonText-Regular"],
        fallback: "fonts/LibreCaslonText-Regular.ttf",
        bundled: false,
    },
    RoleInfo {
        role: Role::Scripture,
        name: "scripture",
        label: "Scripture",
        postscript_names: &["AGaramondPro-Italic", "EBGaramond-Italic", "ACaslonPro-Italic"],
        fallback: "fonts/EBGaramond-Italic.ttf",
        bundled: false,
    },
    RoleInfo {
        role: Role::ScriptureRoman,
        name: "scripture-roman",
        label: "Scripture, upright",
        postscript_names: &["AGaramondPro-Regular", "EBGaramond-Regular", "ACaslonPro-Regular"],
        fallback: "fonts/EBGaramond-Regular.ttf",
        bundled: false,
    },
    RoleInfo {
        role: Role::Hebrew,
        name: "hebrew",
        label: "Hebrew",
        postscript_names: &["NotoSansHebrew-Regular", "DejaVuSans"],
        fallback: "fonts/NotoSansHebrew-Regular.ttf",
        bundled: false,
    },
    RoleInfo {
        role: Role::Music,
        name: "music",
        label: "Music notes",
        postscript_names: &["DejaVuSans", "NotoMusic-Regular"],
        fallback: "fonts/NotoMusic-Regular.ttf",
        bundled: false,
    },
    RoleInfo {
        role: Role::SfxLower,
        name: "sfx-lower",
        label: "Small sound effects",
        postscript_names: &["ACaslonPro-Italic", "DejaVuSerif-Italic", "LiberationSerif-Italic"],
        fallback: "fonts/LibreCaslonText-Italic.ttf",
        bundled: false,
    },
];

/// A size as FreeType stores it: in 1/64 of a pixel, cut off and not rounded.
#[derive(Clone, Copy, Debug)]
pub struct Scale {
    /// Font units to 1/64 pixel, in 16.16 fixed point.
    fixed: i64,
    /// The same for HarfBuzz, which starts from the rounded size of the em.
    kerning: i64,
    /// Font units to pixels, for drawing.
    pub exact: f64,
}

impl Scale {
    fn new(size: f64, units: i64) -> Self {
        let size = (size * 64.0).trunc().clamp(1.0, 4e6) as i64;
        let fixed = ((size << 16) + units / 2) / units;
        let em = (fixed * units + 0x8000) >> 16;
        Self { fixed, kerning: (em << 16) / units, exact: size as f64 / 64.0 / units as f64 }
    }
}

/// FreeType's FT_MulFix(): round half away from zero.
fn mul_fix(value: i64, scale: i64) -> i64 {
    let product = value * scale;
    if product < 0 { -((-product + 0x8000) >> 16) } else { (product + 0x8000) >> 16 }
}

#[derive(Clone, Copy, Debug)]
pub struct Glyph {
    pub id: u16,
    advance: i32,
    /// What kerning and other positioning add to the advance.
    adjustment: i32,
    pub dx: i32,
    pub dy: i32,
}

impl Glyph {
    /// In pixels at the measuring size.
    pub fn advance_at(&self, scale: &Scale) -> f64 {
        let kern = (i64::from(self.adjustment) * scale.kerning + 0x8000) >> 16;
        (mul_fix(i64::from(self.advance), scale.fixed) + kern) as f64 / 64.0
    }
}

#[derive(Clone, Copy, Debug)]
pub enum Segment {
    Move([f32; 2]),
    Line([f32; 2]),
    Quad([f32; 2], [f32; 2]),
    Cubic([f32; 2], [f32; 2], [f32; 2]),
    Close,
}

struct Collector(Vec<Segment>);

impl OutlineBuilder for Collector {
    fn move_to(&mut self, x: f32, y: f32) {
        self.0.push(Segment::Move([x, y]));
    }
    fn line_to(&mut self, x: f32, y: f32) {
        self.0.push(Segment::Line([x, y]));
    }
    fn quad_to(&mut self, x1: f32, y1: f32, x: f32, y: f32) {
        self.0.push(Segment::Quad([x1, y1], [x, y]));
    }
    fn curve_to(&mut self, x1: f32, y1: f32, x2: f32, y2: f32, x: f32, y: f32) {
        self.0.push(Segment::Cubic([x1, y1], [x2, y2], [x, y]));
    }
    fn close(&mut self) {
        self.0.push(Segment::Close);
    }
}

struct Loaded {
    /// Borrows `data`, so it must go first.
    face: ManuallyDrop<Face<'static>>,
    data: *mut [u8],
    units: i64,
    capitals: Option<f64>,
    hinting: Option<&'static cap_heights::Table>,
    plans: HashMap<(Direction, Script), Rc<ShapePlan>>,
}

impl Loaded {
    fn new(data: Vec<u8>) -> Option<Self> {
        let data = Box::into_raw(data.into_boxed_slice());
        // SAFETY: the pointer comes from a box that Drop frees, after the face that borrows it.
        let bytes: &'static [u8] = unsafe { &*data };
        let Some(face) = Face::from_slice(bytes, 0) else {
            // SAFETY: nothing borrows the data if there is no face.
            drop(unsafe { Box::from_raw(data) });
            return None;
        };
        let units = i64::from(face.units_per_em()).max(1);
        let capitals = face.glyph_index('H').and_then(|id| {
            let mut points = Collector(Vec::new());
            face.outline_glyph(id, &mut points)?;
            points.0.iter().filter_map(top_of).reduce(f64::max)
        });
        let hinting = cap_heights::find(bytes);
        Some(Self { face: ManuallyDrop::new(face), data, units, capitals, hinting, plans: HashMap::new() })
    }
}

/// The highest point of a segment, control points included, because Pillow asks FreeType for the control box.
fn top_of(segment: &Segment) -> Option<f64> {
    let y = match segment {
        Segment::Move(p) | Segment::Line(p) => p[1],
        Segment::Quad(a, p) => a[1].max(p[1]),
        Segment::Cubic(a, b, p) => a[1].max(b[1]).max(p[1]),
        Segment::Close => return None,
    };
    Some(f64::from(y))
}

impl Drop for Loaded {
    fn drop(&mut self) {
        // SAFETY: the face is dropped once, before the bytes that it borrows, and neither is used again.
        unsafe {
            ManuallyDrop::drop(&mut self.face);
            drop(Box::from_raw(self.data));
        }
    }
}

type RunKey = (Role, Box<str>);

#[derive(Default)]
pub struct Fonts {
    loaded: [Option<Loaded>; ROLES.len()],
    runs: HashMap<RunKey, Rc<[Glyph]>>,
    outlines: HashMap<(Role, u16), Rc<[Segment]>>,
}

impl Fonts {
    pub fn set(&mut self, index: usize, data: Vec<u8>) -> Result<(), String> {
        let info = ROLES.get(index).ok_or("There is no such font role.")?;
        if data.len() > LARGEST_FONT {
            return Err("The font file is too large.".into());
        }
        let font = Loaded::new(data).ok_or("This isn't a TrueType or OpenType font.")?;
        self.loaded[index] = Some(font);
        self.runs.retain(|(role, _), _| *role != info.role);
        self.outlines.retain(|(role, _), _| *role != info.role);
        Ok(())
    }

    fn get(&self, role: Role) -> Option<&Loaded> {
        self.loaded[role as usize].as_ref()
    }

    pub fn has(&self, role: Role, c: char) -> bool {
        self.get(role).is_some_and(|font| font.face.glyph_index(c).is_some())
    }

    pub fn is_loaded(&self, role: Role) -> bool {
        self.get(role).is_some()
    }

    pub fn scale(&self, role: Role, size: f64) -> Scale {
        Scale::new(size, self.get(role).map_or(1000, |font| font.units))
    }

    pub fn shape(&mut self, role: Role, text: &str) -> Rc<[Glyph]> {
        let key = (role, Box::from(text));
        if let Some(run) = self.runs.get(&key) {
            return run.clone();
        }
        let run: Rc<[Glyph]> = self.shape_now(role, text).into();
        if self.runs.len() >= MOST_RUNS {
            self.runs.clear();
        }
        self.runs.insert(key, run.clone());
        run
    }

    fn shape_now(&mut self, role: Role, text: &str) -> Vec<Glyph> {
        let Some(font) = self.loaded[role as usize].as_mut() else { return Vec::new() };
        if text.is_empty() {
            return Vec::new();
        }
        let mut buffer = UnicodeBuffer::new();
        buffer.push_str(text);
        buffer.guess_segment_properties();
        let (direction, script) = (buffer.direction(), buffer.script());
        let face: &Face<'static> = &font.face;
        // A font has only so many scripts, but the text decides which ones we are asked for.
        if font.plans.len() > 32 {
            font.plans.clear();
        }
        let plan = font.plans.entry((direction, script)).or_insert_with(|| Rc::new(ShapePlan::new(face, direction, Some(script), None, &[]))).clone();
        let shaped = rustybuzz::shape_with_plan(face, &plan, buffer);
        shaped
            .glyph_infos()
            .iter()
            .zip(shaped.glyph_positions())
            .map(|(info, position)| {
                let id = u16::try_from(info.glyph_id).unwrap_or(0);
                let advance = i32::from(face.glyph_hor_advance(GlyphId(id)).unwrap_or(0));
                Glyph { id, advance, adjustment: position.x_advance.saturating_sub(advance), dx: position.x_offset, dy: position.y_offset }
            })
            .collect()
    }

    /// Pillow's font.getlength(), in pixels at the measuring size.
    pub fn length(&mut self, role: Role, size: f64, text: &str) -> f64 {
        let scale = self.scale(role, size);
        self.shape(role, text).iter().map(|glyph| glyph.advance_at(&scale)).sum()
    }

    pub fn outline(&mut self, role: Role, id: u16) -> Rc<[Segment]> {
        if let Some(outline) = self.outlines.get(&(role, id)) {
            return outline.clone();
        }
        let mut collector = Collector(Vec::new());
        if let Some(font) = self.get(role) {
            font.face.outline_glyph(GlyphId(id), &mut collector);
        }
        let outline: Rc<[Segment]> = collector.0.into();
        if self.outlines.len() >= MOST_OUTLINES {
            self.outlines.clear();
        }
        self.outlines.insert((role, id), outline.clone());
        outline
    }

    /// The height of an H in whole pixels at the measuring size, as font.getbbox() gives it.
    pub fn capital_height(&self, role: Role, size: f64) -> f64 {
        let Some(font) = self.get(role) else { return (size * 0.7).round() };
        let exact = font.capitals.unwrap_or(font.units as f64 * 0.7) * self.scale(role, size).exact;
        exact.round() + font.hinting.map_or(0.0, |table| table.correction(size))
    }

    /// How far the ascender and descender are from the baseline, in pixels at the measuring size.
    pub fn vertical(&self, role: Role, size: f64) -> (f64, f64) {
        let Some(font) = self.get(role) else { return (size * 0.8, size * -0.2) };
        let scale = self.scale(role, size).exact;
        ((f64::from(font.face.ascender()) * scale).ceil(), (f64::from(font.face.descender()) * scale).floor())
    }
}
