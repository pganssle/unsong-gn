// @ts-check
// Lining things up with the other balloons and the panels while they are dragged.
/** @import {Box, Point} from "./types.js" */
/** @import {Session} from "./session.js" */
import {centre} from "./geometry.js";

const REACH = 7;  // how close something has to be to snap, in pixels on the screen
const PANEL_GAP = 20;  // a box inside a panel looks right this far from its lines, and letter_page.py wants at least 16

/** @typedef {{value: number, from: number, to: number}} Line  where to line up, and the part of the page that it comes from */
/** @typedef {{x: Line[], y: Line[]}} Lines */
/** @typedef {{axis: "x" | "y", value: number, from: number, to: number}} Guide */

/** Everything that some items can line up with. @param {Session} session @param {readonly string[]} except @returns {Lines} */
export function linesFor(session, except) {
  /** @type {Lines} */ const lines = {x: [], y: []};
  const add = (/** @type {Box} */ [x0, y0, x1, y1], /** @type {number[]} */ xs, /** @type {number[]} */ ys) => {
    lines.x.push(...xs.map(value => ({value, from: y0, to: y1})));
    lines.y.push(...ys.map(value => ({value, from: x0, to: x1})));
  };
  for (const {id} of session.current.entries) {
    const box = session.info.get(id)?.box;
    if (box && !except.includes(id)) add(box, [box[0], centre(box)[0], box[2]], [box[1], centre(box)[1], box[3]]);
  }
  for (const panel of /** @type {Box[]} */ (session.current.page.panels ?? [])) {
    const [x0, y0, x1, y1] = panel, [x, y] = centre(panel);
    add(panel, [x0, x0 + PANEL_GAP, x, x1 - PANEL_GAP, x1], [y0, y0 + PANEL_GAP, y, y1 - PANEL_GAP, y1]);
  }
  add([0, 0, session.pane.size.width, session.height], [session.pane.size.width / 2], [session.height / 2]);
  return lines;
}

/**
 * How far to move so that the closest pair of lines meets, and the guides that show why.
 * @param {Lines} lines @param {readonly number[]} xs @param {readonly number[]} ys  the places that may line up
 * @param {Box} box  what is being moved @param {number} scale @returns {{by: Point, guides: Guide[]}}
 */
export function snapped(lines, xs, ys, box, scale) {
  /** @type {Guide[]} */ const guides = [];
  const one = (/** @type {"x" | "y"} */ axis, /** @type {readonly number[]} */ places) => {
    let best = REACH / scale, by = 0;
    /** @type {Line | null} */ let line = null;
    for (const candidate of lines[axis]) for (const place of places) {
      const gap = candidate.value - place;
      if (Math.abs(gap) < best) { best = Math.abs(gap); by = gap; line = candidate; }
    }
    if (line) {
      const [low, high] = axis === "x" ? [box[1], box[3]] : [box[0], box[2]];
      guides.push({axis, value: line.value, from: Math.min(line.from, low), to: Math.max(line.to, high)});
    }
    return by;
  };
  return {by: [one("x", xs), one("y", ys)], guides};
}
