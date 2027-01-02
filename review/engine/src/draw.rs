//! Places one item on the page and lists what to paint for it.

use crate::font::{Fonts, Role, SS, Segment};
use crate::item::Item;
use crate::measure::{Block, Piece};
use crate::path::{self, Bounds, Path, Point};
use crate::shapes::{self, Tail};
use crate::voice::*;

/// What to paint, as the contents of a JSON list.
#[derive(Default)]
pub struct Ops(String);

impl Ops {
    fn start(&mut self, op: &str, d: &Path) -> bool {
        if d.is_empty() {
            return false;
        }
        if !self.0.is_empty() {
            self.0.push(',');
        }
        self.0.push_str("{\"op\":\"");
        self.0.push_str(op);
        self.0.push_str("\",\"d\":\"");
        self.0.push_str(d.as_str());
        self.0.push('"');
        true
    }

    fn text(&mut self, name: &str, value: &str) {
        self.0.push_str(&format!(",\"{name}\":\"{value}\""));
    }

    fn number(&mut self, name: &str, value: f64) {
        self.0.push_str(&format!(",\"{name}\":"));
        path::number(&mut self.0, value);
    }

    fn fill(&mut self, d: &Path, colour: &str) {
        if self.start("fill", d) {
            self.text("colour", colour);
            self.0.push('}');
        }
    }

    fn stroke(&mut self, d: &Path, colour: &str, width: f64) {
        if self.start("stroke", d) {
            self.text("colour", colour);
            self.number("width", width);
            self.0.push('}');
        }
    }

    /// Ink that sinks into the painting instead of lying on it.
    fn ink(&mut self, d: &Path, colour: &str) {
        if self.start("fill", d) {
            self.text("colour", colour);
            self.number("opacity", 0.94);
            self.text("blend", "multiply");
            self.0.push('}');
        }
    }

    fn shadow(&mut self, d: &Path, colour: &str, opacity: f64, blur: f64) {
        if self.start("shadow", d) {
            self.text("colour", colour);
            self.number("opacity", opacity);
            self.number("blur", blur);
            self.0.push('}');
        }
    }

    fn gradient(&mut self, d: &Path, from: Point, to: Point, stops: &[(f64, String)], width: f64) {
        if self.start("gradient", d) {
            self.0.push_str(",\"from\":");
            path::numbers(&mut self.0, &from);
            self.0.push_str(",\"to\":");
            path::numbers(&mut self.0, &to);
            self.0.push_str(",\"stops\":");
            path::list(&mut self.0, stops, |out, (offset, colour)| {
                out.push('[');
                path::number(out, *offset);
                out.push_str(&format!(",\"{colour}\"]"));
            });
            if width > 0.0 {
                self.number("width", width);
            }
            self.0.push('}');
        }
    }

    fn image(&mut self, name: &str, bounds: Bounds) {
        if !self.0.is_empty() {
            self.0.push(',');
        }
        self.0.push_str(&format!("{{\"op\":\"image\",\"name\":\"{name}\",\"box\":"));
        path::numbers(&mut self.0, &bounds);
        self.0.push('}');
    }

    /// Outlines first and fills second, so that the shapes merge without a line between them.
    fn merged(&mut self, shapes: impl IntoIterator<Item = Vec<Point>>, fill: &str) {
        let shapes: Vec<Vec<Point>> = shapes.into_iter().map(|shape| path::simplified(&shape, 0.02)).collect();
        let mut lines = Path::default();
        shapes.iter().for_each(|shape| lines.polygon(shape));
        self.stroke(&lines, INK, 7.0);
        // A lightning tail crosses itself, so in one path with the balloon some of it would cancel out.
        for shape in shapes {
            let mut d = Path::default();
            d.polygon(&shape);
            self.fill(&d, fill);
        }
    }

    /// A box with its line inside the edge, as Pillow draws a rectangle.
    fn boxed(&mut self, bounds: Bounds, fill: &str, line: &str, width: f64) {
        self.fill(&rectangle(bounds), line);
        self.fill(&rectangle(inset(bounds, width)), fill);
    }

    fn frame(&mut self, bounds: Bounds, colour: &str, width: f64) {
        self.stroke(&rectangle(inset(bounds, width / 2.0)), colour, width);
    }

    fn dots(&mut self, dots: Option<shapes::Dots>, fill: &str, line: f64) {
        for (centre, r) in dots.into_iter().flatten() {
            let (mut outer, mut inner) = (Path::default(), Path::default());
            outer.ellipse(centre, r);
            self.fill(&outer, INK);
            if r > line {
                inner.ellipse(centre, r - line);
                self.fill(&inner, fill);
            }
        }
    }

