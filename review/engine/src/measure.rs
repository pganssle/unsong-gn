//! Measuring words, and finding the breaks that make lines even.

use std::rc::Rc;

use crate::font::{Fonts, Glyph, Role, SS, Scale};
use crate::item::{Item, MOST_LINES, MOST_WORDS};
use crate::path::Point;
use crate::voice::{FRAME_INSIDE, FRAME_SIZE, MUSIC_GOLD, RUBRIC, Voice};
use crate::words;

const SMALL_CAPS: f64 = 0.78;
/// Added to each of Uriel's word spaces, as a share of the type size.
const WORD_SPACE: f64 = 0.125;
/// T and Y leave less visible space before them.
const BEFORE_T_AND_Y: f64 = 0.07;
/// How strongly to avoid starting a sentence at the end of a line.
const STRANDED: f64 = 0.12;
/// A line of narration this much shorter than the widest one is worth a note, unless it is the last.
const UNEVEN: f64 = 0.8;
/// How much closer to the widest line the shortest one must get, for other breaks to be worth a note.
const LEAST_GAIN: f64 = 0.1;
/// Between the words and the edge of a "bubble".
const LEAST_ROOM: f64 = 10.0;
/// A small margin makes it smaller.
fn least_room(item: &Item) -> f64 {
    LEAST_ROOM * item.margin.min(1.0)
}
/// Beside and above the words in a balloon.
const LEAST_PADDING: [f64; 2] = [35.0, 26.0];
/// 2 is an ellipse; higher numbers are squarer.
pub const ROUND: f64 = 2.7;

/// Some letters in one font, and how far to move on after them, in pixels at the measuring size.
#[derive(Clone, Debug)]
pub struct Piece {
    pub glyphs: Rc<[Glyph]>,
    pub role: Role,
    pub scale: Scale,
    pub advance: f64,
    pub rise: f64,
    pub colour: Option<&'static str>,
}

#[derive(Clone, Debug)]
pub struct Line {
    pub pieces: Vec<Piece>,
    /// In page pixels.
    pub width: f64,
}

/// The words of an item, measured. Nothing here depends on where the item is.
#[derive(Clone, Debug)]
pub struct Block {
    pub lines: Vec<Line>,
    pub width: f64,
    /// From the top of the first capitals to the last baseline.
    pub height: f64,
    pub capitals: f64,
    pub size: f64,
    pub lead: f64,
    pub better_breaks: Option<Vec<usize>>,
    pub unpaired: bool,
}

struct Typesetter<'a> {
    fonts: &'a mut Fonts,
    item: &'a Item,
    size: f64,
    pieces: Vec<Piece>,
    unpaired: bool,
}

