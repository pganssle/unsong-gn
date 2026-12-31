// @ts-check
// The comic's own fonts.
//
// Some of them are commercial, so a public page can't include them. The page starts with openly licensed stand-ins,
// and this module replaces those with the real fonts from this computer. They are handed to the engine and kept in this
// browser's IndexedDB, so that nobody is asked twice. They are never sent anywhere.
/** @import {Engine, FontRole} from "./types.js" */

const DATABASE = "unsong-review-fonts", STORE = "fonts";

/** @typedef {{role: string, name: string, bytes: ArrayBuffer}} KeptFont */

/** The fonts that each engine has been given, by role. @type {WeakMap<Engine, Map<string, string>>} */
const loaded = new WeakMap();
/** @type {Set<() => void>} */
const listeners = new Set();

/** Hear when the engine gets other fonts, because everything has to be measured again. @param {() => void} callback @returns {() => void} */
export function onFonts(callback) {
  listeners.add(callback);
  return () => { listeners.delete(callback); };
}

/** @param {Engine} engine */
const given = engine => loaded.get(engine) ?? new Map();

/** The roles that a stand-in fills now. @param {Engine} engine @returns {FontRole[]} */
export const standIns = engine => engine.fontRoles().filter(role => !role.bundled && !given(engine).has(role.role));

/** The stand-ins that some items need. A role is named after its voice, such as "verse" and "verse-accent".
 * @param {Engine} engine @param {readonly import("./types.js").RawItem[]} items @param {readonly string[]} words */
export function standInsFor(engine, items, words) {
  const voices = new Set(items.map(({voice}) => voice)), text = words.join("");
  return standIns(engine).filter(({role}) => role === "sfx-lower" ? items.some(({lowercase}) => lowercase)
    : role === "music" ? /[\u2669-\u266c]/.test(text) : role === "hebrew" ? /[\u0590-\u05ff]/.test(text) : voices.has(role.split("-")[0]) || (role.startsWith("uriel") && voices.has("ring")));
}

/** Whether this browser can offer the fonts that are installed. Only Chromium can. */
export const canReadInstalled = () => "queryLocalFonts" in window;

/** @param {Engine} engine @param {readonly KeptFont[]} fonts @returns {string[]} the labels of the roles that were filled */
function give(engine, fonts) {
  const roles = new Map(engine.fontRoles().map(role => [role.role, role])), now = new Map(given(engine));
  const done = [];
  for (const {role, name, bytes} of fonts) {
    const known = roles.get(role);
    if (!known) continue;
    try {
      engine.setFont(role, new Uint8Array(bytes));
      now.set(role, name);
      done.push(known.label);
    } catch (error) {
      console.warn(`The engine can't use ${name}.`, error);
    }
  }
  loaded.set(engine, now);
  if (done.length) for (const listener of listeners) listener();
  return done;
}

/** @param {IDBTransactionMode} mode @param {(store: IDBObjectStore) => IDBRequest | void} work @returns {Promise<any>} */
function store(mode, work) {
  return new Promise((resolve, reject) => {
    const opening = indexedDB.open(DATABASE, 1);
    opening.onupgradeneeded = () => opening.result.createObjectStore(STORE, {keyPath: "role"});
    opening.onerror = () => reject(opening.error);
    opening.onsuccess = () => {
      const database = opening.result, transaction = database.transaction(STORE, mode), request = work(transaction.objectStore(STORE));
      transaction.oncomplete = () => { database.close(); resolve(request?.result); };
      transaction.onerror = transaction.onabort = () => { database.close(); reject(transaction.error); };
    };
  });
}

/** @param {readonly KeptFont[]} fonts */
async function keep(fonts) {
  try {
    await store("readwrite", fontStore => { for (const font of fonts) fontStore.put(font); });
  } catch (error) {
    console.warn("The browser couldn't keep the fonts, so it will have to ask again.", error);
  }
}

/** For each role that needs a font, the best one there is. A role lists the fonts it wants with the best first.
 * @template T @param {readonly FontRole[]} roles @param {ReadonlyMap<string, T>} byName @returns {{role: FontRole, name: string, font: T}[]} */
const matching = (roles, byName) => roles.flatMap(role => {
  const name = role.postscriptNames.find(wanted => byName.has(wanted));
  return name === undefined ? [] : [{role, name, font: /** @type {T} */ (byName.get(name))}];
});

/**
 * Give the engine the fonts that this browser kept, or those that a local server offers. This asks nothing of the user.
 * @param {Engine} engine @param {{url?: string | null}} [local]  the address of the local server's fonts
 * @returns {Promise<string[]>} the labels of the roles that were filled
 */
export async function restoreFonts(engine, {url = null} = {}) {
  const missing = standIns(engine);
  if (!missing.length) return [];
  const fonts = url ? await serverFonts(new URL(url, document.baseURI), missing) : [];
  const have = new Set(fonts.map(font => font.role));
  if (have.size < missing.length) {
    try {
      const kept = /** @type {KeptFont[]} */ (await store("readonly", fontStore => fontStore.getAll()));
      fonts.push(...kept.filter(({role}) => !have.has(role) && missing.some(other => other.role === role)));
    } catch { /* A private window may have no IndexedDB. The stand-ins still work. */ }
  }
  const done = give(engine, fonts);
  if (!standIns(engine).length || !canReadInstalled()) return done;
  try {
    // Someone who has allowed this before isn't asked again.
    const {state} = await navigator.permissions.query(/** @type {any} */ ({name: "local-fonts"}));
    if (state === "granted") done.push(...await useInstalledFonts(engine));
  } catch { /* The button in the panel does the same. */ }
  return done;
}

