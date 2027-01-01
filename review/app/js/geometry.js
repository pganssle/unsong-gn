// @ts-check
// Arithmetic on marks, without any drawing.

/** @import {Mark, Point, Box} from "./types.js" */

export const PAGE_WIDTH = 2048;
/** How small the box of some text can be made. */
const LEAST_TEXT = 30;

/** @param {number} value @param {number} low @param {number} high */
export const clamp = (value, low, high) => Math.min(Math.max(value, low), high);

/** @param {Point} a @param {Point} b @returns {Box} */
export const boxOf = (a, b) => [Math.min(a[0], b[0]), Math.min(a[1], b[1]), Math.max(a[0], b[0]), Math.max(a[1], b[1])];

/** @param {Mark} mark @returns {Box} */
export function bounds(mark) {
  switch (mark.type) {
    case "pin":
      return [...mark.at, ...mark.at];
    case "text":
      return [...mark.at, mark.at[0] + (mark.size?.[0] ?? 0), mark.at[1] + (mark.size?.[1] ?? 0)];
    case "arrow":
    case "line":
      return boxOf(mark.from, mark.to);
    case "pen": {
      const xs = mark.points.map((point) => point[0]);
      const ys = mark.points.map((point) => point[1]);
      return [Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys)];
    }
    default:
      return mark.box;
  }
}

/**
 * Applies a function to every point of a mark.
 * @param {Mark} mark
 * @param {(point: Point) => Point} change
 * @returns {Mark}
 */
export function mapPoints(mark, change) {
  switch (mark.type) {
    case "pin":
      return { ...mark, at: change(mark.at) };
    case "text": {
      if (!mark.size) return { ...mark, at: change(mark.at) };
      const [x0, y0, x1, y1] = boxOf(change(mark.at), change([mark.at[0] + mark.size[0], mark.at[1] + mark.size[1]]));
      return { ...mark, at: [x0, y0], size: [Math.max(x1 - x0, LEAST_TEXT), Math.max(y1 - y0, LEAST_TEXT)] };
    }
    case "arrow":
    case "line":
      return { ...mark, from: change(mark.from), to: change(mark.to) };
    case "pen":
      return { ...mark, points: mark.points.map(change) };
    default:
      return { ...mark, box: boxOf(change([mark.box[0], mark.box[1]]), change([mark.box[2], mark.box[3]])) };
  }
}

/** @param {number} value */
const round = (value) => Math.round(value);

/**
 * Moves a mark, as far as the page goes.
 * @param {Mark} mark @param {number} dx @param {number} dy @param {number} height
 */
export function moveMark(mark, dx, dy, height) {
  const [x0, y0, x1, y1] = bounds(mark);
  const x = clamp(dx, -x0, PAGE_WIDTH - x1);
  const y = clamp(dy, -y0, height - y1);
  return mapPoints(mark, (point) => [round(point[0] + x), round(point[1] + y)]);
}

/**
 * Stretches a mark from its old bounds to new ones.
 * @param {Mark} mark @param {Box} to
 */
export function resizeMark(mark, to) {
  const [x0, y0, x1, y1] = bounds(mark);
  const scaleX = x1 > x0 ? (to[2] - to[0]) / (x1 - x0) : 1;
  const scaleY = y1 > y0 ? (to[3] - to[1]) / (y1 - y0) : 1;
  return mapPoints(mark, (point) => [round(to[0] + (point[0] - x0) * scaleX), round(to[1] + (point[1] - y0) * scaleY)]);
}

/** @param {Point} point @param {number} height @returns {Point} */
export const onPage = (point, height) => [round(clamp(point[0], 0, PAGE_WIDTH)), round(clamp(point[1], 0, height))];

/**
 * Leaves out the points of a stroke that don't change its shape by more than `tolerance`
 * (Ramer–Douglas–Peucker, with a stack instead of recursion). A review has to fit into a comment.
 * @param {Point[]} points @param {number} tolerance @returns {Point[]}
 */
export function simplify(points, tolerance) {
  if (points.length < 3) return points;
  const keep = new Set([0, points.length - 1]);
  /** @type {[number, number][]} */
  const stack = [[0, points.length - 1]];
  for (let range = stack.pop(); range; range = stack.pop()) {
    const [first, last] = range;
    const [ax, ay] = points[first];
    const [bx, by] = points[last];
    const length = Math.hypot(bx - ax, by - ay);
    let farthest = 0;
    let index = 0;
    for (let i = first + 1; i < last; i += 1) {
      const [x, y] = points[i];
      const distance = length ? Math.abs((bx - ax) * (ay - y) - (ax - x) * (by - ay)) / length : Math.hypot(x - ax, y - ay);
      if (distance > farthest) [farthest, index] = [distance, i];
    }
    if (farthest > tolerance) {
      keep.add(index);
      stack.push([first, index], [index, last]);
    }
  }
  return points.filter((_, index) => keep.has(index));
}

/**
 * A smooth path through the points of a stroke: curves from middle to middle, with the points as control points.
 * @param {Point[]} points
 */
export function strokePath(points) {
  if (points.length === 1) return `M${points[0]}l0.1 0`;
  let path = `M${points[0]}`;
  for (let i = 1; i < points.length - 1; i += 1) {
    const middle = [(points[i][0] + points[i + 1][0]) / 2, (points[i][1] + points[i + 1][1]) / 2];
    path += `Q${points[i]} ${middle}`;
  }
  return `${path}L${points[points.length - 1]}`;
}