impl Typesetter<'_> {
    fn piece(&mut self, role: Role, size: f64, text: &str) -> Piece {
        let glyphs = self.fonts.shape(role, text);
        let scale = self.fonts.scale(role, size);
        let advance = glyphs.iter().map(|g| g.advance_at(&scale)).sum();
        Piece { glyphs, role, scale, advance, rise: 0.0, colour: None }
    }

    /// Separate letters with extra space between them, still kerned.
    fn spaced(&mut self, role: Role, run: &str, space: f64, colour: Option<&'static str>) {
        let mut letters: Vec<char> = run.chars().collect();
        if matches!(role, Role::Speech | Role::SpeechAccent) {
            // The font picks the I without crossbars from its neighbours, which it can't see in single letters.
            // As in a regular expression, each letter is judged by the original ones around it.
            let original = letters.clone();
            let is_letter = |i: Option<usize>| i.and_then(|i| original.get(i)).is_some_and(|c| c.is_alphabetic());
            for (i, letter) in letters.iter_mut().enumerate() {
                if *letter == 'I' && (is_letter(i.checked_sub(1)) || is_letter(Some(i + 1))) {
                    *letter = 'i';
                }
            }
        }
        let size = self.size * SS;
        for (i, letter) in letters.iter().enumerate() {
            let text = letter.to_string();
            let mut piece = self.piece(role, size, &text);
            if let Some(after) = letters.get(i + 1) {
                let pair = self.fonts.length(role, size, &format!("{letter}{after}"));
                piece.advance = pair - self.fonts.length(role, size, &after.to_string());
            }
            piece.advance += space;
            piece.colour = colour;
            self.pieces.push(piece);
        }
    }

    /// Title case in capitals of two sizes, letterspaced but still kerned.
    fn small_capitals(&mut self, line: &str) {
        let (role, size) = (self.item.voice.info().regular, self.size * SS);
        let letters: Vec<(char, f64)> =
            line.chars().flat_map(|c| c.to_uppercase().map(move |upper| (upper, if c.is_lowercase() { size * SMALL_CAPS } else { size }))).collect();
        for (i, &(letter, own)) in letters.iter().enumerate() {
            let mut piece = self.piece(role, own, &letter.to_string());
            let next = letters.get(i + 1);
            if letter == ' ' {
                // Python counts the letter before the first one from the end of the line.
                let before = letters[i.checked_sub(1).unwrap_or(letters.len() - 1)].0;
                let narrow = matches!(next, Some(('T' | 'Y', _))) && before.is_alphabetic();
                piece.advance += (WORD_SPACE + if narrow { BEFORE_T_AND_Y } else { 0.0 }) * size;
            } else if let Some(&(after, other)) = next.filter(|(after, _)| *after != ' ') {
                let smaller = own.min(other);
                let pair = self.fonts.length(role, smaller, &format!("{letter}{after}"));
                let apart = self.fonts.length(role, smaller, &letter.to_string()) + self.fonts.length(role, smaller, &after.to_string());
                piece.advance += pair - apart + self.item.tracking() * size;
            }
            self.pieces.push(piece);
        }
    }

    /// One stretch of text in the regular or the accent font.
    fn stretch(&mut self, text: &str, role: Role, colour: Option<&'static str>) {
        let kind = |c: char| {
            if words::is_hebrew(c) {
                1
            } else if words::is_music(c) {
                2
            } else if words::is_superscript(c) {
                3
            } else {
                0
            }
        };
        let space = self.item.tracking() * self.size * SS;
        let mut rest = text;
        while let Some(first) = rest.chars().next() {
            let end = rest.find(|c| kind(c) != kind(first)).unwrap_or(rest.len());
            let (run, after) = rest.split_at(end);
            rest = after;
            match kind(first) {
                3 => {
                    let digits: String = run.chars().map(words::plain_digit).collect();
                    let piece = self.piece(role, self.size * 0.62 * SS, &digits);
                    self.pieces.push(Piece { rise: self.size * 0.36 * SS, colour, ..piece });
                }
                2 => {
                    let piece = self.piece(Role::Music, self.size * 1.15 * SS, run);
                    self.pieces.push(Piece { colour: Some(MUSIC_GOLD), ..piece });
                }
                is_hebrew => {
                    let role = if is_hebrew == 1 && !self.fonts.has(role, first) { Role::Hebrew } else { role };
                    if space != 0.0 {
                        self.spaced(role, run, space, colour);
                    } else {
                        let piece = self.piece(role, self.size * SS, run);
                        self.pieces.push(Piece { colour, ..piece });
                    }
                }
            }
        }
    }

    fn emphasised(&mut self, text: &str, colour: Option<&'static str>) {
        let voice = self.item.voice.info();
        let Some(accent) = voice.accent else { return self.stretch(text, voice.regular, colour) };
        let mut parts = 0;
        for (i, part) in text.split(['*', '_']).enumerate() {
            self.stretch(part, if i % 2 == 0 { voice.regular } else { accent }, colour);
            parts += 1;
        }
        self.unpaired |= parts % 2 == 0;
    }

    fn line(mut self, line: &str) -> (Vec<Piece>, bool) {
        if self.item.voice.info().small_caps {
            self.small_capitals(line);
            return (self.pieces, false);
        }
        let capitals;
        let mut rest = line;
        if self.item.voice.is_comic() {
            capitals = line.to_uppercase();
            rest = &capitals;
        }
        // {These words} are in red in scripture.
        while self.item.voice == Voice::Scripture {
            let Some((open, close)) = rest.find('{').and_then(|open| Some((open, open + rest[open..].find('}')?))) else { break };
            self.emphasised(&rest[..open], None);
            self.emphasised(&rest[open + 1..close], Some(RUBRIC));
            rest = &rest[close + 1..];
        }
        if !rest.is_empty() {
            self.emphasised(rest, None);
        }
        (self.pieces, self.unpaired)
    }
}

