//! The outlines of balloons, boxes and tails, point by point as letter_page.py draws them.

use std::f64::consts::{FRAC_PI_2, PI, TAU};

use crate::item::Item;
use crate::measure::ROUND;
use crate::path::{Bounds, Point};
use crate::voice::{NEWER_SHAPES, Voice};

/// How far the teeth of a radio balloon and the points of a burst reach out.
pub const RADIO_SPIKE: f64 = 28.0;
/// How far inside the balloon each corner of the tail starts.
const TAIL_DEPTH: f64 = 14.0;

fn add(a: Point, b: Point, times: f64) -> Point {
    [a[0] + b[0] * times, a[1] + b[1] * times]
}

fn sub(a: Point, b: Point) -> Point {
    [a[0] - b[0], a[1] - b[1]]
}

fn length(a: Point) -> f64 {
    a[0].hypot(a[1])
}

pub fn distance(a: Point, b: Point) -> f64 {
    length(sub(a, b))
}

/// A vector of length 1. Never divides by nothing.
fn unit(a: Point) -> Point {
    let long = length(a).max(1e-9);
    [a[0] / long, a[1] / long]
}

fn mix(a: Point, b: Point, t: f64) -> Point {
    [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t]
}

pub fn curve(start: Point, control: Point, end: Point, steps: usize) -> impl DoubleEndedIterator<Item = Point> {
    (0..steps).map(move |i| {
        let t = i as f64 / (steps - 1) as f64;
        let at = |k: usize| (1.0 - t).powi(2) * start[k] + 2.0 * t * (1.0 - t) * control[k] + t * t * end[k];
        [at(0), at(1)]
    })
}

/// Points around a balloon, evenly spaced in angle.
fn ring(at: Point, [a, b]: Point, count: usize) -> Vec<Point> {
    let bend = |v: f64| v.abs().powf(2.0 / ROUND).copysign(v);
    (0..count)
        .map(|i| {
            let (sin, cos) = (TAU * i as f64 / count as f64).sin_cos();
            [at[0] + a * bend(cos), at[1] + b * bend(sin)]
        })
        .collect()
}

pub fn balloon(at: Point, radii: Point) -> Vec<Point> {
    ring(at, radii, 720)
}

/// A closed line, and how far along it each of its points is.
struct Rim {
    points: Vec<Point>,
    along: Vec<f64>,
}

impl Rim {
    fn new(mut points: Vec<Point>) -> Self {
        points.push(points[0]);
        let mut along = vec![0.0; points.len()];
        for i in 1..points.len() {
            along[i] = along[i - 1] + distance(points[i - 1], points[i]);
        }
        Self { points, along }
    }

    fn total(&self) -> f64 {
        self.along[self.along.len() - 1]
    }

    fn at(&self, distance: f64) -> Point {
        let after = self.along.partition_point(|d| *d <= distance).clamp(1, self.along.len() - 1);
        let (low, high) = (self.along[after - 1], self.along[after]);
        let t = if high > low { ((distance - low) / (high - low)).clamp(0.0, 1.0) } else { 0.0 };
        mix(self.points[after - 1], self.points[after], t)
    }
}

fn perimeter([a, b]: Point) -> f64 {
    PI * (3.0 * (a + b) - ((3.0 * a + b) * (a + 3.0 * b)).sqrt())
}

/// A shout: hollow curves that meet in sharp points.
pub fn burst(at: Point, radii: Point) -> Vec<Point> {
    let spikes = (perimeter(radii) / 78.0).round_ties_even().max(14.0) as usize;
    let rim = Rim::new(ring(at, radii, 1440));
    let step = rim.total() / spikes as f64;
    let point = |i: usize| {
        let base = rim.at(i as f64 * step);
        let push = RADIO_SPIKE * (0.72 + 0.28 * (0.5 + 0.5 * (i as f64 * 2.3).sin()));
        add(base, unit(sub(base, at)), push)
    };
    (0..spikes)
        .flat_map(|i| {
            let middle = rim.at((i as f64 + 0.5) * step);
            let valley = add(middle, unit(sub(middle, at)), -10.0);
            curve(point(i), valley, point((i + 1) % spikes), 10).take(9)
        })
        .collect()
}

