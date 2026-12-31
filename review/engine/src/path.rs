//! Writes SVG paths and other JSON fragments. Positions are rounded to 1/100 of a page pixel.

use std::fmt::Write;

use crate::font::Segment;

pub type Point = [f64; 2];
pub type Bounds = [f64; 4];

/// Nothing on a page is further out than this, so bad input can't make the numbers grow without limit.
const FURTHEST: f64 = 100_000.0;

fn hundredths(value: f64) -> i64 {
    if value.is_finite() { (value.clamp(-FURTHEST, FURTHEST) * 100.0).round() as i64 } else { 0 }
}

/// An SVG path. It uses relative steps, which are short, but works them out from rounded positions, so that
/// the rounding doesn't add up.
#[derive(Default, Clone)]
pub struct Path {
    text: String,
    at: [i64; 2],
    start: [i64; 2],
}

impl Path {
    pub fn is_empty(&self) -> bool {
        self.text.is_empty()
    }

    pub fn as_str(&self) -> &str {
        &self.text
    }

    fn number(&mut self, value: i64, first: bool) {
        if value < 0 {
            self.text.push('-');
        } else if !first {
            self.text.push(' ');
        }
        let value = value.unsigned_abs();
        let mut digits = [0u8; 20];
        let (mut whole, mut n) = (value / 100, 0);
        if whole > 0 || value % 100 == 0 {
            loop {
                digits[n] = b'0' + (whole % 10) as u8;
                n += 1;
                whole /= 10;
                if whole == 0 {
                    break;
                }
            }
        }
        self.text.extend(digits[..n].iter().rev().map(|&d| char::from(d)));
        let part = (value % 100) as u8;
        if part > 0 {
            self.text.push('.');
            self.text.push(char::from(b'0' + part / 10));
            if part % 10 > 0 {
                self.text.push(char::from(b'0' + part % 10));
            }
        }
    }

    fn step(&mut self, letter: char, points: &[Point]) {
        self.text.push(letter);
        let from = self.at;
        for (i, point) in points.iter().enumerate() {
            let to = [hundredths(point[0]), hundredths(point[1])];
            self.number(to[0] - from[0], i == 0);
            self.number(to[1] - from[1], false);
            self.at = to;
        }
    }

    pub fn move_to(&mut self, point: Point) {
        self.at = [hundredths(point[0]), hundredths(point[1])];
        self.start = self.at;
        self.text.push('M');
        self.number(self.at[0], true);
        self.number(self.at[1], false);
    }

    pub fn line_to(&mut self, point: Point) {
        self.step('l', &[point]);
    }

    pub fn quad_to(&mut self, control: Point, point: Point) {
        self.step('q', &[control, point]);
    }

    pub fn cubic_to(&mut self, first: Point, second: Point, point: Point) {
        self.step('c', &[first, second, point]);
    }

    pub fn close(&mut self) {
        self.text.push('z');
        self.at = self.start;
    }

    pub fn polygon(&mut self, points: &[Point]) {
        self.line(points);
        if !points.is_empty() {
            self.close();
        }
    }

    pub fn line(&mut self, points: &[Point]) {
        for (i, point) in points.iter().enumerate() {
            if i == 0 { self.move_to(*point) } else { self.line_to(*point) }
        }
    }

    pub fn rectangle(&mut self, [x0, y0, x1, y1]: Bounds) {
        self.polygon(&[[x0, y0], [x1, y0], [x1, y1], [x0, y1]]);
    }

    pub fn ellipse(&mut self, [x, y]: Point, r: f64) {
        const K: f64 = 0.552_284_75;
        let k = r * K;
        self.move_to([x + r, y]);
        self.cubic_to([x + r, y + k], [x + k, y + r], [x, y + r]);
        self.cubic_to([x - k, y + r], [x - r, y + k], [x - r, y]);
        self.cubic_to([x - r, y - k], [x - k, y - r], [x, y - r]);
        self.cubic_to([x + k, y - r], [x + r, y - k], [x + r, y]);
        self.close();
    }