    /// Where the art is in front of everything that was painted so far.
    pub fn behind<'a>(&mut self, shapes: impl Iterator<Item = &'a Vec<Point>>) {
        let mut d = Path::default();
        // All the same way round, so that shapes that overlap don't cancel out.
        shapes.for_each(|shape| d.polygon(&path::turned_alike(shape.clone())));
        if self.start("behind", &d) {
            self.0.push('}');
        }
    }

    pub fn into_text(self) -> String {
        self.0
    }
}

fn inset([x0, y0, x1, y1]: Bounds, by: f64) -> Bounds {
    [x0 + by, y0 + by, x1 - by, y1 - by]
}

fn rectangle(bounds: Bounds) -> Path {
    let mut d = Path::default();
    d.rectangle(bounds);
    d
}

fn hex([r, g, b]: [u8; 3]) -> String {
    format!("#{r:02x}{g:02x}{b:02x}")
}

fn channels(colour: &str) -> [f64; 3] {
    [1, 3, 5].map(|i| f64::from(colour.get(i..i + 2).and_then(|part| u8::from_str_radix(part, 16).ok()).unwrap_or(0)))
}

/// Colours part of the way from one to another, at nine points of a curve.
fn blend(from: [f64; 3], to: [f64; 3], share: impl Fn(f64) -> f64) -> Vec<(f64, String)> {
    (0..=8)
        .map(|i| {
            let at = f64::from(i) / 8.0;
            let part = share(at);
            (at, hex([0, 1, 2].map(|k| (from[k] + (to[k] - from[k]) * part).round() as u8)))
        })
        .collect()
}

/// An item with its place on the page.
pub struct Placed {
    pub outer: Bounds,
    pub centre: Point,
    pub radii: Point,
    pub shape: &'static str,
    pub outline: String,
    pub tails: Vec<Tail>,
    /// Points along the tail that letter_page.py checks. Only "tail" counts there, not "tails".
    pub checked: Vec<Point>,
    pub effect: Option<Effect>,
    pub cloud: Vec<Point>,
}

/// Letters of a sound effect, in pixels at twice the size of the page, before they are turned.
struct Letter {
    outline: std::rc::Rc<[Segment]>,
    at: Point,
    scale: f64,
}

pub struct Effect {
    letters: Vec<Letter>,
    /// Of all the letters with their dark edge.
    bounds: Bounds,
    edge: f64,
    inside: f64,
    turn: Turn,
}

/// Turns the letters and puts the middle of what is visible at the item's place.
#[derive(Clone, Copy)]
struct Turn {
    sin: f64,
    cos: f64,
    middle: Point,
    at: Point,
}

impl Turn {
    fn turned(&self, [x, y]: Point) -> Point {
        [x * self.cos + y * self.sin, y * self.cos - x * self.sin]
    }

    fn place(&self, point: Point) -> Point {
        let [x, y] = self.turned(point);
        [self.at[0] + (x - self.middle[0]) / 2.0, self.at[1] + (y - self.middle[1]) / 2.0]
    }
}

/// The extreme points of an outline, with curves cut into short lines.
fn flattened(outline: &[Segment]) -> Vec<Point> {
    let wide = |p: &[f32; 2]| [f64::from(p[0]), f64::from(p[1])];
    let mut points: Vec<Point> = Vec::with_capacity(outline.len() * 4);
    for segment in outline {
        let last = points.last().copied().unwrap_or_default();
        match segment {
            Segment::Move(p) | Segment::Line(p) => points.push(wide(p)),
            Segment::Quad(a, p) => points.extend(shapes::curve(last, wide(a), wide(p), 9).skip(1)),
            Segment::Cubic(a, b, p) => {
                let (a, b, p) = (wide(a), wide(b), wide(p));
                points.extend((1..=8).map(|i| {
                    let t = f64::from(i) / 8.0;
                    let s = 1.0 - t;
                    [0, 1].map(|k| s * s * s * last[k] + 3.0 * s * s * t * a[k] + 3.0 * s * t * t * b[k] + t * t * t * p[k])
                }));
            }
            Segment::Close => {}
        }
    }
    points
}