/// A balloon with jagged teeth around its rim, for a voice from a radio.
pub fn radio_balloon(at: Point, radii: Point) -> Vec<Point> {
    let rim = Rim::new(balloon(at, radii));
    let total = rim.total();
    let mut teeth = (total / 76.0).round_ties_even().max(12.0) as usize;
    teeth += teeth % 2;
    let spike = RADIO_SPIKE * 0.64;
    (0..2 * teeth)
        .map(|k| {
            let along = k as f64 / (2 * teeth) as f64 * total;
            let point = rim.at(along);
            let way = sub(rim.at((along + 4.0).rem_euclid(total)), rim.at((along - 4.0).rem_euclid(total)));
            let mut out = unit([way[1], -way[0]]);
            if out[0] * (point[0] - at[0]) + out[1] * (point[1] - at[1]) < 0.0 {
                out = [-out[0], -out[1]];
            }
            let reach = if k % 2 == 1 { spike * (0.72 + 0.28 * (0.5 + 0.5 * (k as f64 * 2.3).sin())) } else { -2.5 };
            add(point, out, reach)
        })
        .collect()
}

/// A cloud: circles along a slightly smaller balloon, traced around the outside.
pub fn thought(at: Point, radii: Point) -> Vec<Point> {
    let puffs = (perimeter(radii) / 84.0).round_ties_even().max(10.0) as usize;
    let rim = Rim::new(ring(at, [radii[0] * 0.90, radii[1] * 0.86], 1440));
    let chord = rim.total() / puffs as f64;
    let radius = chord * 0.64;
    let centres: Vec<Point> = (0..puffs).map(|i| rim.at(i as f64 * chord)).collect();
    let crossing = |a: Point, b: Point| {
        let way = sub(b, a);
        let apart = length(way);
        let half = (radius * radius - (apart / 2.0).powi(2)).max(1.0).sqrt();
        let across = [way[1] / apart.max(1e-6), -way[0] / apart.max(1e-6)];
        let (first, second) = (add(mix(a, b, 0.5), across, half), add(mix(a, b, 0.5), across, -half));
        if distance(first, at) > distance(second, at) { first } else { second }
    };
    let mut points = Vec::with_capacity(puffs * 24);
    for i in 0..puffs {
        let centre = centres[i];
        let from = sub(crossing(centres[(i + puffs - 1) % puffs], centre), centre);
        let to = sub(crossing(centre, centres[(i + 1) % puffs]), centre);
        let (start, end) = (from[1].atan2(from[0]), to[1].atan2(to[0]));
        let turn = (end - start).rem_euclid(TAU);
        let on_circle = |angle: f64| [centre[0] + radius * angle.cos(), centre[1] + radius * angle.sin()];
        // Of the two ways around the circle, take the one that bulges outward.
        let back = turn - TAU;
        let turn = if distance(on_circle(start + turn / 2.0), at) >= distance(on_circle(start + back / 2.0), at) { turn } else { back };
        points.extend((0..24).map(|k| on_circle(start + turn * f64::from(k) / 24.0)));
    }
    points
}

/// A box with teeth along its straight edges. `outer` includes the reach of the teeth.
pub fn radio_box(outer: Bounds) -> Vec<Point> {
    let [x0, y0, x1, y1] = without_spikes(outer);
    let spike = RADIO_SPIKE * 0.72;
    let edges = [([x0, y0], [x1, y0], [0.0, -1.0]), ([x1, y0], [x1, y1], [1.0, 0.0]), ([x1, y1], [x0, y1], [0.0, 1.0]), ([x0, y1], [x0, y0], [-1.0, 0.0])];
    let mut points = Vec::new();
    for (edge, (start, end, out)) in edges.into_iter().enumerate() {
        points.push(add(start, out, 3.0));
        let teeth = (distance(start, end) / 72.0).round_ties_even().max(2.0) as usize;
        points.extend((1..2 * teeth).map(|k| {
            let reach = if k % 2 == 1 { spike * (0.7 + 0.3 * (0.5 + 0.5 * ((edge * 7 + k) as f64 * 2.1).sin())) } else { -3.5 };
            add(mix(start, end, k as f64 / (2 * teeth) as f64), out, reach)
        }));
    }
    points
}

pub fn without_spikes([x0, y0, x1, y1]: Bounds) -> Bounds {
    [x0 + RADIO_SPIKE, y0 + RADIO_SPIKE, x1 - RADIO_SPIKE, y1 - RADIO_SPIKE]
}

/// A tail, with what the editor needs to show handles for it.
#[derive(Clone, Debug)]
pub struct Tail {
    pub points: Vec<Point>,
    pub tip: Point,
    pub root: Point,
    pub control: Point,
    pub width: f64,
    /// What a thought has instead of points.
    pub dots: Option<Dots>,
}

/// How far the edge of a balloon is from its centre in one direction.
pub fn reach(way: Point, [a, b]: Point) -> f64 {
    ((way[0] / a).abs().powf(ROUND) + (way[1] / b).abs().powf(ROUND)).powf(-1.0 / ROUND)
}

