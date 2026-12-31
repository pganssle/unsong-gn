// @ts-check
// Finds what differs between two pictures of a page, away from the main thread.

/** @import {Box} from "./types.js" */

// Smaller than the previews. Averaging pixels also takes out most of the noise of the compression.
const WIDTH = 1024;
const PAGE_WIDTH = 2048;
const CELL = 16;
const MOST_REGIONS = 60;

/**
 * How much each pixel differs, 0 to 255.
 * @typedef {{width: number, height: number, amount: Uint8Array}} Comparison
 */

/** The last few comparisons, so that moving the threshold or going back is quick. @type {Map<string, Promise<Comparison>>} */
const cache = new Map();
let newest = 0;

/** @param {string} url */
async function readPixels(url) {
  const response = await fetch(url);
  if (!response.ok) throw new Error(`${response.status}`);
  const bitmap = await createImageBitmap(await response.blob(), { resizeWidth: WIDTH, resizeQuality: "medium" });
  const canvas = new OffscreenCanvas(bitmap.width, bitmap.height);
  const context = /** @type {OffscreenCanvasRenderingContext2D} */ (canvas.getContext("2d", { willReadFrequently: true }));
  context.drawImage(bitmap, 0, 0);
  bitmap.close();
  return context.getImageData(0, 0, canvas.width, canvas.height);
}

/** @param {string} before @param {string} after @returns {Promise<Comparison>} */
async function comparePictures(before, after) {
  const [a, b] = await Promise.all([readPixels(before), readPixels(after)]);
  const width = WIDTH;
  const height = Math.max(a.height, b.height);
  const raw = new Uint8Array(width * height);
  const shared = width * Math.min(a.height, b.height);
  // What only one of them has is different by definition.
  raw.fill(255, shared);
  const [p, q] = [a.data, b.data];
  for (let i = 0, j = 0; i < shared; i += 1, j += 4) {
    const red = Math.abs(p[j] - q[j]);
    const green = Math.abs(p[j + 1] - q[j + 1]);
    const blue = Math.abs(p[j + 2] - q[j + 2]);
    raw[i] = red > green ? (red > blue ? red : blue) : green > blue ? green : blue;
  }
  // The mean over 3 × 3 pixels: single stray pixels vanish, and lines stay.
  const amount = new Uint8Array(width * height);
  for (let y = 1; y < height - 1; y += 1) {
    const row = y * width;
    for (let x = 1; x < width - 1; x += 1) {
      const i = row + x;
      const [up, down] = [i - width, i + width];
      amount[i] =
        (raw[up - 1] + raw[up] + raw[up + 1] + raw[i - 1] + raw[i] + raw[i + 1] + raw[down - 1] + raw[down] + raw[down + 1]) / 9;
    }
  }
  return { width, height, amount };
}

/**
 * Collects the changed pixels into boxes, in reading order.
 * @param {Comparison} comparison @param {number} threshold
 * @returns {{regions: Box[], share: number}}
 */
function findRegions({ width, height, amount }, threshold) {
  const columns = Math.ceil(width / CELL);
  const rows = Math.ceil(height / CELL);
  const counts = new Uint16Array(columns * rows);
  let changed = 0;
  for (let y = 0; y < height; y += 1) {
    const row = Math.floor(y / CELL) * columns;
    for (let x = 0, i = y * width; x < width; x += 1, i += 1) {
      if (amount[i] > threshold) {
        counts[row + Math.floor(x / CELL)] += 1;
        changed += 1;
      }
    }
  }
  // A picture that was painted again differs a little everywhere, and then the boxes should only show
  // where it differs a lot. So a cell needs more changed pixels until the boxes say something.
  /** @type {(Box & {weight?: number})[]} */
  let found = [];
  for (const least of [4, 26, 90, 150]) {
    found = collect(counts, columns, rows, least).map((box) => scaleBox(box, (CELL * PAGE_WIDTH) / width, (height * PAGE_WIDTH) / width));
    const area = found.reduce((sum, [x0, y0, x1, y1]) => sum + (x1 - x0) * (y1 - y0), 0);
    if (area < 0.25 * PAGE_WIDTH * ((height * PAGE_WIDTH) / width) && found.length <= 25) break;
  }
  // If there are very many, the small ones are the least use.
  const regions = found
    .sort((a, b) => (b.weight ?? 0) - (a.weight ?? 0))
    .slice(0, MOST_REGIONS)
    .sort((a, b) => Math.round(a[1] / 300) - Math.round(b[1] / 300) || a[0] - b[0])
    .map((box) => /** @type {Box} */ ([box[0], box[1], box[2], box[3]]));
  return { regions, share: changed / (width * height) };
}