fn set_line(fonts: &mut Fonts, item: &Item, size: f64, line: &str) -> (Line, bool) {
    let (pieces, unpaired) = Typesetter { fonts, item, size, pieces: Vec::new(), unpaired: false }.line(line);
    // No space after the last letter.
    let extra = if item.voice.info().small_caps { 0.0 } else { item.tracking.unwrap_or(0.0) * size };
    let width = pieces.iter().map(|p| p.advance).sum::<f64>() / SS - extra;
    (Line { pieces, width }, unpaired)
}

fn line_width(fonts: &mut Fonts, item: &Item, line: &str) -> f64 {
    set_line(fonts, item, item.type_size().0, line).0.width
}

impl Block {
    pub fn new(fonts: &mut Fonts, item: &Item) -> Self {
        let (size, lead) = item.type_size();
        let set: Vec<(Line, bool)> = item.lines.iter().map(|line| set_line(fonts, item, size, line)).collect();
        let unpaired = set.iter().any(|(_, unpaired)| *unpaired);
        let lines: Vec<Line> = set.into_iter().map(|(line, _)| line).collect();
        let capitals = fonts.capital_height(item.voice.info().regular, size * SS) / SS;
        let mut block = Self {
            width: lines.iter().map(|l| l.width).fold(f64::NEG_INFINITY, f64::max),
            height: (lines.len() - 1) as f64 * lead + capitals,
            lines,
            capitals,
            size,
            lead,
            better_breaks: None,
            unpaired,
        };
        block.better_breaks = block.find_better_breaks(fonts, item);
        block
    }

    /// How far the corners of each centred line are from the middle of the words, across and up or down.
    pub fn corners(&self) -> impl Iterator<Item = Point> {
        self.lines.iter().enumerate().flat_map(|(i, line)| {
            let top = -self.height / 2.0 + i as f64 * self.lead;
            [[line.width / 2.0, top.abs()], [line.width / 2.0, (top + self.capitals).abs()]]
        })
    }

    /// The smallest "bubble" that the block of words fits in. Those in a balloon must also clear its rounded corners.
    pub fn least_bubble(&self, item: &Item) -> Point {
        if item.frame.is_some() {
            let [x0, y0, x1, y1] = FRAME_INSIDE;
            let scale = (self.width / (x1 - x0)).max(self.height / (y1 - y0));
            return [FRAME_SIZE[0] * scale, FRAME_SIZE[1] * scale];
        }
        let border = if item.voice == Voice::Uriel {
            18.0
        } else if item.voice.is_box() {
            4.0
        } else {
            0.0
        };
        let room = 2.0 * (least_room(item) + border);
        [self.width + room, self.height + room]
    }

    pub fn fits(&self, item: &Item) -> bool {
        let Some(bubble) = item.bubble else { return true };
        let least = self.least_bubble(item);
        if bubble[0] < least[0] || bubble[1] < least[1] {
            return false;
        }
        let [a, b] = bubble.map(|length| length / 2.0 - least_room(item));
        item.voice != Voice::Speech || self.corners().all(|[x, y]| (x / a).powf(ROUND) + (y / b).powf(ROUND) <= 1.0)
    }