    pub fn rounded(&mut self, [x0, y0, x1, y1]: Bounds, r: f64) {
        const K: f64 = 1.0 - 0.552_284_75;
        let r = r.min((x1 - x0) / 2.0).min((y1 - y0) / 2.0).max(0.0);
        let k = r * K;
        self.move_to([x0 + r, y0]);
        self.line_to([x1 - r, y0]);
        self.cubic_to([x1 - k, y0], [x1, y0 + k], [x1, y0 + r]);
        self.line_to([x1, y1 - r]);
        self.cubic_to([x1, y1 - k], [x1 - k, y1], [x1 - r, y1]);
        self.line_to([x0 + r, y1]);
        self.cubic_to([x0 + k, y1], [x0, y1 - k], [x0, y1 - r]);
        self.line_to([x0, y0 + r]);
        self.cubic_to([x0, y0 + k], [x0 + k, y0], [x0 + r, y0]);
        self.close();
    }

    /// Add a glyph. `place` turns a point in font units into one on the page.
    pub fn glyph(&mut self, outline: &[Segment], place: impl Fn(Point) -> Point) {
        let at = |p: &[f32; 2]| place([f64::from(p[0]), f64::from(p[1])]);
        for segment in outline {
            match segment {
                Segment::Move(p) => self.move_to(at(p)),
                Segment::Line(p) => self.line_to(at(p)),
                Segment::Quad(a, p) => self.quad_to(at(a), at(p)),
                Segment::Cubic(a, b, p) => self.cubic_to(at(a), at(b), at(p)),
                Segment::Close => self.close(),
            }
        }
    }
}

/// A number as JSON, with at most three decimals. JSON has no infinity, so anything unusable becomes 0.
pub fn number(out: &mut String, value: f64) {
    let rounded = if value.is_finite() { (value * 1000.0).round() / 1000.0 } else { 0.0 };
    let _ = write!(out, "{}", if rounded == 0.0 { 0.0 } else { rounded });
}

pub fn numbers(out: &mut String, values: &[f64]) {
    list(out, values, |out, value| number(out, *value));
}

pub fn list<T>(out: &mut String, values: &[T], mut each: impl FnMut(&mut String, &T)) {
    out.push('[');
    for (i, value) in values.iter().enumerate() {
        if i > 0 {
            out.push(',');
        }
        each(out, value);
    }
    out.push(']');
}

pub fn string(out: &mut String, text: &str) {
    out.push_str(&serde_json::to_string(text).unwrap_or_else(|_| "\"\"".into()));
}

pub fn strings(out: &mut String, values: &[String]) {
    list(out, values, |out, text| string(out, text));
}

/// Drop the points that make no visible difference, less than `tolerance` pixels. The ends always stay.
pub fn simplified(points: &[Point], tolerance: f64) -> Vec<Point> {
    if points.len() < 3 {
        return points.to_vec();
    }
    let mut keep = vec![false; points.len()];
    keep[0] = true;
    keep[points.len() - 1] = true;
    let mut spans = vec![(0, points.len() - 1)];
    while let Some((first, last)) = spans.pop() {
        let (a, b) = (points[first], points[last]);
        let along = [b[0] - a[0], b[1] - a[1]];
        let length = along[0].hypot(along[1]);
        let (mut furthest, mut most) = (first, tolerance);
        for (i, p) in points.iter().enumerate().take(last).skip(first + 1) {
            let offset = [p[0] - a[0], p[1] - a[1]];
            let away = if length > 1e-9 { (offset[0] * along[1] - offset[1] * along[0]).abs() / length } else { offset[0].hypot(offset[1]) };
            if away > most {
                (furthest, most) = (i, away);
            }
        }
        if furthest != first {
            keep[furthest] = true;
            spans.push((first, furthest));
            spans.push((furthest, last));
        }
    }
    points.iter().zip(keep).filter_map(|(p, keep)| keep.then_some(*p)).collect()
}

/// The points in the order that gives a positive area, so that overlapping shapes in one path never cancel out.
pub fn turned_alike(mut points: Vec<Point>) -> Vec<Point> {
    let area: f64 = points.iter().zip(points.iter().cycle().skip(1)).map(|(a, b)| a[0] * b[1] - b[0] * a[1]).sum();
    if area < 0.0 {
        points.reverse();
    }
    points
}

pub fn bounds(points: &[Point]) -> Bounds {
    points
        .iter()
        .fold([f64::INFINITY, f64::INFINITY, f64::NEG_INFINITY, f64::NEG_INFINITY], |b, p| [b[0].min(p[0]), b[1].min(p[1]), b[2].max(p[0]), b[3].max(p[1])])
}
