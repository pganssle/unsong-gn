// @ts-check
// The handles of a selected item: where they are, and which fields change when one is dragged or nudged.
/** @import {Box, ItemInfo, Point, RawItem, Tail} from "./types.js" */
/** @import {Session} from "./session.js" */
import {add, centre, clamp, dot, minus, rounded, shifted, size, turned, whole} from "./geometry.js";

const STRAIGHT = 0.1;  // bends smaller than this become straight
const UPRIGHT = 2.5;  // angles smaller than this become level
const ROUND = 2.7;  // how square a balloon is, as in letter_page.py
const ROOMY = {bend: 46, width: 34};  // how long or wide a tail has to be on the screen before these handles fit on it
const TURN_REACH = 34;  // how far above an item its rotation handle is, in pixels on the screen

/** @typedef {{free: boolean, steady: boolean, centred: boolean}} Modifiers
 *   free: don't snap. steady: keep the proportions, or turn in steps of 15 degrees. centred: resize from the middle. */
/** @typedef {{id: string, raw: RawItem, info: ItemInfo}} Subject  an item as it was when the drag began */
/** @typedef {{name: string, look: "tip" | "base" | "bend" | "width" | "corner" | "side" | "turn" | "quad" | "radius" | "point" | "between",
 *   at: Point, away?: Point, cursor?: string, title: string,
 *   drag: (subject: Subject, point: Point, start: Point, how: Modifiers) => Record<string, any> | null,
 *   nudge: (subject: Subject, step: Point) => Record<string, any>}} Handle  "away" moves it by some pixels on the screen.
 *   A drag gives null for a place that can't be used, and then nothing changes. */

/** The part of an item that "bubble" gives the size of. A radio's spikes and a box's "cover" reach further. @param {RawItem} raw @param {ItemInfo} info @returns {Box} */
export function bodyBox(raw, info) {
  const {box} = info, [x, y] = raw.at;
  if (info.radii) return [x - info.radii[0], y - info.radii[1], x + info.radii[0], y + info.radii[1]];
  if (info.shape === "plaque" && raw.bubble) return [x - raw.bubble[0] / 2, y - raw.bubble[1] / 2, x + raw.bubble[0] / 2, y + raw.bubble[1] / 2];
  if (info.shape === "box") return [x, y, box[2] - (x - box[0]), box[3] - (y - box[1])];
  return box;
}

/** The point on the edge of a balloon or box that faces another point. @param {RawItem} raw @param {ItemInfo} info @param {Point} toward @returns {Point} */
export function rimPoint(raw, info, toward) {
  const box = bodyBox(raw, info), from = centre(box), [a, b] = [(box[2] - box[0]) / 2, (box[3] - box[1]) / 2];
  const [x, y] = minus(toward, from);
  const share = info.shape === "balloon" ? (Math.abs(x / a) ** ROUND + Math.abs(y / b) ** ROUND) ** (-1 / ROUND) : Math.min(a / Math.abs(x), b / Math.abs(y));
  return add(from, [x, y], share);
}

/** Which way a tail bends, as a direction one pixel long. @param {Tail} tail @returns {Point} */
const sideways = ({root, tip}) => { const [x, y] = minus(tip, root), length = Math.hypot(x, y) || 1; return [-y / length, x / length]; };

/** Whether an item draws a tail with a base and a bend, dots, or nothing. @param {RawItem} raw @param {ItemInfo} info */
export const tailKind = (raw, info) => !info.tails.length ? null : raw.thought || info.shape === "frame" ? "dots" : "tail";

/** The fields that keep a tail as wide as it is now, wherever its base goes. Dots always do. @param {RawItem} raw @param {ItemInfo} info */
export const keepWidth = (raw, info) => tailKind(raw, info) === "dots" ? {} : ({tail_width: raw.tail_width ?? Math.round(info.tails[0].width)});

/** The tips of an item's tails. "tails" replaces "tail" when both are there. @param {RawItem} raw @returns {Point[]} */
export const tipsOf = raw => raw.tails?.length ? raw.tails : raw.tail ? [raw.tail] : [];