impl Effect {
    /// Heavy, slightly uneven letters that grow as they rise. In ink, they are plain and all the same size.
    fn new(fonts: &mut Fonts, item: &Item) -> Self {
        let size = item.type_size().0 * 2.0;
        let is_ink = EFFECTS[item.colour].0 == "ink";
        let mut letters = Vec::new();
        let mut put = |fonts: &mut Fonts, role: Role, size: f64, text: &str, at: Point| -> Bounds {
            let scale = fonts.scale(role, size);
            let mut x = at[0];
            let mut around = path::bounds(&[]);
            for glyph in fonts.shape(role, text).iter() {
                let outline = fonts.outline(role, glyph.id);
                let place = [x + f64::from(glyph.dx) * scale.exact, at[1] - f64::from(glyph.dy) * scale.exact];
                let box_ =
                    path::bounds(&flattened(&outline).iter().map(|p| [place[0] + p[0] * scale.exact, place[1] - p[1] * scale.exact]).collect::<Vec<_>>());
                around = [around[0].min(box_[0]), around[1].min(box_[1]), around[2].max(box_[2]), around[3].max(box_[3])];
                letters.push(Letter { outline, at: place, scale: scale.exact });
                x += glyph.advance_at(&scale);
            }
            around
        };
        // The font keeps the I without crossbars under i.
        let lines: Vec<String> = item.lines.iter().map(|line| if is_ink && item.lowercase { line.clone() } else { line.replace('I', "i") }).collect();
        let (edge, inside);
        if is_ink {
            (edge, inside) = (0.0, 0.0);
            let role = if item.lowercase { Role::SfxLower } else { Role::SpeechAccent };
            let lead = (size * 1.15).round_ties_even();
            let mut tops = Vec::new();
            for line in &lines {
                let width = fonts.length(role, size, line);
                let around = put(fonts, role, size, line, [-width / 2.0, 0.0]);
                tops.push((around[1], fonts.shape(role, line).len()));
            }
            // Each line hangs from the top of its own tallest letter.
            let mut remaining = letters.iter_mut();
            for (row, (top, count)) in tops.into_iter().enumerate() {
                let top = if top.is_finite() { top } else { 0.0 };
                remaining.by_ref().take(count).for_each(|letter| letter.at[1] += row as f64 * lead - top);
            }
        } else {
            (edge, inside) = ((size * 0.08).round_ties_even(), 0.0);
            let role = Role::SpeechAccent;
            let lead = (size * 1.18).round_ties_even();
            let lines = if NEWER_SHAPES { lines } else { vec![lines.concat()] };
            let space = size * item.tracking();
            let last = lines.iter().map(|line| line.chars().count()).sum::<usize>().saturating_sub(1).max(1) as f64;
            let mut seen = 0;
            for (row, line) in lines.iter().enumerate() {
                let sized: Vec<(String, f64)> = line
                    .chars()
                    .take(MOST_LETTERS)
                    .enumerate()
                    .map(|(i, c)| (c.to_string(), (size * (1.0 + item.swell * ((seen + i) as f64 / last - 0.5))).clamp(1.0, 20_000.0)))
                    .collect();
                let widths: Vec<f64> = sized.iter().map(|(letter, grown)| fonts.length(role, *grown, letter) + space).collect();
                let mut x = if lines.len() > 1 { -(widths.iter().sum::<f64>() - space) / 2.0 } else { 0.0 };
                for (i, ((letter, grown), width)) in sized.iter().zip(widths).enumerate() {
                    let rise = grown * if (seen + i) % 2 == 1 { 0.035 } else { -0.035 };
                    put(fonts, role, *grown, letter, [x, row as f64 * lead + rise]);
                    x += width;
                }
                seen += sized.len();
            }
        }
        let (sin, cos) = item.angle.to_radians().sin_cos();
        let mut turn = Turn { sin, cos, middle: [0.0, 0.0], at: item.at };
        let points: Vec<Point> = letters
            .iter()
            .flat_map(|letter| flattened(&letter.outline).into_iter().map(|p| [letter.at[0] + p[0] * letter.scale, letter.at[1] - p[1] * letter.scale]))
            .collect();
        if points.is_empty() {
            return Self { letters, bounds: [0.0; 4], edge, inside, turn };
        }
        let around = |points: &[Point]| inset(path::bounds(points), -edge);
        let visible = around(&points.iter().map(|p| turn.turned(*p)).collect::<Vec<_>>());
        turn.middle = [(visible[0] + visible[2]) / 2.0, (visible[1] + visible[3]) / 2.0];
        Self { bounds: around(&points), letters, edge, inside, turn }
    }

    fn outer(&self) -> Bounds {
        let Turn { at, middle, .. } = self.turn;
        let points: Vec<Point> = self
            .letters
            .iter()
            .flat_map(|letter| flattened(&letter.outline).into_iter().map(|p| [letter.at[0] + p[0] * letter.scale, letter.at[1] - p[1] * letter.scale]))
            .map(|p| self.turn.turned(p))
            .collect();
        if points.is_empty() {
            return [at[0], at[1], at[0], at[1]];
        }
        let [x0, y0, x1, y1] = inset(path::bounds(&points), -self.edge - if self.turn.sin == 0.0 { 0.0 } else { EFFECT_MARGIN });
        [at[0] + (x0 - middle[0]) / 2.0, at[1] + (y0 - middle[1]) / 2.0, at[0] + (x1 - middle[0]) / 2.0, at[1] + (y1 - middle[1]) / 2.0]
    }

    fn corners(&self) -> [Point; 4] {
        let [x0, y0, x1, y1] = self.bounds;
        [[x0, y0], [x1, y0], [x1, y1], [x0, y1]].map(|p| self.turn.place(p))
    }