    /// Whether the words fit in the item's "bubble" with the whole margin around them, give or take a pixel.
    pub fn roomy(&self, item: &Item) -> bool {
        let Some([w, h]) = item.bubble.map(|bubble| bubble.map(|length| length + 1.0)) else { return true };
        let [x, y] = item.padding();
        if item.frame.is_some() {
            let [x0, y0, x1, y1] = FRAME_INSIDE;
            return (self.width + 2.0 * x) / (x1 - x0) <= w / FRAME_SIZE[0] && (self.height + 2.0 * y) / (y1 - y0) <= h / FRAME_SIZE[1];
        }
        if item.voice != Voice::Speech {
            let border = if item.voice == Voice::Uriel { 28.0 } else { 0.0 };
            return self.width + 2.0 * x + border <= w && self.height + 2.0 * y + border <= h;
        }
        let [side, above] = LEAST_PADDING.map(|length| length * item.margin);
        self.width / 2.0 + side <= w / 2.0
            && self.height / 2.0 + above <= h / 2.0
            && self.corners().all(|[across, up]| ((across + x) * 2.0 / w).powf(ROUND) + ((up + y / 2.0) * 2.0 / h).powf(ROUND) <= 1.0)
    }

    /// Half width and half height of a balloon: the smallest rounded one that clears every line, unless it has a "bubble".
    pub fn radii(&self, item: &Item) -> Point {
        if let Some([w, h]) = item.bubble {
            return [w / 2.0, h / 2.0];
        }
        let pad = item.padding();
        let corners: Vec<Point> = self.corners().map(|[x, y]| [x + pad[0], y + pad[1] / 2.0]).collect();
        let [side, above] = LEAST_PADDING.map(|length| length * item.margin);
        let first = self.height / 2.0 + above;
        // Counted as numpy.arange() does, where rounding can add a step.
        let steps = (self.height / 2.0 + above.max(LEAST_PADDING[1]) * 3.0 - first).ceil() as usize;
        let mut best = (f64::INFINITY, self.width / 2.0 + side, first);
        for step in 0..steps {
            let b = first + step as f64;
            let widest = |a: f64, [x, y]: &Point| a.max(x / (1.0 - (y / b).powf(ROUND)).powf(1.0 / ROUND));
            let a = corners.iter().fold(self.width / 2.0 + side, widest);
            let cost = a * b * (1.0 + 0.15 * (a / b / 1.8).ln().abs());
            if cost < best.0 {
                best = (cost, a, b);
            }
        }
        [best.1, best.2]
    }

    /// Breaks that make uneven narration clearly more even on as many lines, in a box that is no wider.
    fn find_better_breaks(&self, fonts: &mut Fonts, item: &Item) -> Option<Vec<usize>> {
        let share = shortest_share(self.lines.iter().map(|l| l.width));
        if !item.voice.is_box() || share >= UNEVEN {
            return None;
        }
        let text = item.lines.join(" ");
        let loose: Vec<String> = text.split_whitespace().map(str::to_owned).collect();
        if text.contains(['*', '_']) || loose.len() < item.lines.len() {
            return None; // emphasis can run over several words, and a break inside it would lose its partner
        }
        let breaks = even_breaks(fonts, item, &loose, item.lines.len()).ok()?;
        let lines = words::broken(&loose, &breaks, false);
        let widths: Vec<f64> = lines.iter().map(|line| line_width(fonts, item, line)).collect();
        let narrower = widths.iter().copied().fold(0.0, f64::max) <= self.width;
        let gains = shortest_share(widths.into_iter()) >= share + LEAST_GAIN;
        let stranded = |lines: &[String]| lines[..lines.len() - 1].iter().filter(|line| words::line_strands(line)).count();
        let keeps_sense = words::pauses(&lines) >= words::pauses(&item.lines) && stranded(&lines) <= stranded(&item.lines);
        let quotes = lines[..lines.len() - 1].iter().any(|line| words::opens_quote(line));
        (narrower && gains && keeps_sense && !quotes).then_some(breaks)
    }
}

