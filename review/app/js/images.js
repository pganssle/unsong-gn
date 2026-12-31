// @ts-check
// Loads and decodes pictures. A decoded page takes about 12 MB, so only a few stay around.

const KEEP = 6;

/** @type {Map<string, {image: HTMLImageElement, ready: Promise<HTMLImageElement>}>} */
const cache = new Map();

/** @param {string} url @param {"high" | "low" | "auto"} priority */
function start(url, priority) {
  const image = new Image();
  image.decoding = "async";
  image.fetchPriority = priority;
  image.draggable = false;
  image.alt = "";
  image.src = url;
  return { image, ready: image.decode().then(() => image) };
}

/**
 * Gets a picture, decoded and ready to go on the page without a flash.
 * The element belongs to the cache: a picture that is needed twice at once needs a copy.
 * @param {string} url
 * @param {"high" | "low" | "auto"} [priority]
 * @returns {Promise<HTMLImageElement>}
 */
export function getImage(url, priority = "high") {
  let entry = cache.get(url);
  cache.delete(url);
  if (!entry) {
    entry = start(url, priority);
    entry.ready.catch(() => cache.delete(url));
  }
  // The last one in the map is the one used last.
  cache.set(url, entry);
  for (const [old, { image }] of cache) {
    if (cache.size <= KEEP) break;
    if (image.isConnected || old === url) continue;
    // Without a source, the browser can drop the decoded picture straight away.
    image.removeAttribute("src");
    cache.delete(old);
  }
  return entry.ready;
}

/** Whether a picture could go on the page right now. @param {string} url */
export function isReady(url) {
  return cache.get(url)?.image.complete ?? false;
}

/**
 * Loads a full-size PNG outside the cache. These are several megabytes, so leaving the page stops them.
 * @param {string} url
 * @returns {{ready: Promise<HTMLImageElement>, cancel: () => void}}
 */
export function loadFull(url) {
  const { image, ready } = start(url, "auto");
  return { ready, cancel: () => image.removeAttribute("src") };
}

/** @type {Worker | null} */
let worker = null;
/** @type {Map<string, (bitmap: ImageBitmap | null) => void>} */
const waiting = new Map();

/**
 * Makes a small picture for the page list. A worker does it, because decoding eighty whole
 * pages to show them the size of a stamp would take a gigabyte and freeze the page.
 * @param {string} url
 * @param {number} width in device pixels
 * @returns {Promise<ImageBitmap | null>}
 */
export function getThumbnail(url, width) {
  if (!worker) {
    worker = new Worker(new URL("./thumbnail-worker.js", import.meta.url), { type: "module" });
    worker.onmessage = ({ data }) => {
      waiting.get(data.url)?.(data.bitmap);
      waiting.delete(data.url);
    };
  }
  return new Promise((resolve) => {
    waiting.set(url, resolve);
    worker?.postMessage({ url, width });
  });
}