/// Move a point toward the centre until it is well inside the outline, so that no corner shows.
fn inside_balloon(point: Point, centre: Point, radii: Point) -> Point {
    let offset = sub(point, centre);
    let away = length(offset);
    if away < 1e-9 {
        return centre;
    }
    let edge = away * reach(offset, radii);
    add(centre, offset, away.min(edge - TAIL_DEPTH) / away)
}

/// The two points on a balloon's outline that are this far apart, with the root midway between them.
fn tail_opening(at: Point, radii: Point, root: Point, width: f64) -> [Point; 2] {
    let rim = Rim::new(balloon(at, radii));
    let bend = |v: f64| v.abs().powf(ROUND / 2.0).copysign(v);
    let [x, y] = [(root[0] - at[0]) / radii[0], (root[1] - at[1]) / radii[1]];
    let turn = bend(y).atan2(bend(x)).rem_euclid(TAU);
    let last = rim.points.len() - 1;
    let before = ((turn / TAU * last as f64) as usize).min(last - 1);
    let start = rim.along[before] + distance(root, rim.points[before]);
    let total = rim.total();
    let either_side = |away: f64| [rim.at((start + away).rem_euclid(total)), rim.at((start - away).rem_euclid(total))];
    let (mut low, mut high) = (0.0, total / 4.0);
    for _ in 0..40 {
        let middle = (low + high) / 2.0;
        let [first, second] = either_side(middle);
        if distance(first, second) < width { low = middle } else { high = middle }
    }
    either_side(low)
}

/// A lightning bolt, the tail of anything that comes from a radio.
fn bolt(root: Point, tip: Point, bases: [Point; 2], side: Point, narrow: f64) -> Vec<Point> {
    let way = sub(tip, root);
    let jog = (length(way) * 0.12).clamp(12.0, 22.0);
    let place = |along: f64, across: f64| add(add(root, way, along), side, across);
    vec![bases[0], place(0.54, jog + narrow), place(0.46, -jog + narrow), tip, place(0.36, -jog - narrow), place(0.44, jog - narrow), bases[1]]
}

/// A tail that starts inside the balloon and narrows to a point. Without a bend, its edges are straight.
pub fn balloon_tail(item: &Item, tip: Point, bend: f64, radii: Point) -> Tail {
    let centre = item.at;
    let away = unit(sub(item.tail_from.unwrap_or(tip), centre));
    // A tip exactly in the middle has no direction, so the tail goes down.
    let away = if length(away) < 0.5 { [0.0, 1.0] } else { away };
    let root = add(centre, away, reach(away, radii));
    let stem = sub(tip, root);
    let long = length(stem);
    let way = unit(stem);
    let side = [-way[1], way[0]];
    let usual = (0.45 * radii[0].min(radii[1])).min(19.0);
    let half = item.tail_width.map_or(usual, |width| width / 2.0);
    let control = add(mix(root, tip, 0.5), side, bend * long);
    let inside = |point| inside_balloon(point, centre, radii);
    let points = if item.radio {
        let side = if bend < 0.0 { [-side[0], -side[1]] } else { side };
        let bases = [inside(add(root, side, half)), inside(add(root, side, -half))];
        bolt(root, tip, bases, side, (half * 0.55).min(10.0))
    } else if item.tail_width.is_some() || bend == 0.0 {
        // The edges start on the outline itself, so the opening is exactly as wide as asked wherever it is.
        let ends = tail_opening(centre, radii, root, 2.0 * half);
        let edge = |end: Point| curve(end, add(control, sub(end, root), 0.5), tip, 40);
        let mut points = vec![inside(ends[0])];
        points.extend(edge(ends[0]));
        points.extend(edge(ends[1]).rev());
        points.push(inside(ends[1]));
        points
    } else {
        // Tails without a width keep the shape that finished pages were lettered with.
        let edge = |out: f64| curve(inside(add(root, side, half * out)), add(control, side, half * 0.45 * out), tip, 40);
        edge(1.0).chain(edge(-1.0).rev()).collect()
    };
    Tail { points, tip, root, control, width: 2.0 * half, dots: None }
}