    fn draw(&self, ops: &mut Ops, colour: usize) {
        let mut d = Path::default();
        for letter in &self.letters {
            d.glyph(&letter.outline, |p| self.turn.place([letter.at[0] + p[0] * letter.scale, letter.at[1] - p[1] * letter.scale]));
        }
        let (name, top, bottom) = EFFECTS[colour];
        if name == "ink" {
            return ops.fill(&d, &hex(top));
        }
        ops.stroke(&d, INK, self.edge);
        ops.fill(&d, INK);
        let [_, y0, _, y1] = self.bounds;
        let stops = blend(top.map(f64::from), bottom.map(f64::from), |t| t.powf(1.3));
        ops.gradient(&d, self.turn.place([0.0, y0]), self.turn.place([0.0, y1]), &stops, self.inside);
    }
}

/// Letters on one line of a sound effect. Anything longer isn't a sound.
const MOST_LETTERS: usize = 2000;
/// letter_page.py takes the size of an effect from its picture at twice the size. Turning that adds a soft edge.
const EFFECT_MARGIN: f64 = 1.0;

impl Placed {
    pub fn new(fonts: &mut Fonts, item: &Item, block: &Block) -> Self {
        let [x, y] = item.at;
        let pad = item.padding();
        let natural = [block.width + 2.0 * pad[0], block.height + 2.0 * pad[1]];
        let around = |[w, h]: Point| [x - w / 2.0, y - h / 2.0, x + w / 2.0, y + h / 2.0];
        let mut radii = [0.0, 0.0];
        let mut effect = None;
        let mut cloud = Vec::new();
        let mut shape = "none";
        let mut outline = Path::default();
        let outer = match item.voice {
            Voice::Ring => {
                let r = item.radius.unwrap_or(240.0);
                outline.ellipse(item.at, r + 24.0);
                around([2.0 * (r + 24.0); 2])
            }
            Voice::Sfx => {
                shape = "effect";
                let letters = Effect::new(fonts, item);
                outline.polygon(&letters.corners());
                let outer = letters.outer();
                effect = Some(letters);
                outer
            }
            Voice::Speech => {
                shape = "balloon";
                radii = block.radii(item);
                if item.thought {
                    cloud = shapes::thought(item.at, radii);
                }
                if item.thought && NEWER_SHAPES {
                    inset(path::bounds(&cloud), -8.0)
                } else {
                    let extra = if item.radio || item.burst || item.thought { shapes::RADIO_SPIKE } else { 0.0 };
                    around([2.0 * (radii[0] + extra), 2.0 * (radii[1] + extra)])
                }
            }
            Voice::Scripture => {
                if let Some(quad) = &item.quad {
                    outline.polygon(&path::turned_alike(quad.to_vec()));
                    path::bounds(quad)
                } else {
                    let [w, h] = item.bubble.unwrap_or(natural);
                    [x, y, x + w, y + h]
                }
            }
            voice if voice.is_box() => {
                shape = "box";
                let [w, h] = item.bubble.unwrap_or(natural);
                inset([x, y, x + w, y + h], if item.radio { -shapes::RADIO_SPIKE } else { 0.0 })
            }
            _ if item.frame.is_some() => {
                shape = "frame";
                let [x0, y0, x1, y1] = FRAME_INSIDE;
                let scale = item.bubble.map_or_else(|| (natural[0] / (x1 - x0)).max(natural[1] / (y1 - y0)).max(0.24), |bubble| bubble[0] / FRAME_SIZE[0]);
                let middle = [(x0 + x1) / 2.0, (y0 + y1) / 2.0];
                [x - middle[0] * scale, y - middle[1] * scale, x + (FRAME_SIZE[0] - middle[0]) * scale, y + (FRAME_SIZE[1] - middle[1]) * scale]
            }
            voice => {
                // Gold line, gap and thin line.
                let border = if voice == Voice::Uriel { 28.0 } else { 0.0 };
                if voice == Voice::Uriel {
                    shape = "plaque";
                }
                let own = around(item.bubble.unwrap_or([natural[0] + border, natural[1] + border]));
                item.cover.map_or(own, |[x0, y0, x1, y1]| [own[0].min(x0 - 5.0), own[1].min(y0 - 5.0), own[2].max(x1 + 5.0), own[3].max(y1 + 5.0)])
            }
        };
        let mut placed = Self {
            centre: if item.frame.is_some() || item.voice == Voice::Ring { item.at } else { [(outer[0] + outer[2]) / 2.0, (outer[1] + outer[3]) / 2.0] },
            outer,
            radii,
            shape,
            outline: String::new(),
            tails: Vec::new(),
            checked: Vec::new(),
            effect,
            cloud,
        };
        placed.tails = placed.drawn_tails(item);
        if let Some(tip) = item.tail.filter(|_| item.frame.is_none()) {
            placed.checked = placed.tail_to_check(item, tip);
        }
        if outline.is_empty() {
            let body = if shape == "balloon" {
                placed.body(item)
            } else {
                vec![[outer[0], outer[1]], [outer[2], outer[1]], [outer[2], outer[3]], [outer[0], outer[3]]]
            };
            for part in std::iter::once(body).chain(placed.tails.iter().filter(|tail| tail.points.len() > 2).map(|tail| tail.points.clone())) {
                outline.polygon(&path::simplified(&path::turned_alike(part), 0.1));
            }
        }
        placed.outline = outline.as_str().to_owned();
        placed
    }

