// @ts-check
// Shrinks pages for the list, two at a time so that the page being read comes first.

/** @type {{url: string, width: number}[]} */
const queue = [];
let running = 0;

async function run() {
  while (running < 2 && queue.length) {
    // The newest requests are the ones on screen.
    const { url, width } = /** @type {{url: string, width: number}} */ (queue.pop());
    running += 1;
    make(url, width)
      .catch(() => null)
      .then((bitmap) => {
        running -= 1;
        /** @type {any} */ (self).postMessage({ url, bitmap }, bitmap ? [bitmap] : []);
        run();
      });
  }
}

/** @param {string} url @param {number} width */
async function make(url, width) {
  const response = await fetch(url, /** @type {any} */ ({ priority: "low" }));
  if (!response.ok) return null;
  return createImageBitmap(await response.blob(), { resizeWidth: width, resizeQuality: "medium" });
}

self.onmessage = ({ data }) => {
  queue.push(data);
  run();
};