/// The middle of the tail's base, the direction of the edge it is on, and half its width.
fn plaque_base(item: &Item, tip: Point, [x0, y0, x1, y1]: Bounds) -> (Point, Point, f64) {
    let middle = [(x0 + x1) / 2.0, (y0 + y1) / 2.0];
    let (width, height) = (x1 - x0, y1 - y0);
    let within = |value: f64, low: f64, high: f64| value.max(low).min(high);
    let (upright, before, along);
    if let Some(from) = item.tail_from {
        let [dx, dy] = sub(from, middle);
        upright = dx.abs() * height > dy.abs() * width;
        before = (if upright { dx } else { dy }) < 0.0;
        along = if upright { middle[1] + dy * (width / 2.0 / dx.abs()) } else { middle[0] + dx * (height / 2.0 / dy.abs().max(1e-9)) };
    } else {
        upright = y0 <= tip[1] && tip[1] <= y1;
        before = if upright { tip[0] < x0 } else { tip[1] < y0 };
        along = if !upright {
            within(tip[0] - 0.35 * (tip[0] - middle[0]), x0 + 46.0, x1 - 46.0)
        } else if height > 120.0 {
            within(tip[1], y0 + 60.0, y1 - 60.0)
        } else {
            middle[1]
        };
    }
    // Clear of the corners.
    let (low, high) = if upright { (y0 + 10.0, y1 - 10.0) } else { (x0 + 10.0, x1 - 10.0) };
    let half = item.tail_width.map_or(if upright { 20.0 } else { 22.0 }, |width| width / 2.0).min((high - low) / 2.0);
    let along = within(along, low + half, high - half);
    if upright {
        ([if before { x0 + 3.0 } else { x1 - 3.0 }, along], [0.0, 1.0], half)
    } else {
        ([along, if before { y0 + 3.0 } else { y1 - 3.0 }], [1.0, 0.0], half)
    }
}

/// A tail from the edge of a plaque: one corner, the tip and the other corner, with more points if it bends.
pub fn plaque_tail(item: &Item, tip: Point, bounds: Bounds) -> Tail {
    let (root, way, half) = plaque_base(item, tip, bounds);
    let (left, right) = (add(root, way, -half), add(root, way, half));
    let bend = item.bend();
    let stem = sub(tip, root);
    let control = add(mix(root, tip, 0.5), [-stem[1], stem[0]], bend);
    let points = if bend == 0.0 {
        vec![left, tip, right]
    } else {
        curve(left, add(control, way, -half * 0.45), tip, 40).chain(curve(right, add(control, way, half * 0.45), tip, 40).rev()).collect()
    };
    Tail { points, tip, root, control, width: 2.0 * half, dots: None }
}

pub fn radio_box_tail(item: &Item, tip: Point, outer: Bounds) -> Tail {
    let (root, way, half) = plaque_base(item, tip, without_spikes(outer));
    let toward = unit(sub(tip, root));
    let base = |out: f64| add(add(root, way, half * out), toward, -8.0);
    let points = bolt(root, tip, [base(1.0), base(-1.0)], [-toward[1], toward[0]], (half * 0.55).min(10.0));
    Tail { points, tip, root, control: mix(root, tip, 0.5), width: 2.0 * half, dots: None }
}

/// The points along a tail that must stay clear of other items. Straight edges get as many as curved ones.
pub fn checked_points(item: &Item, tail: &Tail) -> Vec<Point> {
    if let Some(dots) = tail.dots {
        let around =
            |(centre, radius): (Point, f64)| (0..8).map(move |i| f64::from(i) * TAU / 8.0).map(move |turn| add(centre, [turn.cos(), turn.sin()], radius));
        return dots.into_iter().flat_map(around).collect();
    }
    let [left, tip, right] = tail.points[..] else { return tail.points.clone() };
    if item.voice == Voice::Speech {
        return tail.points.clone();
    }
    [left, right].into_iter().flat_map(|base| (0..40).map(move |i| mix(base, tip, f64::from(i) / 39.0))).collect()
}

/// The dots that lead from a thought or a telepathy frame, as centres and radii.
pub type Dots = [(Point, f64); 3];

/// How large the dots are, unless the item says how wide the first one is.
const DOT_RADII: [f64; 3] = [11.0, 8.0, 5.0];
/// The space between a frame and a first dot that was put at its edge.
const DOT_GAP: f64 = 5.0;