/** The fonts that the server on this computer has. letter_page.py's own choice comes first. For roles it doesn't know,
 * the server looks for the names that the engine wants.
 * @param {URL} at @param {readonly FontRole[]} missing @returns {Promise<KeptFont[]>} */
async function serverFonts(at, missing) {
  /** @typedef {{role: string, name: string, url: string}} Offer */
  const list = async (/** @type {URL} */ from) => {
    const answer = await fetch(from);
    if (!answer.ok) throw new Error(`${from.pathname}: ${answer.status}`);
    return (await answer.json()).fonts;
  };
  /** @type {Offer[]} */ let offers = [];
  try {
    offers = (await list(at)).filter((/** @type {Offer} */ {role}) => missing.some(other => other.role === role));
  } catch (error) {
    console.warn("letter_page.py's fonts couldn't be loaded.", error);
  }
  try {
    const others = missing.filter(({role}) => !offers.some(offer => offer.role === role));
    if (others.length) {
      const from = new URL("fonts/installed", at);
      for (const name of new Set(others.flatMap(role => role.postscriptNames))) from.searchParams.append("name", name);
      /** @type {Map<string, string>} */ const byName = new Map((await list(from)).map((/** @type {{name: string, url: string}} */ font) => [font.name, font.url]));
      offers = [...offers, ...matching(others, byName).map(({role, name, font}) => ({role: role.role, name, url: font}))];
    }
    /** @type {Map<string, Promise<ArrayBuffer>>} */ const files = new Map();
    const read = async (/** @type {string} */ url) => {
      const answer = await fetch(new URL(url, at));
      if (!answer.ok) throw new Error(`${url}: ${answer.status}`);
      return answer.arrayBuffer();
    };
    for (const {url} of offers) if (!files.has(url)) files.set(url, read(url));
    return await Promise.all(offers.map(async ({role, name, url}) => ({role, name, bytes: await /** @type {Promise<ArrayBuffer>} */ (files.get(url))})));
  } catch (error) {
    console.warn("The installed fonts couldn't be loaded.", error);
    return [];
  }
}

/** Use the fonts that are installed on this computer. The browser asks for permission, so this needs a click.
 * @param {Engine} engine @returns {Promise<string[]>} */
export async function useInstalledFonts(engine) {
  const roles = standIns(engine), wanted = [...new Set(roles.flatMap(role => role.postscriptNames))];
  const found = /** @type {{postscriptName: string, blob(): Promise<Blob>}[]} */ (await /** @type {any} */ (window).queryLocalFonts({postscriptNames: wanted}));
  const chosen = matching(roles, new Map(found.map(font => [font.postscriptName, font])));
  const files = new Map(await Promise.all([...new Set(chosen.map(({font}) => font))].map(async font => /** @type {const} */ ([font, await (await font.blob()).arrayBuffer()]))));
  const fonts = chosen.map(({role, name, font}) => ({role: role.role, name, bytes: /** @type {ArrayBuffer} */ (files.get(font))}));
  const done = give(engine, fonts);
  await keep(fonts);
  return done;
}

/** Use font files that the user chose or dropped. @param {Engine} engine @param {Iterable<File>} files
 * @returns {Promise<{done: string[], unknown: string[]}>} the labels of the roles that were filled, and the files that fit none */
export async function useFontFiles(engine, files) {
  /** @type {Map<string, ArrayBuffer>} */ const byName = new Map();
  /** @type {string[]} */ const unknown = [];
  const roles = engine.fontRoles().filter(role => !role.bundled);
  for (const file of files) {
    const bytes = await file.arrayBuffer(), name = postscriptName(bytes);
    if (name && roles.some(role => role.postscriptNames.includes(name))) byName.set(name, bytes); else unknown.push(name ? `${file.name} (${name})` : file.name);
  }
  const fonts = matching(roles, byName).map(({role, name, font}) => ({role: role.role, name, bytes: font}));
  const done = give(engine, fonts);
  await keep(fonts);
  return {done, unknown};
}

/** Forget the fonts that this browser kept. The page has to be loaded again to go back to the stand-ins. */
export const forgetFonts = () => store("readwrite", fontStore => { fontStore.clear(); });

/** Read the PostScript name from the "name" table of a TrueType or OpenType file. @param {ArrayBuffer} bytes @returns {string | null} */
export function postscriptName(bytes) {
  const view = new DataView(bytes);
  try {
    if (![0x00010000, 0x4f54544f, 0x74727565].includes(view.getUint32(0))) return null;
    for (let i = 0; i < view.getUint16(4); i++) {
      const record = 12 + i * 16;
      if (view.getUint32(record) !== 0x6e616d65) continue;  // "name"
      const table = view.getUint32(record + 8), strings = table + view.getUint16(table + 4);
      for (let k = 0; k < view.getUint16(table + 2); k++) {
        const entry = table + 6 + k * 12;
        if (view.getUint16(entry + 6) !== 6) continue;
        const wide = view.getUint16(entry) !== 1;  // Macintosh names have one byte for each character
        const name = new Uint8Array(bytes, strings + view.getUint16(entry + 10), view.getUint16(entry + 8));
        return new TextDecoder(wide ? "utf-16be" : "latin1").decode(name);
      }
    }
  } catch { /* It ends too early, so it isn't a whole font. */ }
  return null;
}
