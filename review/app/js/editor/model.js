// @ts-check
// The layout as it is being edited: snapshots, undo, and the list of changes against the original file.
/** @import {Change, Entry, LayoutEdit, RawItem, Snapshot} from "./types.js" */
import {same} from "./geometry.js";

const MERGE_TIME = 800;  // edits with the same tag that are closer together than this, in ms, are undone together

/** @param {Record<string, any>} layout @returns {Snapshot} */
export function snapshotOf(layout) {
  const {items, ...page} = layout;
  return {entries: (items ?? []).map((/** @type {RawItem} */ raw, /** @type {number} */ i) => ({id: String(i), raw})), page};
}

/** @param {Snapshot} snapshot */
export const layoutOf = ({entries, page}) => ({...page, items: entries.map(entry => entry.raw)});

/** A copy of an item with some fields changed. A value of undefined or null removes the field.
 * @param {RawItem} raw @param {Record<string, any>} fields @returns {RawItem} */
export const changed = (raw, fields) => Object.fromEntries(Object.entries({...raw, ...fields}).filter(([, value]) => value !== undefined && value !== null));

/** @param {Snapshot} snapshot @param {ReadonlyMap<string, Record<string, any>>} edits  the fields to change, by item @returns {Snapshot} */
export const withItems = (snapshot, edits) => ({
  ...snapshot,
  entries: snapshot.entries.map(entry => {
    const fields = edits.get(entry.id);
    return fields ? {...entry, raw: changed(entry.raw, fields)} : entry;
  }),
});

/** @param {Snapshot} snapshot @param {Record<string, any>} fields @returns {Snapshot} */
export const withPage = (snapshot, fields) => ({...snapshot, page: changed(snapshot.page, fields)});

/** The fields that differ, with null for the ones that are gone. @param {Record<string, any>} before @param {Record<string, any>} after */
export const difference = (before, after) => Object.fromEntries(
  [...new Set([...Object.keys(before), ...Object.keys(after)])]
    .filter(name => !same(before[name], after[name]))
    .map(name => [name, after[name] ?? null]));

/** The most numbers that can stay where they are when a list is put in a new order: its longest rising part.
 * @param {readonly number[]} order @returns {Set<number>} */
function longestRise(order) {
  /** @type {number[]} */ const lengths = [];
  /** @type {number[]} */ const from = [];
  order.forEach((value, i) => {
    lengths[i] = 1;
    from[i] = -1;
    for (let j = 0; j < i; j++) if (order[j] < value && lengths[j] + 1 > lengths[i]) { lengths[i] = lengths[j] + 1; from[i] = j; }
  });
  const kept = new Set();
  for (let i = lengths.indexOf(Math.max(...lengths)); i >= 0; i = from[i]) kept.add(order[i]);
  return kept;
}

/**
 * The fewest changes that turn the original file into a snapshot. Every index counts the items of the original.
 * An item that moved forward or back in the order of painting is taken out and put in again.
 * @param {Snapshot} original @param {Snapshot} snapshot @returns {Change[]}
 */
export function changesBetween(original, snapshot) {
  const places = new Map(original.entries.map((entry, i) => [entry.id, i]));
  const known = snapshot.entries.flatMap(entry => places.has(entry.id) ? [/** @type {number} */ (places.get(entry.id))] : []);
  const staying = longestRise(known);
  /** @type {Change[]} */ const edits = [];
  /** @type {Change[]} */ const inserts = [];
  let next = original.entries.length;
  for (const {id, raw} of [...snapshot.entries].reverse()) {
    const place = places.get(id);
    if (place === undefined || !staying.has(place)) {
      inserts.unshift({insert: raw, at: next});
      continue;
    }
    next = place;
    const fields = difference(original.entries[place].raw, raw);
    if (Object.keys(fields).length) edits.unshift({index: place, fields});
  }
  const removals = original.entries.flatMap((_, i) => staying.has(i) ? [] : [/** @type {Change} */ ({index: i, remove: true})]);
  const page = difference(original.page, snapshot.page);
  return [...edits, ...removals, ...inserts, ...(Object.keys(page).length ? [{layout: page}] : [])];
}

/** Whether a new item is a removed one that was put back in another place. @param {RawItem} a @param {RawItem} b */
const alike = (a, b) => a.voice === b.voice && (a.from || b.from ? same(a.from, b.from) : same(a.lines, b.lines));