/// A trail of dots from the edge of a thought or a frame. `reach` gives the distance to that edge in one direction.
fn trail(item: &Item, tip: Point, mut shares: [f64; 3], reach: impl Fn(Point) -> Option<f64>) -> Option<Tail> {
    let way = unit(sub(item.tail_from.unwrap_or(tip), item.at));
    if length(way) < 0.5 {
        return None;
    }
    let width = item.tail_width.unwrap_or(2.0 * DOT_RADII[0]);
    let scale = width / (2.0 * DOT_RADII[0]);
    // Larger dots start further out.
    let root = add(item.at, way, reach(way)? + (scale - 1.0).max(0.0) * DOT_RADII[0]);
    if item.tail_from.is_some() {
        // Partway to the tip, the first dot could be on top of the words.
        shares[0] = 0.0;
    }
    let span = sub(tip, root);
    let bulge = [-span[1] * item.bend(), span[0] * item.bend()];
    let mut dots = [([0.0; 2], 0.0); 3];
    for ((dot, share), radius) in dots.iter_mut().zip(shares).zip(DOT_RADII) {
        *dot = (add(add(root, span, share), bulge, 2.0 * share * (1.0 - share)), radius * scale);
    }
    Some(Tail { points: Vec::new(), tip, root, control: add(mix(root, tip, 0.5), bulge, 1.0), width, dots: Some(dots) })
}

pub fn thought_dots(item: &Item, tip: Point, radii: Point, cloud: &[Point]) -> Option<Tail> {
    if !NEWER_SHAPES {
        return trail(item, tip, [0.16, 0.54, 0.90], |way| Some(reach(way, radii) + 26.0));
    }
    // Start beyond the furthest part of the cloud in this direction, so that no dot touches a puff.
    let tail = trail(item, tip, [0.18, 0.55, 0.90], |way| {
        let far = cloud
            .iter()
            .map(|p| sub(*p, item.at))
            .map(|p| (p[0] * way[0] + p[1] * way[1], (p[1] * way[0] - p[0] * way[1]).abs()))
            .filter(|(along, across)| *along > 0.0 && *across < 42.0)
            .map(|(along, _)| along)
            .fold(f64::NEG_INFINITY, f64::max);
        Some(if far.is_finite() { far } else { length(radii) } + 16.0)
    })?;
    // There is no room for dots if the tip is too close.
    let span = sub(tip, tail.root);
    let way = unit(sub(tip, item.at));
    let room = if item.tail_from.is_some() { length(span) } else { span[0] * way[0] + span[1] * way[1] };
    (room > 20.0).then_some(tail)
}

pub fn frame_dots(item: &Item, tip: Point, [x0, y0, x1, y1]: Bounds) -> Option<Tail> {
    let share_of = |half: f64, way: f64| if way == 0.0 { f64::INFINITY } else { (half / way).abs() };
    let gap = if item.tail_from.is_some() { DOT_GAP + DOT_RADII[0] } else { 0.0 };
    trail(item, tip, [0.12, 0.5, 0.88], |way| {
        let edge = share_of((x1 - x0) / 2.0, way[0]).min(share_of((y1 - y0) / 2.0, way[1]));
        edge.is_finite().then_some(edge + gap)
    })
}

/// Turns points of a flat rectangle into points of any four-sided one, as if seen in perspective.
pub struct Perspective([f64; 8]);

impl Perspective {
    pub fn new(from: [Point; 4], to: [Point; 4]) -> Option<Self> {
        let mut rows = [[0.0; 9]; 8];
        for (i, ([x, y], [u, v])) in from.into_iter().zip(to).enumerate() {
            rows[2 * i] = [x, y, 1.0, 0.0, 0.0, 0.0, -u * x, -u * y, u];
            rows[2 * i + 1] = [0.0, 0.0, 0.0, x, y, 1.0, -v * x, -v * y, v];
        }
        for column in 0..8 {
            let pivot = (column..8).max_by(|a, b| rows[*a][column].abs().total_cmp(&rows[*b][column].abs()))?;
            if rows[pivot][column].abs() < 1e-9 {
                return None;
            }
            rows.swap(column, pivot);
            let lead = rows[column];
            for (i, row) in rows.iter_mut().enumerate() {
                if i != column {
                    let times = row[column] / lead[column];
                    row.iter_mut().zip(lead).for_each(|(value, other)| *value -= times * other);
                }
            }
        }
        let mut found = [0.0; 8];
        for (i, value) in found.iter_mut().enumerate() {
            *value = rows[i][8] / rows[i][i];
        }
        Some(Self(found))
    }

    pub fn place(&self, [x, y]: Point) -> Point {
        let [a, b, c, d, e, f, g, h] = self.0;
        let depth = (g * x + h * y + 1.0).max(1e-3);
        [(a * x + b * y + c) / depth, (d * x + e * y + f) / depth]
    }
}

/// The angle of the first letter of text that is centred at the top or the bottom of a circle.
pub fn ring_start(angle: f64, bottom: bool) -> f64 {
    if bottom { FRAC_PI_2 + angle / 2.0 } else { -FRAC_PI_2 - angle / 2.0 }
}
