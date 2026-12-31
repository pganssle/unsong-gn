// @ts-check
// The hash that git gives a file, which says what version of a layout an edit was made on.
//
// This doesn't use crypto.subtle, which can't answer at once and is missing on pages without HTTPS. A repository uses
// either SHA-1 or SHA-256 for all of its hashes, so the caller says how long the others are.

const turn = (/** @type {number} */ x, /** @type {number} */ by) => x << by | x >>> 32 - by;

/** Fill the last block as both hashes want it. @param {Uint8Array} head @param {Uint8Array} body */
function padded(head, body) {
  const length = head.length + body.length, bytes = new Uint8Array(((length + 8 >> 6) + 1) * 64), view = new DataView(bytes.buffer);
  bytes.set(head);
  bytes.set(body, head.length);
  bytes[length] = 0x80;
  view.setUint32(bytes.length - 4, length * 8);
  return view;
}

/** @param {number[]} state @param {number[]} result */
const plus = (state, result) => state.map((value, i) => value + result[i] | 0);

/** @param {DataView} view */
function sha1(view) {
  let state = [0x67452301, 0xefcdab89, 0x98badcfe, 0x10325476, 0xc3d2e1f0];
  const words = new Int32Array(80);
  for (let start = 0; start < view.byteLength; start += 64) {
    for (let i = 0; i < 80; i++) words[i] = i < 16 ? view.getInt32(start + i * 4) : turn(words[i - 3] ^ words[i - 8] ^ words[i - 14] ^ words[i - 16], 1);
    let [a, b, c, d, e] = state;
    for (let i = 0; i < 80; i++) {
      const [mix, key] = i < 20 ? [b & c | ~b & d, 0x5a827999] : i < 40 ? [b ^ c ^ d, 0x6ed9eba1] : i < 60 ? [b & c | b & d | c & d, 0x8f1bbcdc] : [b ^ c ^ d, 0xca62c1d6];
      [a, b, c, d, e] = [turn(a, 5) + mix + e + key + words[i] | 0, a, turn(b, 30), c, d];
    }
    state = plus(state, [a, b, c, d, e]);
  }
  return state;
}

/** The first 32 bits after the point of a root of each of the first primes. @param {number} count @param {number} power */
function roots(count, power) {
  /** @type {number[]} */ const primes = [];
  for (let n = 2; primes.length < count; n++) if (primes.every(p => n % p)) primes.push(n);
  return primes.map(p => { const root = p ** power; return (root - Math.floor(root)) * 2 ** 32 | 0; });
}

/** @param {DataView} view */
function sha256(view) {
  let state = roots(8, 1 / 2);
  const keys = roots(64, 1 / 3), words = new Int32Array(64);
  const right = (/** @type {number} */ x, /** @type {number} */ by) => turn(x, 32 - by);
  for (let start = 0; start < view.byteLength; start += 64) {
    for (let i = 0; i < 64; i++) {
      if (i < 16) { words[i] = view.getInt32(start + i * 4); continue; }
      const x = words[i - 15], y = words[i - 2];
      words[i] = words[i - 16] + (right(x, 7) ^ right(x, 18) ^ x >>> 3) + words[i - 7] + (right(y, 17) ^ right(y, 19) ^ y >>> 10);
    }
    let [a, b, c, d, e, f, g, h] = state;
    for (let i = 0; i < 64; i++) {
      const first = h + (right(e, 6) ^ right(e, 11) ^ right(e, 25)) + (e & f ^ ~e & g) + keys[i] + words[i];
      const second = (right(a, 2) ^ right(a, 13) ^ right(a, 22)) + (a & b ^ a & c ^ b & c);
      [a, b, c, d, e, f, g, h] = [first + second | 0, a, b, c, d + first | 0, e, f, g];
    }
    state = plus(state, [a, b, c, d, e, f, g, h]);
  }
  return state;
}

/** @param {string} text @param {number} [digits]  how long the repository's hashes are: 40 or 64 */
export function blobHash(text, digits = 40) {
  const encoder = new TextEncoder(), body = encoder.encode(text), view = padded(encoder.encode(`blob ${body.length}\0`), body);
  return (digits === 64 ? sha256 : sha1)(view).map(value => (value >>> 0).toString(16).padStart(8, "0")).join("");
}
