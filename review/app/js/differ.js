// @ts-check
// Asks the worker where two versions of a page differ.

/** @import {Box} from "./types.js" */

/** @typedef {{regions: Box[], share: number, bitmap: ImageBitmap | null}} Differences */

/** @type {Worker | null} */
let worker = null;
let last = 0;
/** @type {{id: number, resolve: (result: Differences | null) => void} | null} */
let current = null;

/**
 * Compares two pictures. Only the newest request counts: the older ones resolve to null.
 * @param {{before: string, after: string, threshold: number, draw: boolean}} request
 * @returns {Promise<Differences | null>}
 */
export function compare(request) {
  if (!worker) {
    worker = new Worker(new URL("./diff-worker.js", import.meta.url), { type: "module" });
    worker.onmessage = ({ data }) => {
      if (current?.id !== data.id) {
        data.bitmap?.close();
        return;
      }
      current?.resolve(data.regions ? data : null);
      current = null;
    };
  }
  current?.resolve(null);
  last += 1;
  const id = last;
  return new Promise((resolve) => {
    current = { id, resolve };
    worker?.postMessage({ ...request, id });
  });
}