/** The fields for a list of tips. One tail is written as "tail". @param {readonly Point[]} tips */
export const tipFields = tips => tips.length > 1 ? {tails: tips, tail: undefined}
  : tips.length ? {tail: tips[0], tails: undefined}
  : {tail: undefined, tails: undefined, tail_from: undefined, tail_width: undefined, bend: undefined};

/** The fields that move an item. Its tail's base goes with it, and the tip stays on the speaker. @param {RawItem} raw @param {Point} by */
export const movedBy = (raw, by) => ({
  at: add(raw.at, by),
  ...(raw.tail_from && {tail_from: add(raw.tail_from, by)}),
  ...(raw.quad && {quad: raw.quad.map((/** @type {Point} */ corner) => add(corner, by))}),
});

/** @param {Session} session @param {Point} point @returns {Point} */
const onPage = (session, [x, y]) => whole([clamp(x, 0, session.pane.size.width), clamp(y, 0, session.height)]);

/** Whether an item's bubble can have a size of its own. @param {Session} session @param {RawItem} raw @param {ItemInfo} info */
export const resizable = (session, raw, info) => session.applies("bubble", raw.voice) && !raw.quad && !raw.room && ["balloon", "box", "plaque", "frame"].includes(info.shape);

/**
 * Resize a bubble by a corner or a side.
 * @param {Session} session @param {Subject} subject @param {Point} way  -1, 0 or 1 across and down @param {Point} step @param {Modifiers} how
 */
function resizeBy(session, {id, raw, info}, way, step, how) {
  const box = bodyBox(raw, info), old = /** @type {Point} */ ([box[2] - box[0], box[3] - box[1]]), both = how.centred ? 2 : 1;
  let wanted = old.map((length, i) => length + way[i] * step[i] * both);
  if (info.shape === "frame" || how.steady) {
    const shares = wanted.map((length, i) => way[i] ? length / old[i] : 0), scale = Math.max(...shares);
    wanted = old.map(length => length * scale);
  }
  const least = info.least.map((length, i) => Math.min(length, old[i]));
  if (info.shape === "frame") {
    const scale = Math.max(...wanted.map((length, i) => length / old[i]), ...least.map((length, i) => length / old[i]));
    wanted = old.map(length => length * scale);
  }
  const goal = wanted.map((length, i) => Math.max(length, least[i]));
  const fields = (/** @type {number} */ share) => {
    // Even sizes keep the edges on whole pixels.
    const [w, h] = old.map((length, i) => 2 * Math.ceil((length + (goal[i] - length) * share) / 2 - 0.01));
    const corner = [0, 1].map(i => {
      const grown = [w, h][i] - old[i];
      return box[i] - (how.centred || (!way[i] && info.shape !== "frame") ? grown / 2 : way[i] < 0 ? grown : 0);
    });
    const at = info.shape === "box" ? corner
      : info.shape === "frame" ? raw.at.map((/** @type {number} */ v, /** @type {number} */ i) => corner[i] + (v - box[i]) * [w, h][i] / old[i])
      : [corner[0] + w / 2, corner[1] + h / 2];
    return {bubble: [w, h], at: whole(at)};
  };
  // The words also have to clear a balloon's round corners. Only the engine knows, so ask it where to stop.
  const fits = (/** @type {number} */ share) => session.fits(id, fields(share));
  if (info.shape !== "balloon" || (goal[0] >= old[0] && goal[1] >= old[1]) || fits(1) || !fits(0)) return fields(1);
  let low = 0, high = 1;
  for (let i = 0; i < 6; i++) { const mid = (low + high) / 2; if (fits(mid)) low = mid; else high = mid; }
  return fields(low);
}

const CURSORS = /** @type {Record<string, string>} */ ({"-1,-1": "nwse-resize", "1,1": "nwse-resize", "1,-1": "nesw-resize", "-1,1": "nesw-resize", "0,-1": "ns-resize", "0,1": "ns-resize", "-1,0": "ew-resize", "1,0": "ew-resize"});
const SIDES = /** @type {[string, Point][]} */ ([["top", [0, -1]], ["right", [1, 0]], ["bottom", [0, 1]], ["left", [-1, 0]]]);
const CORNERS = /** @type {[string, Point][]} */ ([["topLeft", [-1, -1]], ["topRight", [1, -1]], ["bottomLeft", [-1, 1]], ["bottomRight", [1, 1]]]);