/// The shortest line's share of the widest one. The last line doesn't count, because it may end early.
fn shortest_share(widths: impl ExactSizeIterator<Item = f64>) -> f64 {
    let count = widths.len();
    if count < 2 {
        return 1.0;
    }
    let (mut least, mut most) = (f64::INFINITY, f64::NEG_INFINITY);
    for (i, width) in widths.enumerate() {
        most = most.max(width);
        if i + 1 < count {
            least = least.min(width);
        }
    }
    if most > 0.0 { least / most } else { 1.0 }
}

/// The number of words on each of `count` lines that makes them as even as possible, in the type of the item.
///
/// letter_page.py measures every possible line. That gives the same widths as adding up the words and the spaces
/// between them, as long as no letter changes because of one beyond the next space, and it is much slower.
pub fn even_breaks(fonts: &mut Fonts, item: &Item, loose: &[String], count: usize) -> Result<Vec<usize>, String> {
    let total = loose.len();
    if count == 0 || count > total || total > MOST_WORDS || count > MOST_LINES {
        return Err(format!("{total} words can't be broken into {count} lines."));
    }
    let size = if count == 1 { item.type_size().0 } else { item.size.unwrap_or(item.voice.info().size).max(1.0) };
    let mut width = |text: &str| set_line(fonts, item, size, text).0.width;
    // Where each word starts and ends if they are all on one line.
    let own: Vec<f64> = loose.iter().map(|word| width(word.trim_end_matches(words::GLUE))).collect();
    let mut starts = vec![0.0; total];
    for i in 1..total {
        let pair = words::together(&loose[i - 1..=i]).replace("- ", "-");
        starts[i] = starts[i - 1] + width(&pair) - own[i];
    }
    let span = |start: usize, end: usize| starts[end - 1] + own[end - 1] - starts[start];
    let goal = span(0, total) / count as f64;
    // For each end, the last start from which the line would strand the beginning of a sentence.
    let strands: Vec<Option<usize>> =
        (0..=total).map(|end| (end < total).then(|| (end.saturating_sub(4)..end).rev().find(|start| words::strands(&loose[*start..end]))).flatten()).collect();
    let cost_of = |start: usize, end: usize| {
        let stranded = strands[end].is_some_and(|last| start <= last);
        (span(start, end) - goal).powi(2) + if stranded { STRANDED * goal * goal } else { 0.0 }
    };
    // best[line][end] is the least cost of putting the first `end` words on that many lines, and where the last line starts.
    let mut best: Vec<Vec<(f64, usize)>> = vec![vec![(f64::INFINITY, 0); total + 1]; count + 1];
    best[0][0].0 = 0.0;
    for line in 1..=count {
        for end in line..=total - (count - line) {
            let mut least = (f64::INFINITY, 0);
            for (start, (before, _)) in best[line - 1].iter().enumerate().take(end).skip(line - 1) {
                let cost = before + cost_of(start, end);
                if cost < least.0 {
                    least = (cost, start);
                }
            }
            best[line][end] = least;
        }
    }
    let mut breaks = vec![0; count];
    let mut end = total;
    for line in (1..=count).rev() {
        let start = best[line][end].1;
        breaks[line - 1] = end - start;
        end = start;
    }
    Ok(breaks)
}

/// The breaks for a line of the script whose old ones no longer add up.
pub fn first_breaks(fonts: &mut Fonts, item: &Item) -> Option<Vec<usize>> {
    let mut probe = item.clone();
    probe.size = None;
    probe.tracking = None;
    probe.lines = vec![String::new()];
    let width = line_width(fonts, &probe, &item.script_words.join(" "));
    let good = if matches!(item.voice, Voice::Caption | Voice::Voiceover) { 560.0 } else { 420.0 };
    let count = (width / good).round_ties_even().clamp(1.0, MOST_LINES as f64) as usize;
    even_breaks(fonts, &probe, &item.script_words, count.min(item.script_words.len())).ok()
}
