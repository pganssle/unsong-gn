// @ts-check
// Text that is written on a page: where its lines break, and how large it is. All sizes are in page pixels.

/** @import {Mark, Point, Box} from "./types.js" */

import { clamp, PAGE_WIDTH } from "./geometry.js";

/** @typedef {Extract<Mark, {type: "text"}>} TextMark */
/** @typedef {TextMark & {size: Point}} SizedText */

// Shares of the font size.
export const LINE = 1.25;
export const PAD = /** @type {const} */ ([0.4, 0.2]);

const SMALLEST = 8;
const LARGEST = 400;
/** Text isn't made smaller than this to fit a panel. It can always be resized by hand. */
const READABLE = 22;
/** The size of text from before it had a box. */
const USUAL = 42;
/** How close text may come to the edge of a panel. */
const MARGIN = 12;

/** @type {CanvasRenderingContext2D | null} */
let ruler = null;

/** How wide some words are, as a share of the font size. @param {string} words */
function measure(words) {
  ruler ??= document.createElement("canvas").getContext("2d");
  if (!ruler) return words.length * 0.6;
  ruler.font = "600 100px system-ui, sans-serif";
  return ruler.measureText(words).width / 100;
}

/**
 * Breaks text into lines. "broken" says that a word was too long for one.
 * @param {string} text @param {number} width as a share of the font size
 */
function wrap(text, width) {
  /** @type {string[]} */
  const lines = [];
  let broken = false;
  for (const paragraph of text.split("\n")) {
    let line = "";
    for (const word of paragraph.split(/\s+/)) {
      const longer = line ? `${line} ${word}` : word;
      if (measure(longer) <= width) {
        line = longer;
        continue;
      }
      if (line) lines.push(line);
      line = word;
      while (line.length > 1 && measure(line) > width) {
        broken = true;
        const letters = [...line];
        let count = 1;
        while (count < letters.length - 1 && measure(letters.slice(0, count + 1).join("")) <= width) count += 1;
        lines.push(letters.slice(0, count).join(""));
        line = letters.slice(count).join("");
      }
    }
    lines.push(line);
  }
  return { lines, broken };
}

/** @param {string} text @param {number} width @param {number} font */
const wrapAt = (text, width, font) => wrap(text, width / font - 2 * PAD[0] + 0.01);

/** @param {number} lines @param {number} font */
const heightOf = (lines, font) => Math.ceil((lines * LINE + 2 * PAD[1]) * font);

/** @type {WeakMap<Mark, {font: number, lines: readonly string[]}>} */
const layouts = new WeakMap();

/** The largest font that fits a mark's text into its box, and the lines. @param {SizedText} mark */
export function layoutOf(mark) {
  const known = layouts.get(mark);
  if (known) return known;
  const [width, height] = mark.size;
  const fits = (/** @type {number} */ font, /** @type {boolean} */ whole) => {
    const { lines, broken } = wrapAt(mark.text, width, font);
    return !(whole && broken) && heightOf(lines.length, font) <= height + 1;
  };
  const whole = fits(SMALLEST, true);
  let low = SMALLEST;
  let high = LARGEST;
  for (let i = 0; i < 14; i += 1) {
    const middle = (low + high) / 2;
    if (fits(middle, whole)) low = middle;
    else high = middle;
  }
  const layout = { font: low, lines: wrapAt(mark.text, width, low).lines };
  layouts.set(mark, layout);
  return layout;
}

/**
 * Finds a box for new text in some room, usually a panel. The text moves and wraps to stay inside, and gets smaller if it must.
 * @param {string} text @param {Point} at where its first line should start @param {Box} room @param {number} font the preferred size
 * @returns {{at: Point, size: Point}}
 */
export function placeText(text, at, room, font) {
  const [x0, y0, x1, y1] = [room[0] + MARGIN, room[1] + MARGIN, room[2] - MARGIN, room[3] - MARGIN];
  for (let size = font; ; size *= 0.93) {
    // Near the right edge, text moves to the left instead of becoming a narrow column. Long lines are hard to read.
    const width = Math.min(x1 - x0, Math.max(x1 - at[0], 12 * size), 24 * size);
    const { lines, broken } = wrapAt(text, width, size);
    const wide = Math.min(Math.ceil((Math.max(...lines.map(measure)) + 2 * PAD[0]) * size), Math.round(width));
    const high = heightOf(lines.length, size);
    if (size > READABLE && (broken || high > y1 - y0)) continue;
    return { at: [Math.round(clamp(at[0], x0, Math.max(x0, x1 - wide))), Math.round(clamp(at[1], y0, Math.max(y0, y1 - high)))], size: [wide, high] };
  }
}

/** @type {WeakMap<Mark, SizedText>} */
const sizes = new WeakMap();

/** A text mark with a box. Those from before text had one get it here. @param {TextMark} mark @returns {SizedText} */
export function sized(mark) {
  if (mark.size) return /** @type {SizedText} */ (mark);
  let found = sizes.get(mark);
  if (!found) {
    found = { ...mark, ...placeText(mark.text, mark.at, [0, 0, PAGE_WIDTH, Infinity], USUAL) };
    sizes.set(mark, found);
  }
  return found;
}

/**
 * Puts other words into a box. It keeps its width if that was chosen by hand, and its font size if there is room.
 * @param {SizedText} mark @param {string} text @param {Box} room @returns {SizedText}
 */
export function reworded(mark, text, room) {
  if (text === mark.text) return mark;
  const { font } = layoutOf(mark);
  const automatic = placeText(mark.text, mark.at, room, font);
  if (Math.abs(automatic.size[0] - mark.size[0]) < 4 && Math.abs(automatic.size[1] - mark.size[1]) < 4) return { ...mark, text, ...placeText(text, mark.at, room, font) };
  const [width] = mark.size;
  let size = font;
  const height = () => heightOf(wrapAt(text, width, size).lines.length, size);
  while (size > READABLE && mark.at[1] + height() > room[3]) size *= 0.93;
  return { ...mark, text, size: [width, height()] };
}