/** Where the handle for a corner or side of a box goes. @param {Box} box @param {Point} way @returns {Point} */
const placeOn = (box, way) => /** @type {Point} */ ([0, 1].map(i => way[i] < 0 ? box[i] : way[i] > 0 ? box[i + 2] : (box[i] + box[i + 2]) / 2));

/** Whether four corners go around a surface without crossing or folding, so that words can lie on it. @param {readonly Point[]} quad */
export const convex = quad => quad.every((corner, i) => {
  const [ax, ay] = minus(quad[(i + 1) % 4], corner), [bx, by] = minus(quad[(i + 2) % 4], quad[(i + 1) % 4]);
  return ax * by - ay * bx > 0.05 * Math.hypot(ax, ay) * Math.hypot(bx, by);
});

/** @param {number} degrees  as letter_page.py counts them, which is against the clock */
const normal = degrees => { const turn = (degrees % 360 + 360) % 360; return turn > 180 ? turn - 360 : turn; };

const ROOMY_EDGE = 36;  // how long an edge has to be on the screen before it gets a handle for another point

/** The handles of a traced shape: its points, and a place for a new one on each edge. @param {Session} session @param {readonly Point[]} shape @param {number} which @returns {Handle[]} */
function shapeHandles(session, shape, which) {
  const fields = (/** @type {Subject} */ {raw}, /** @type {(points: readonly Point[]) => readonly Point[]} */ change) =>
    ({behind: raw.behind.map((/** @type {Point[]} */ points, /** @type {number} */ i) => i === which ? change(points) : points)});
  const points = shape.map((at, k) => {
    const moved = (/** @type {Subject} */ subject, /** @type {Point} */ by) => fields(subject, old => old.map((point, i) => i === k ? onPage(session, add(point, by)) : point));
    return /** @type {Handle} */ ({name: `point-${k}`, look: "point", at, cursor: "move", title: "Drag to move this point (Delete: remove it)", drag: (subject, point, start) => moved(subject, minus(point, start)), nudge: moved});
  });
  const between = shape.flatMap((from, k) => {
    const to = shape[(k + 1) % shape.length], at = add(add([0, 0], from, 0.5), to, 0.5);
    if (size(minus(to, from)) * session.pane.scale < ROOMY_EDGE) return [];
    return [/** @type {Handle} */ ({name: `between-${k}`, look: "between", at, cursor: "copy", title: "Drag to add a point",
      drag: (subject, point) => fields(subject, old => old.toSpliced(k + 1, 0, onPage(session, point))), nudge: () => ({})})];
  });
  return [...between, ...points];
}