    /// The outline of a balloon without its tails. Joined balloons are always plain.
    fn body(&self, item: &Item) -> Vec<Point> {
        if item.group().is_some() {
            shapes::balloon(item.at, self.radii)
        } else if item.thought {
            self.cloud.clone()
        } else if item.burst {
            shapes::burst(item.at, self.radii)
        } else if item.radio && NEWER_SHAPES {
            shapes::radio_balloon(item.at, self.radii)
        } else {
            shapes::balloon(item.at, self.radii)
        }
    }

    fn drawn_tails(&self, item: &Item) -> Vec<Tail> {
        let tips = item.all_tails();
        let dots = |tip: Point| {
            self.trail(item, tip).unwrap_or_else(|| {
                // There is no room for dots, but the editor still needs the ends.
                let root = [tip[0].max(self.outer[0]).min(self.outer[2]), tip[1].max(self.outer[1]).min(self.outer[3])];
                Tail {
                    points: Vec::new(),
                    tip,
                    root,
                    control: [(root[0] + tip[0]) / 2.0, (root[1] + tip[1]) / 2.0],
                    width: item.tail_width.unwrap_or(22.0),
                    dots: None,
                }
            })
        };
        match item.voice {
            Voice::Speech if item.group().is_some() => item.tail.iter().map(|tip| shapes::balloon_tail(item, *tip, item.bend(), self.radii)).collect(),
            Voice::Speech if item.thought => tips.into_iter().map(dots).collect(),
            Voice::Speech => {
                let bend = if item.burst { item.bend.unwrap_or(0.0) } else { item.bend() };
                tips.into_iter().map(|tip| shapes::balloon_tail(item, tip, bend, self.radii)).collect()
            }
            Voice::Uriel => item.tail.iter().map(|tip| shapes::plaque_tail(item, *tip, inset(self.outer, 5.0))).collect(),
            Voice::Telepathy if item.frame.is_some() => item.tail.into_iter().map(dots).collect(),
            voice if voice.is_box() && item.radio && !item.sms => item.tail.iter().map(|tip| shapes::radio_box_tail(item, *tip, self.outer)).collect(),
            _ => Vec::new(),
        }
    }

    fn trail(&self, item: &Item, tip: Point) -> Option<Tail> {
        if item.frame.is_some() { shapes::frame_dots(item, tip, self.outer) } else { shapes::thought_dots(item, tip, self.radii, &self.cloud) }
    }

    fn tail_to_check(&self, item: &Item, tip: Point) -> Vec<Point> {
        if item.has_dots() {
            return self.trail(item, tip).map_or_else(Vec::new, |tail| shapes::checked_points(item, &tail));
        }
        let tail = match item.voice {
            Voice::Speech => shapes::balloon_tail(item, tip, item.bend(), self.radii),
            voice if voice.is_box() && item.radio => shapes::radio_box_tail(item, tip, self.outer),
            _ => shapes::plaque_tail(item, tip, self.outer),
        };
        shapes::checked_points(item, &tail)
    }

