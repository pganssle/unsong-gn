// @ts-check
// Checkpoints of the layout that can be returned to. They stay in this browser.
//
// The first one is the page as it is in the file. If the file changes, its new version becomes the original, and the old
// one is kept as an ordinary checkpoint.
/** @import {RawItem, Snapshot} from "./types.js" */
import {same} from "./geometry.js";
import {layoutOf} from "./model.js";

/** @typedef {{name: string, time: number, layout: Record<string, any>}} Checkpoint */

export class Checkpoints {
  /** @param {string} path @param {string} base  the hash of the file @param {Snapshot} original */
  constructor(path, base, original) {
    this.key = `unsong-review-checkpoints:${path}`;
    this.base = base;
    const first = {name: "Original", time: Date.now(), layout: layoutOf(original)};
    /** @type {{base: string, checkpoints: Checkpoint[]} | null} */ let kept = null;
    try { kept = JSON.parse(localStorage.getItem(this.key) ?? "null"); } catch { /* It is damaged, so start again. */ }
    const usable = (Array.isArray(kept?.checkpoints) ? kept.checkpoints : []).filter(c => c && typeof c.name === "string" && Array.isArray(c.layout?.items));
    if (!usable.length) this.list = [first];
    else if (kept?.base === base) this.list = [first, ...usable.slice(1)];
    else this.list = [first, ...(same(usable[0].layout, first.layout) ? [] : [{...usable[0], name: "Older original"}]), ...usable.slice(1)];
  }

  /** @param {Snapshot} snapshot @returns {boolean} whether the browser could store it */
  add(snapshot) {
    const last = Math.max(0, ...this.list.map(({name}) => Number(/^Checkpoint (\d+)$/.exec(name)?.[1] ?? 0)));
    this.list = [...this.list, {name: `Checkpoint ${last + 1}`, time: Date.now(), layout: layoutOf(snapshot)}];
    return this.store();
  }

  /** @param {Checkpoint} checkpoint */
  remove(checkpoint) {
    this.list = this.list.filter(other => other !== checkpoint);
    return this.store();
  }

  store() {
    try {
      if (this.list.length > 1) localStorage.setItem(this.key, JSON.stringify({base: this.base, checkpoints: this.list})); else localStorage.removeItem(this.key);
      return true;
    } catch { return false; }
  }
}

/** The snapshot for a checkpoint. Items that are still the same keep their names, and so does the first other item in each
 * place, so that the list of changes stays short. @param {Checkpoint} checkpoint @param {Snapshot} original @param {Snapshot} current @returns {Snapshot} */
export function restored({layout}, original, current) {
  const {items, ...page} = layout, left = new Map([...current.entries, ...original.entries].map(entry => [entry.id, entry.raw]));
  /** @type {(string | null)[]} */ const ids = items.map((/** @type {RawItem} */ raw) => {
    const found = [...left].find(([, other]) => same(other, raw));
    if (found) left.delete(found[0]);
    return found?.[0] ?? null;
  });
  let fresh = 0;
  return {page, entries: items.map((/** @type {RawItem} */ raw, /** @type {number} */ i) => {
    let id = ids[i];
    if (id === null) {
      id = [...left].find(([, other]) => other.voice === raw.voice && same(other.from, raw.from) && (raw.from || same(other.lines, raw.lines)))?.[0] ?? null;
      if (id === null && left.has(String(i))) id = String(i);
      if (id !== null) left.delete(id); else id = `restored-${Date.now()}-${fresh++}`;
    }
    return {id, raw};
  })};
}