/**
 * Make some changes to the original layout. Changes that don't fit are left out and described.
 * @param {Snapshot} original @param {readonly Change[]} changes
 * @param {(index: number) => number | null} [find]  where the item with this number is now, or null if it is gone
 * @param {(index: number) => string} [describe]
 * @returns {{snapshot: Snapshot, skipped: string[]}}
 */
export function applyChanges(original, changes, find = index => index, describe = index => `item ${index + 1}`) {
  /** @type {string[]} */ const skipped = [];
  /** @type {Map<number, Record<string, any>>} */ const edits = new Map();
  const removed = new Set();
  /** @type {{at: number, raw: RawItem}[]} */ const inserts = [];
  let page = original.page;
  const count = original.entries.length;
  for (const change of changes) {
    if ("layout" in change) {
      page = changed(page, change.layout);
    } else if ("insert" in change) {
      // The item that it goes in front of may have moved or gone. Then its old number is the best guess.
      const at = find(change.at);
      inserts.push({at: Math.min(Math.max(at ?? change.at, 0), count), raw: change.insert});
    } else {
      const place = change.index < 0 ? null : find(change.index);
      if (place === null || place >= count) skipped.push("remove" in change ? `Deleting ${describe(change.index)}` : `Changing ${Object.keys(change.fields).join(", ")} of ${describe(change.index)}`);
      else if ("remove" in change) removed.add(place);
      else edits.set(place, {...edits.get(place), ...change.fields});
    }
  }
  const gone = [...removed];
  let fresh = 0;
  const placed = inserts.map(({at, raw}) => {
    const match = gone.findIndex(i => alike(original.entries[i].raw, raw));
    const id = match < 0 ? `new-${fresh++}` : original.entries[gone.splice(match, 1)[0]].id;
    return {at, entry: {id, raw}};
  });
  /** @type {Entry[]} */ const entries = [];
  for (let i = 0; i <= count; i++) {
    entries.push(...placed.filter(({at}) => at === i).map(({entry}) => entry));
    if (i === count || removed.has(i)) continue;
    const fields = edits.get(i), entry = original.entries[i];
    entries.push(fields ? {...entry, raw: changed(entry.raw, fields)} : entry);
  }
  return {snapshot: {entries, page}, skipped};
}

/** Where each item that some changes mention is in a newer layout. An item is known by its voice and first line.
 * @param {Record<string, string>} names  by number, in the old layout @param {readonly string[]} now @returns {(index: number) => number | null} */
export function finder(names, now) {
  return index => {
    const name = names[index];
    if (name === undefined || now[index] === name) return index < now.length || name === undefined ? index : null;
    const places = now.flatMap((other, i) => other === name ? [i] : []);
    return places.length ? places.reduce((best, i) => Math.abs(i - index) < Math.abs(best - index) ? i : best) : null;
  };
}

/** The numbers of the items that some changes mention. @param {readonly Change[]} changes */
export const mentioned = changes => changes.flatMap(change => "index" in change ? [change.index] : "at" in change ? [change.at] : []);

/** The steps that undo and redo move through. */
export class History {
  /** @param {readonly Snapshot[]} steps */
  constructor(steps) {
    this.steps = [...steps];
    this.place = this.steps.length - 1;
    /** @type {{tag: string | null, time: number}} */
    this.last = {tag: null, time: 0};
  }

  get current() { return this.steps[this.place]; }
  get canUndo() { return this.place > 0; }
  get canRedo() { return this.place < this.steps.length - 1; }

  /** Add a step. Quick edits with the same tag become one. @param {Snapshot} snapshot @param {string | null} [tag] @returns {boolean} whether anything changed */
  commit(snapshot, tag = null) {
    const now = Date.now(), {current} = this;
    if (snapshot === current || (same(snapshot.page, current.page) && same(snapshot.entries, current.entries))) return false;
    const merge = tag !== null && tag === this.last.tag && now - this.last.time < MERGE_TIME && this.place > 0;
    this.steps = [...this.steps.slice(0, this.place + (merge ? 0 : 1)), snapshot];
    this.place = this.steps.length - 1;
    this.last = {tag, time: now};
    return true;
  }

  /** @param {number} way @returns {boolean} */
  travel(way) {
    const place = this.place + way;
    if (place < 0 || place >= this.steps.length) return false;
    this.place = place;
    this.last = {tag: null, time: 0};
    return true;
  }
}