    pub fn draw(&self, fonts: &mut Fonts, item: &Item, block: &Block) -> Ops {
        let mut ops = Ops::default();
        let info = item.voice.info();
        let mut ink = INK;
        match item.voice {
            Voice::Ring => {
                draw_ring(&mut ops, fonts, item);
                return ops;
            }
            Voice::Scripture => {
                draw_scripture(&mut ops, fonts, item, block);
                return ops;
            }
            Voice::Sfx => {
                if let Some(effect) = &self.effect {
                    effect.draw(&mut ops, item.colour);
                }
                return ops;
            }
            Voice::Speech => {
                let fill = SPEECH_FILLS[item.fill].1;
                let tails = self.tails.iter().filter(|tail| !tail.points.is_empty()).map(|tail| tail.points.clone());
                ops.merged(std::iter::once(self.body(item)).chain(tails), fill);
                if item.thought {
                    for tail in &self.tails {
                        ops.dots(tail.dots, fill, 3.0);
                    }
                }
            }
            Voice::Uriel => {
                ops.fill(&rectangle(self.outer), GOLD);
                for tail in &self.tails {
                    let mut d = Path::default();
                    d.line(&path::simplified(&tail.points, 0.02));
                    ops.stroke(&d, GOLD, 10.0);
                }
                let mut d = rectangle(inset(self.outer, 5.0));
                for tail in &self.tails {
                    d.polygon(&path::simplified(&path::turned_alike(tail.points.clone()), 0.02));
                }
                ops.fill(&d, IVORY);
                ops.frame(inset(self.outer, 12.0), THIN_GOLD, 2.0);
            }
            Voice::Telepathy => {
                if let Some(frame) = item.frame {
                    ops.image(if frame == 0 { "frames/cream.webp" } else { "frames/blue.webp" }, self.outer);
                    for tail in &self.tails {
                        ops.dots(tail.dots, FRAMES[frame].1, 2.5);
                    }
                }
            }
            Voice::Caption | Voice::Voiceover | Voice::Verse => {
                let fill = info.fill.unwrap_or(PARCHMENT);
                if item.sms {
                    ink = WHITE;
                    draw_sms(&mut ops, self.outer);
                } else if item.radio {
                    ops.merged(std::iter::once(shapes::radio_box(self.outer)).chain(self.tails.iter().map(|tail| tail.points.clone())), fill);
                } else if item.voice == Voice::Verse {
                    if item.style == Some("filigree") { draw_filigree(&mut ops, self.outer) } else { draw_ribbon(&mut ops, self.outer) }
                } else if item.style == Some("parchment") {
                    draw_parchment(&mut ops, self.outer, fill);
                    ops.frame(self.outer, INK, 4.0);
                    if self.outer[2] - self.outer[0] > 30.0 && self.outer[3] - self.outer[1] > 30.0 {
                        ops.frame(inset(self.outer, 8.0), "#c4b292", 1.5);
                    }
                } else if item.style != Some("borderless") {
                    ops.boxed(self.outer, fill, INK, 4.0);
                }
                if item.voice == Voice::Verse && !item.sms {
                    ink = SEPIA_INK;
                }
            }
        }
        let top = self.centre[1] - block.height / 2.0;
        let edge = (item.style == Some("borderless")).then_some(PARCHMENT);
        draw_words(&mut ops, fonts, item, block, [self.centre[0] - block.width / 2.0, top], ink, edge);
        ops
    }
}

/// Paint the words of a block. `corner` is the top left one of the space that they fill.
fn draw_words(ops: &mut Ops, fonts: &mut Fonts, item: &Item, block: &Block, corner: Point, ink: &'static str, edge: Option<&str>) {
    let mut d = Path::default();
    let mut colour = ink;
    for_each_piece(item, block, corner, |piece, at| {
        let own = piece.colour.unwrap_or(ink);
        if own != colour || edge.is_some() {
            ops.fill(&std::mem::take(&mut d), colour);
            colour = own;
        }
        draw_piece(&mut d, fonts, piece, at, |p| p);
        if let Some(edge) = edge {
            // The light edge of each run goes on top of the one before it, as in letter_page.py.
            ops.stroke(&d, edge, 5.0);
        }
    });
    ops.fill(&d, colour);
}

fn for_each_piece(item: &Item, block: &Block, corner: Point, mut each: impl FnMut(&Piece, Point)) {
    for (row, line) in block.lines.iter().enumerate() {
        let mut x = corner[0] + if item.is_centred() { (block.width - line.width) / 2.0 } else { 0.0 };
        let baseline = corner[1] + block.capitals + row as f64 * block.lead;
        for piece in &line.pieces {
            each(piece, [x, baseline - piece.rise / SS]);
            x += piece.advance / SS;
        }
    }
}

/// Add the letters of one piece to a path. `place` can bend the page that they are on.
fn draw_piece(d: &mut Path, fonts: &mut Fonts, piece: &Piece, at: Point, place: impl Fn(Point) -> Point) {
    let scale = piece.scale.exact / SS;
    let mut x = at[0];
    for glyph in piece.glyphs.iter() {
        let outline = fonts.outline(piece.role, glyph.id);
        let from = [x + f64::from(glyph.dx) * scale, at[1] - f64::from(glyph.dy) * scale];
        d.glyph(&outline, |p| place([from[0] + p[0] * scale, from[1] - p[1] * scale]));
        x += glyph.advance_at(&piece.scale) / SS;
    }
}

fn draw_scripture(ops: &mut Ops, fonts: &mut Fonts, item: &Item, block: &Block) {
    const PAD: f64 = 16.0;
    let (w, h) = (block.width + 2.0 * PAD, block.height + 2.0 * PAD);
    let warp = item.quad.and_then(|quad| shapes::Perspective::new([[0.0, 0.0], [w, 0.0], [w, h], [0.0, h]], quad));
    let bend = item.bend.unwrap_or(0.0).clamp(-2.0, 2.0);
    // letter_page.py puts flat scripture on whole pixels.
    let origin = if warp.is_some() { [0.0, 0.0] } else { item.at.map(f64::round_ties_even) };
    let mut red = Path::default();
    let mut d = Path::default();
    let mut gold = Path::default();
    for_each_piece(item, block, [origin[0] + PAD, origin[1] + PAD], |piece, at| {
        let d = match piece.colour {
            Some(RUBRIC) => &mut red,
            Some(_) => &mut gold,
            None => &mut d,
        };
        draw_piece(d, fonts, piece, at, |p| {
            warp.as_ref().map_or(p, |warp| {
                let u = if w > 0.0 { p[0] / w } else { 0.0 };
                let dy = bend * w * 4.0 * u * (1.0 - u);
                warp.place([p[0], p[1] + dy])
            })
        });
    });
    ops.ink(&d, SEPIA_INK);
    ops.ink(&red, RUBRIC);
    ops.ink(&gold, MUSIC_GOLD);
}

