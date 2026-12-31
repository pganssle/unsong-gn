// @ts-check
// Plain vector and rectangle arithmetic, in page pixels.
/** @import {Point, Box} from "./types.js" */

/** @param {number} value @param {number} low @param {number} high */
export const clamp = (value, low, high) => Math.min(Math.max(value, low), high);
/** @param {Point} p @param {Point} q @param {number} [scale] @returns {Point} */
export const add = (p, q, scale = 1) => [p[0] + q[0] * scale, p[1] + q[1] * scale];
/** @param {Point} p @param {Point} q @returns {Point} */
export const minus = (p, q) => [p[0] - q[0], p[1] - q[1]];
/** @param {Point} p @param {Point} q */
export const dot = (p, q) => p[0] * q[0] + p[1] * q[1];
/** @param {Point} p */
export const size = p => Math.hypot(p[0], p[1]);
/** @param {Point} p @param {Point} q @returns {Point} */
export const middle = (p, q) => [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2];
/** @param {Point} p @returns {Point} */
export const whole = p => [Math.round(p[0]), Math.round(p[1])];
/** @param {number} value @param {number} [places] */
export const rounded = (value, places = 2) => Math.round(value * 10 ** places) / 10 ** places;
/** @param {Point} p @param {number} degrees  clockwise on the screen @returns {Point} */
export const turned = ([x, y], degrees) => {
  const angle = degrees * Math.PI / 180, c = Math.cos(angle), d = Math.sin(angle);
  return [x * c - y * d, x * d + y * c];
};

/** @param {Box} box @returns {Point} */
export const centre = ([x0, y0, x1, y1]) => [(x0 + x1) / 2, (y0 + y1) / 2];
/** @param {Box} box @param {Point} by @returns {Box} */
export const shifted = ([x0, y0, x1, y1], [dx, dy]) => [x0 + dx, y0 + dy, x1 + dx, y1 + dy];
/** The smallest box around several. @param {readonly Box[]} boxes @returns {Box} */
export const around = boxes => [
  Math.min(...boxes.map(b => b[0])), Math.min(...boxes.map(b => b[1])),
  Math.max(...boxes.map(b => b[2])), Math.max(...boxes.map(b => b[3])),
];
/** @param {Box} a @param {Box} b */
export const touches = (a, b) => a[0] < b[2] && b[0] < a[2] && a[1] < b[3] && b[1] < a[3];
/** The box between two corners, whichever way round they are. @param {Point} p @param {Point} q @returns {Box} */
export const between = (p, q) => [Math.min(p[0], q[0]), Math.min(p[1], q[1]), Math.max(p[0], q[0]), Math.max(p[1], q[1])];

/** Whether two values from JSON are equal. @param {any} a @param {any} b @returns {boolean} */
export function same(a, b) {
  if (a === b) return true;
  if (typeof a !== "object" || typeof b !== "object" || !a || !b || Array.isArray(a) !== Array.isArray(b)) return false;
  const names = Object.keys(a);
  return names.length === Object.keys(b).length && names.every(name => name in b && same(a[name], b[name]));
}