/** The handles of an item. The later ones are drawn on top. @param {Session} session @param {string} id @returns {Handle[]} */
export function handlesOf(session, id) {
  const raw = session.raw(id), info = session.info.get(id);
  if (!info) return [];
  const shape = session.shape !== null && raw.behind?.[session.shape];
  if (shape) return shapeHandles(session, shape, /** @type {number} */ (session.shape));
  /** @type {Handle[]} */ const handles = [];
  const {box} = info, can = (/** @type {string} */ name) => session.applies(name, raw.voice);

  if (raw.quad && can("quad")) {
    const names = ["top left", "top right", "bottom right", "bottom left"];
    raw.quad.forEach((/** @type {Point} */ corner, /** @type {number} */ i) => {
      const moved = (/** @type {Subject} */ subject, /** @type {Point} */ by) => ({quad: subject.raw.quad.map((/** @type {Point} */ p, /** @type {number} */ k) => k === i ? whole(add(p, by)) : p)});
      handles.push({name: `quad-${i}`, look: "quad", at: corner, cursor: "move", title: `Drag the ${names[i]} corner`,
        drag: (subject, point, start) => { const fields = moved(subject, minus(point, start)); return convex(fields.quad) ? fields : null; },
        nudge: (subject, step) => { const fields = moved(subject, step); return convex(fields.quad) ? fields : {}; }});
    });
  } else if (resizable(session, raw, info)) {
    const body = bodyBox(raw, info), wide = Math.min(body[2] - body[0], body[3] - body[1]) * session.pane.scale > 56;
    for (const [name, way] of [...(wide && info.shape !== "frame" ? SIDES : []), ...CORNERS]) {
      handles.push({name, look: way[0] && way[1] ? "corner" : "side", at: placeOn(body, way), away: [way[0] * 9, way[1] * 9], cursor: CURSORS[way.join()],
        title: "Drag to resize (Shift: keep proportions, Alt: from center)",
        drag: (subject, point, start, how) => resizeBy(session, subject, way, minus(point, start), how),
        nudge: (subject, step) => resizeBy(session, subject, way, [2 * step[0], 2 * step[1]], {free: true, steady: false, centred: false})});
    }
  } else if (info.shape === "effect" && can("size")) {
    const middlePoint = centre(box), {min = 6, max = 400} = session.fields.get("size") ?? {};
    for (const [name, way] of CORNERS) {
      handles.push({name, look: "corner", at: placeOn(box, way), away: [way[0] * 6, way[1] * 6], cursor: CURSORS[way.join()], title: "Drag to change type size",
        drag: (subject, point, start) => ({size: Math.round(clamp(subject.info.size * size(minus(point, middlePoint)) / Math.max(size(minus(start, middlePoint)), 1), min, max))}),
        nudge: (subject, step) => ({size: Math.round(clamp(subject.info.size + step[0] * way[0] + step[1] * way[1], min, max))})});
    }
  }

  if (can("radius")) {
    const radius = raw.radius ?? session.voice(raw.voice)?.radius ?? session.fields.get("radius")?.default ?? 250;
    handles.push({name: "radius", look: "radius", at: add(raw.at, [radius, 0]), cursor: "ew-resize", title: "Drag to resize the ring",
      drag: (subject, point) => ({radius: Math.max(10, Math.round(size(minus(point, subject.raw.at))))}),
      nudge: (subject, step) => ({radius: Math.max(10, radius + step[0] - step[1])})});
  }

  if (can("angle")) {
    handles.push({name: "turn", look: "turn", at: [centre(box)[0], box[1]], away: [0, -TURN_REACH], cursor: "grab", title: "Drag to rotate (Shift: 15° steps)",
      drag: (subject, point, start, {free, steady}) => {
        // The handle isn't at the start point on the page, so measure how far the pointer went around the middle.
        const from = centre(subject.info.box), before = minus(start, from), now = minus(point, from);
        const by = (Math.atan2(now[1], now[0]) - Math.atan2(before[1], before[0])) * 180 / Math.PI;
        const angle = normal(angleOf(session, subject.raw) - by);
        if (steady) return {angle: normal(Math.round(angle / 15) * 15)};
        return {angle: !free && Math.abs(angle) < UPRIGHT ? 0 : Math.round(angle)};
      },
      nudge: (subject, step) => ({angle: normal(angleOf(session, subject.raw) - step[0] - step[1])})});
  }

  const kind = tailKind(raw, info);
  if (kind) {
    const dots = kind === "dots", [least, most] = widthRange(raw, info);
    const {min = -1, max = 1} = session.fields.get("bend") ?? {};
    const {scale} = session.pane;
    // Handles on top of each other can't be used. The panel has the same controls, and zooming in brings them back.
    if (can("bend")) info.tails.forEach((tail, i) => {
      if (size(minus(tail.tip, tail.root)) * scale < ROOMY.bend) return;
      handles.push({name: `bend-${i}`, look: "bend", at: add(add(add([0, 0], tail.root, 0.25), tail.control, 0.5), tail.tip, 0.25), cursor: "move",
        title: "Drag to bend the tail (Alt: no snapping)",
        drag: (subject, point, start, {free, centred}) => {
          const {[i]: from} = subject.info.tails;
          const bend = rounded(clamp(subject.info.bend + 2 * dot(minus(point, start), sideways(from)) / Math.max(size(minus(from.tip, from.root)), 1), min, max));
          return {bend: !free && !centred && Math.abs(bend) < STRAIGHT ? 0 : bend};
        },
        nudge: (subject, [x, y]) => ({bend: rounded(clamp(subject.info.bend + (x - y) / 100, min, max))})});
    });
    const [{root, tip, width}] = info.tails;
    // The width of a trail is the size of its largest dot, which is small, so that handle is a little further out.
    if (can("tail_width") && (dots || width * scale > ROOMY.width)) {
      const along = sideways({root, tip, control: root, width, length: 0}), out = width / 2;
      handles.push({name: "width", look: "width", at: add(root, along, out), ...(dots && {away: add([0, 0], along, 16)}), cursor: "ew-resize", title: dots ? "Drag to change dot size" : "Drag to change tail width",
        drag: (subject, point, start) => {
          const {width: before} = subject.info.tails[0];
          return {tail_width: Math.round(clamp(before + 2 * dot(minus(point, start), along), least, most))};
        },
        nudge: (subject, step) => ({tail_width: Math.round(clamp(subject.info.tails[0].width + 2 * (step[0] - step[1]), least, most))})});
    }
    if (can("tail_from")) {
      handles.push({name: "base", look: "base", at: root, cursor: "move", title: "Drag to move the tail base",
        drag: (subject, point) => size(minus(point, centre(bodyBox(subject.raw, subject.info)))) < 1 ? {} : {tail_from: whole(rimPoint(subject.raw, subject.info, point)), ...keepWidth(subject.raw, subject.info)},
        nudge: (subject, [x, y]) => {
          const from = centre(bodyBox(subject.raw, subject.info)), arm = minus(subject.raw.tail_from ?? subject.info.tails[0].root, from);
          return {tail_from: whole(rimPoint(subject.raw, subject.info, add(from, turned(arm, 4 * (x + y) * 57.3 / Math.max(size(arm), 1))))), ...keepWidth(subject.raw, subject.info)};
        }});
    }
  }
  if (kind) {
    tipsOf(raw).forEach((tip, i) => {
      const moved = (/** @type {Subject} */ subject, /** @type {Point} */ by) => tipFields(tipsOf(subject.raw).map((p, k) => k === i ? onPage(session, add(p, by)) : p));
      handles.push({name: `tip-${i}`, look: "tip", at: tip, cursor: "move", title: "Drag to move the tail tip",
        drag: (subject, point, start) => moved(subject, minus(point, start)), nudge: moved});
    });
  }
  return handles;
}