/// Words around a circle: the first line along the top, and the second, if there is one, along the bottom.
fn draw_ring(ops: &mut Ops, fonts: &mut Fonts, item: &Item) {
    let radius = item.radius.unwrap_or(250.0);
    let role = item.voice.info().regular;
    let size = item.type_size().0 * SS;
    let space = size * item.tracking.unwrap_or(0.08);
    let (ascent, descent) = fonts.vertical(role, size);
    let middle = (ascent + descent) / 2.0;
    let scale = fonts.scale(role, size);
    let mut d = Path::default();
    for (row, line) in item.lines.iter().take(2).enumerate() {
        let bottom = row == 1;
        let way = if bottom { -1.0 } else { 1.0 };
        let letters: Vec<(String, f64)> = line.chars().map(|c| (c.to_string(), fonts.length(role, size, &c.to_string()))).collect();
        let total: f64 = letters.iter().map(|(_, width)| width + space).sum::<f64>() - space;
        let mut angle = shapes::ring_start(total / SS / radius, bottom);
        for (letter, width) in &letters {
            let at = angle + way * width / 2.0 / SS / radius;
            let (sin, cos) = at.sin_cos();
            let centre = [item.at[0] + radius * cos, item.at[1] + radius * sin];
            // The way that the letter reads, along the circle.
            let (right, down) = ([-sin * way, cos * way], [-cos * way, -sin * way]);
            let mut x = -width / 2.0;
            for glyph in fonts.shape(role, letter).iter() {
                let outline = fonts.outline(role, glyph.id);
                d.glyph(&outline, |p| {
                    let (across, below) = ((x + p[0] * scale.exact) / SS, (middle - p[1] * scale.exact) / SS);
                    [centre[0] + right[0] * across + down[0] * below, centre[1] + right[1] * across + down[1] * below]
                });
                x += glyph.advance_at(&scale);
            }
            angle += way * (width + space) / SS / radius;
        }
    }
    if item.lines.len() > 1 {
        for way in [-1.0, 1.0] {
            d.ellipse([item.at[0] + way * radius, item.at[1]], size * 0.14 / SS);
        }
    }
    ops.fill(&d, INK);
}

fn draw_sms(ops: &mut Ops, bounds: Bounds) {
    let [_, _, x1, y1] = bounds;
    let mut d = Path::default();
    d.rounded(bounds, 26.0);
    d.polygon(&path::turned_alike(vec![[x1 - 24.0, y1 - 8.0], [x1 + 10.0, y1 + 4.0], [x1 - 4.0, y1 - 22.0]]));
    ops.fill(&d, SMS_BLUE);
}

/// A shape that gets darker toward the edges of a box around it, as aged paper does.
fn draw_aged(ops: &mut Ops, shape: &[Point], bounds: Bounds, fill: &str, strength: f64, power: f64) {
    let mut whole = Path::default();
    whole.polygon(shape);
    ops.fill(&whole, fill);
    let stops = blend(channels(fill), channels(VERSE_EDGE), |t| strength * t.powf(power));
    let [x0, y0, x1, y1] = bounds;
    let middle = [(x0 + x1) / 2.0, (y0 + y1) / 2.0];
    let corners = [[x0, y0], [x1, y0], [x1, y1], [x0, y1]];
    // The darkness depends on the nearest side, so each side has a triangle of its own.
    for side in 0..4 {
        let (from, to) = (corners[side], corners[(side + 1) % 4]);
        let part = clipped(shape, [middle, from, to]);
        let mut d = Path::default();
        d.polygon(&part);
        let end = if side % 2 == 0 { [middle[0], from[1]] } else { [from[0], middle[1]] };
        ops.gradient(&d, middle, end, &stops, 0.0);
    }
}

/// The part of a shape inside a triangle.
fn clipped(shape: &[Point], triangle: [Point; 3]) -> Vec<Point> {
    let mut points = shape.to_vec();
    for i in 0..3 {
        let (a, b) = (triangle[i], triangle[(i + 1) % 3]);
        let side = |p: Point| (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]);
        let mut kept = Vec::with_capacity(points.len() + 4);
        for (k, point) in points.iter().enumerate() {
            let before = points[(k + points.len() - 1) % points.len()];
            let (was, is) = (side(before), side(*point));
            if (was < 0.0) != (is < 0.0) {
                let t = was / (was - is);
                kept.push([before[0] + (point[0] - before[0]) * t, before[1] + (point[1] - before[1]) * t]);
            }
            if is >= 0.0 {
                kept.push(*point);
            }
        }
        points = kept;
        if points.is_empty() {
            break;
        }
    }
    points
}