/** @param {number[]} cells x0, y0, x1, y1 and the weight @param {number} scale @param {number} height @returns {Box & {weight?: number}} */
function scaleBox([x0, y0, x1, y1, weight], scale, height) {
  /** @type {any} */
  const box = [x0 * scale, y0 * scale, Math.min((x1 + 1) * scale, PAGE_WIDTH), Math.min((y1 + 1) * scale, height)];
  box.weight = weight;
  return box;
}

/**
 * Joins the cells with at least that many changed pixels into groups.
 * @param {Uint16Array} counts @param {number} columns @param {number} rows @param {number} least
 */
function collect(counts, columns, rows, least) {
  /** @type {number[][]} */
  const found = [];
  const seen = new Uint8Array(counts.length);
  for (let start = 0; start < counts.length; start += 1) {
    if (seen[start] || counts[start] < least) continue;
    const stack = [start];
    seen[start] = 1;
    let [x0, y0, x1, y1, weight] = [columns, rows, 0, 0, 0];
    for (let cell = stack.pop(); cell !== undefined; cell = stack.pop()) {
      const x = cell % columns;
      const y = (cell - x) / columns;
      weight += counts[cell];
      [x0, y0, x1, y1] = [Math.min(x0, x), Math.min(y0, y), Math.max(x1, x), Math.max(y1, y)];
      // Reaching over a gap of one cell keeps the words of a balloon together.
      for (let ny = Math.max(0, y - 2); ny <= Math.min(rows - 1, y + 2); ny += 1) {
        for (let nx = Math.max(0, x - 2); nx <= Math.min(columns - 1, x + 2); nx += 1) {
          const next = ny * columns + nx;
          if (!seen[next] && counts[next] >= least) {
            seen[next] = 1;
            stack.push(next);
          }
        }
      }
    }
    if (weight >= Math.max(24, 4 * least)) found.push([x0, y0, x1, y1, weight]);
  }
  return found;
}

/**
 * A veil over what stayed the same, with holes where something changed and a line around them.
 * @param {Comparison} comparison @param {number} threshold
 */
function drawVeil({ width, height, amount }, threshold) {
  // Widens each change by a few pixels, so that the change of a thin line can be seen.
  const reach = 4;
  const wide = new Uint8Array(width * height);
  for (let y = 0; y < height; y += 1) {
    const row = y * width;
    for (let x = 0; x < width; x += 1) {
      if (amount[row + x] > threshold) wide.fill(1, row + Math.max(0, x - reach), row + Math.min(width, x + reach + 1));
    }
  }
  const mask = new Uint8Array(width * height);
  const since = new Int32Array(width).fill(-1000);
  for (let y = 0; y < height; y += 1) {
    for (let x = 0, i = y * width; x < width; x += 1, i += 1) {
      if (wide[i]) since[x] = y;
      if (y - since[x] <= reach) mask[i] = 1;
    }
  }
  since.fill(1e6);
  for (let y = height - 1; y >= 0; y -= 1) {
    for (let x = 0, i = y * width; x < width; x += 1, i += 1) {
      if (wide[i]) since[x] = y;
      if (since[x] - y <= reach) mask[i] = 1;
    }
  }
  const image = new ImageData(width, height);
  const pixels = new Uint32Array(image.data.buffer);
  const veil = 0xd0606060; // ABGR
  const edge = 0xffc02ae0;
  for (let y = 0; y < height; y += 1) {
    for (let x = 0, i = y * width; x < width; x += 1, i += 1) {
      if (!mask[i]) {
        const beside = (x > 1 && mask[i - 2]) || (x < width - 2 && mask[i + 2]) || (y > 1 && mask[i - 2 * width]) || (y < height - 2 && mask[i + 2 * width]);
        pixels[i] = beside ? edge : veil;
      }
    }
  }
  const canvas = new OffscreenCanvas(width, height);
  /** @type {OffscreenCanvasRenderingContext2D} */ (canvas.getContext("2d")).putImageData(image, 0, 0);
  return canvas.transferToImageBitmap();
}

self.onmessage = async ({ data }) => {
  const { id, before, after, threshold, draw } = data;
  const reply = /** @type {any} */ (self);
  newest = id;
  const key = `${before} ${after}`;
  try {
    let comparison = cache.get(key);
    if (!comparison) {
      comparison = comparePictures(before, after);
      cache.set(key, comparison);
      const [oldest] = cache.keys();
      if (cache.size > 4) cache.delete(oldest);
    }
    const result = await comparison;
    // The reader may have moved on during the wait.
    if (newest !== id) return;
    const bitmap = draw ? drawVeil(result, threshold) : null;
    reply.postMessage({ id, ...findRegions(result, threshold), bitmap }, bitmap ? [bitmap] : []);
  } catch {
    cache.delete(key);
    reply.postMessage({ id, regions: null, bitmap: null });
  }
};