/** @param {Session} session @param {RawItem} raw @returns {number} */
export const angleOf = (session, raw) => raw.angle ?? session.voice(raw.voice)?.angle ?? session.fields.get("angle")?.default ?? 0;

/** The widest opening worth offering: most of the longer side. @param {RawItem} raw @param {ItemInfo} info */
export function widestTail(raw, info) {
  const [x0, y0, x1, y1] = bodyBox(raw, info);
  return Math.round(clamp(0.8 * Math.max(x1 - x0, y1 - y0), 60, 400));
}

/** The narrowest and widest that a tail, or the largest dot of a trail, can be made. @param {RawItem} raw @param {ItemInfo} info @returns {[number, number]} */
export const widthRange = (raw, info) => tailKind(raw, info) === "dots" ? [14, 80] : [6, widestTail(raw, info)];

// ---- Rectangles ----

export const LEAST_REGION = 12;

/** The handles of a rectangle: its corners and sides. @param {Box} box @param {number} scale @returns {{name: string, look: "corner" | "side", at: Point, cursor: string, way: Point}[]} */
export const boxHandles = (box, scale) => [...(Math.min(box[2] - box[0], box[3] - box[1]) * scale > 48 ? SIDES : []), ...CORNERS]
  .map(([name, way]) => ({name, look: way[0] && way[1] ? "corner" : "side", at: placeOn(box, way), cursor: CURSORS[way.join()], way}));

/** Move a rectangle, or the corner or side that "way" says. @param {Session} session @param {Box} box @param {Point | null} way @param {Point} step @returns {Box} */
export function reshaped(session, box, way, step) {
  const {width} = session.pane.size, limit = [width, session.height];
  if (!way) {
    const by = /** @type {Point} */ ([0, 1].map(i => Math.round(clamp(step[i], -box[i], Math.max(limit[i] - box[i + 2], -box[i])))));
    return shifted(box, by);
  }
  const next = [...box];
  for (const i of [0, 1]) {
    if (way[i] < 0) next[i] = Math.round(clamp(box[i] + step[i], 0, box[i + 2] - LEAST_REGION));
    if (way[i] > 0) next[i + 2] = Math.round(clamp(box[i + 2] + step[i], box[i] + LEAST_REGION, limit[i]));
  }
  return /** @type {Box} */ (next);
}