fn draw_parchment(ops: &mut Ops, bounds: Bounds, fill: &str) {
    let [x0, y0, x1, y1] = bounds;
    ops.shadow(&rectangle([x0 + 6.0, y0 + 6.0, x1 + 6.0, y1 + 6.0]), "#1c140e", 72.0 / 255.0, 5.0);
    draw_aged(ops, &[[x0, y0], [x1, y0], [x1, y1], [x0, y1]], bounds, fill, 0.55, 2.6);
}

fn draw_filigree(ops: &mut Ops, bounds: Bounds) {
    draw_parchment(ops, bounds, VERSE_PARCHMENT);
    ops.frame(bounds, "#846226", 5.0);
    let inner = inset(bounds, 11.0);
    ops.frame(inner, GOLD, 2.0);
    let arm = 38.0f64.min((bounds[2] - bounds[0]) / 5.0).min((bounds[3] - bounds[1]) / 4.0);
    let (mut brackets, mut rims, mut studs) = (Path::default(), Path::default(), Path::default());
    for (x, right) in [(inner[0], 1.0), (inner[2], -1.0)] {
        for (y, down) in [(inner[1], 1.0), (inner[3], -1.0)] {
            brackets.move_to([x + right * arm, y + down * 4.0]);
            brackets.quad_to([x + right * 10.0, y + down * 10.0], [x + right * 4.0, y + down * arm]);
            rims.ellipse([x + right * 14.0, y + down * 14.0], 5.0);
            studs.ellipse([x + right * 14.0, y + down * 14.0], 4.0);
        }
    }
    ops.stroke(&brackets, GOLD, 3.0);
    ops.fill(&rims, SEPIA_INK);
    ops.fill(&studs, GOLD);
}

/// An old scroll with curled ends.
fn draw_ribbon(ops: &mut Ops, bounds: Bounds) {
    let [x0, y0, x1, y1] = bounds;
    let (w, h) = (x1 - x0, y1 - y0);
    let curl = (w / 14.0).clamp(12.0, 22.0);
    let drop = (h / 8.0).clamp(8.0, 14.0);
    let bow = (h / 24.0).clamp(3.0, 7.0);
    let middle = [(x0 + x1) / 2.0, (y0 + y1) / 2.0];
    let mut body: Vec<Point> = shapes::curve([x0 + curl / 2.0, y0], [middle[0], y0 - bow], [x1 - curl / 2.0, y0], 24).collect();
    body.extend([[x1, y0 + drop / 2.0], [x1 - curl / 3.0, middle[1]], [x1, y1 - drop / 2.0]]);
    body.extend(shapes::curve([x1 - curl / 2.0, y1], [middle[0], y1 + bow], [x0 + curl / 2.0, y1], 24));
    body.extend([[x0, y1 - drop / 2.0], [x0 + curl / 3.0, middle[1]], [x0, y0 + drop / 2.0]]);
    let mut shadow = Path::default();
    shadow.polygon(&body.iter().map(|p| [p[0] + 6.0, p[1] + 6.0]).collect::<Vec<_>>());
    ops.shadow(&shadow, "#20160e", 78.0 / 255.0, 5.0);
    let mut curls = Path::default();
    for (x, out) in [(x0, -1.0), (x1, 1.0)] {
        curls.polygon(&[[x, y0 + drop / 2.0], [x + out * curl / 2.0, y0 + drop], [x + out * curl / 3.0, y1 - drop / 2.0], [x - out * curl / 2.0, y1]]);
    }
    ops.fill(&curls, VERSE_FOLD);
    ops.stroke(&curls, SEPIA_INK, 2.8);
    let around = path::bounds(&body);
    draw_aged(ops, &body, around, VERSE_PARCHMENT, 0.65, 2.3);
    let mut line = Path::default();
    line.polygon(&body);
    ops.stroke(&line, SEPIA_INK, 3.2);
}

/// Balloons that share one outline. All of them are plain, as in letter_page.py.
pub fn draw_joined(fonts: &mut Fonts, group: &[(&Item, &Block, &Placed)]) -> Ops {
    let mut ops = Ops::default();
    ops.merged(group.iter().flat_map(|(item, _, placed)| std::iter::once(placed.body(item)).chain(placed.tails.iter().map(|tail| tail.points.clone()))), WHITE);
    for (item, block, placed) in group {
        let corner = [placed.centre[0] - block.width / 2.0, placed.centre[1] - block.height / 2.0];
        draw_words(&mut ops, fonts, item, block, corner, INK, None);
    }
    ops
}
