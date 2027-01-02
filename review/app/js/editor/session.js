// @ts-check
// What is being edited, what the engine says about it, and what is selected. The stage and the panel show this, and
// pointer.js, keys.js and actions.js change it.
/** @import {Box, Engine, Entry, Field, ItemInfo, Note, Pane, Point, RawItem, Scene, Schema, Snapshot} from "./types.js" */
import {touches} from "./geometry.js";
import {History, layoutOf, withItems, withPage} from "./model.js";
import {scriptLines} from "./wording.js";

/**
 * @typedef {{field: string, index: number | null, id: string | null}} Region
 *   One rectangle: a box of an item, or one in a list that belongs to the page.
 * @typedef {{label: string, voice: string, fields: RawItem}} Kind  something that can be added
 * @typedef {{field: string, id: string | null, kind?: undefined} | {kind: Kind, field?: undefined, id?: undefined}} Drawing
 *   A rectangle that the user is about to draw, or an item that the next click places.
 */

const NOTES_EVERY = 160;  // ms between checks of the whole page while something is dragged

export class Session {
  /** @param {{engine: Engine, pane: Pane, script: any[] | null, original: Snapshot, steps: Snapshot[], readOnly: boolean}} options */
  constructor({engine, pane, script, original, steps, readOnly}) {
    this.engine = engine;
    this.pane = pane;
    // The engine gets the script with every question, so leave out the descriptions of the pictures.
    this.script = script && script.map(({panel, dialogue = [], captions = [], sfx = []}) => ({panel, dialogue, captions, sfx}));
    this.scriptLines = scriptLines(this.script);
    this.original = original;
    this.history = new History(steps);
    this.readOnly = readOnly;
    /** @type {Schema} */ this.schema = engine.schema();
    this.fields = new Map(this.schema.fields.map(field => [field.name, field]));

    /** The snapshot during a drag. @type {Snapshot | null} */ this.draft = null;
    /** @type {Map<string, ItemInfo>} */ this.info = new Map();
    /** @type {{text: string, ids: string[]}[]} */ this.problems = [];
    /** @type {{text: string, ids: string[]}[]} */ this.advisories = [];
    /** Why the engine couldn't lay out the page at all. @type {string | null} */ this.failure = null;

    /** @type {readonly string[]} */ this.selected = [];
    /** @type {Region | null} */ this.region = null;
    /** @type {Drawing | null} */ this.drawing = null;
    /** The handle that the arrow keys move. */ this.handle = "body";
    /** Whether a click or tap adds to the selection, as with Shift. Fingers have no Shift. */ this.several = false;
    this.showRegions = false;
    this.snapping = true;
    /** Lines that show what a drag snapped to. @type {readonly import("./snapping.js").Guide[]} */ this.guides = [];
    /** The shape of the selected item whose points can be moved, by its number in "behind". @type {number | null} */ this.shape = null;
    /** The points of the shape that is being traced. @type {readonly Point[]} */ this.trace = [];
    /** Where the pointer is while a shape is being traced point by point. @type {Point | null} */ this.hover = null;
    /** The rectangle that is being drawn. @type {Box | null} */ this.marquee = null;
    this.fresh = 0;  // for the names of new items
    this.checked = 0;
    this.fullCost = 0;

    /** Set by index.js. @type {(scene: Scene, ids: string[], whole: boolean) => void} */ this.paint = () => {};
    /** Show the selection and the panel again. @type {(dragging: boolean) => void} */ this.show = () => {};
    /** @type {() => void} */ this.committed = () => {};
    /** Stop a drag, and say whether there was one. Set by pointer.js. @type {() => boolean} */ this.cancel = () => false;
  }

  get current() { return this.draft ?? this.history.current; }
  get height() { return this.pane.size.height; }

  /** @param {string} id @returns {Entry | undefined} */
  entry(id) { return this.current.entries.find(entry => entry.id === id); }
  /** @param {string} id @returns {RawItem} */
  raw(id) { return this.entry(id)?.raw ?? {voice: "", at: [0, 0]}; }
  /** The only selected item, or null. */
  get only() { return this.selected.length === 1 ? this.selected[0] : null; }

  /** The field that a shape is being traced for, or null. */
  get tracing() { const {field} = this.drawing ?? {}; return field && this.fields.get(field)?.type === "shapes" ? field : null; }

  /** @param {string} name */
  voice(name) { return this.schema.voices.find(voice => voice.name === name); }

  /** Whether the engine uses a field for a voice. @param {string} name @param {string} voice */
  applies(name, voice) {
    const field = this.fields.get(name);
    return Boolean(field && field.scope === "item" && (!field.voices || field.voices.includes(voice)));
  }

  /** The balloons that are drawn as one shape with this one, itself included. @param {string} id @returns {string[]} */
  joinedWith(id) {
    const {voice, join} = this.raw(id);
    return join && this.applies("join", voice) ? this.current.entries.filter(({raw}) => raw.join === join && raw.voice === voice).map(entry => entry.id) : [id];
  }

  /** @param {readonly string[]} ids @param {Snapshot} [snapshot] @returns {Scene} */
  ask(ids, snapshot = this.current) {
    const wanted = new Set(ids), {items: _, ...page} = layoutOf(snapshot);
    return this.engine.scene({layout: {...page, items: snapshot.entries.filter(({id}) => wanted.has(id)).map(({raw}) => raw)}, script: this.script, height: this.height});
  }

  /** @param {readonly string[]} ids @returns {Box[]} */
  boxes(ids) { return ids.flatMap(id => { const info = this.info.get(id); return info ? [info.box] : []; }); }

  /** Lay out the whole page again. */
  measure() {
    const before = performance.now(), {entries} = this.current, ids = entries.map(entry => entry.id);
    try {
      const scene = this.ask(ids);
      this.failure = null;
      this.info = new Map(scene.items.map((info, i) => [ids[i], info]));
      this.takeNotes(scene, ids);
      this.paint(scene, ids, true);
    } catch (error) {
      this.failure = error instanceof Error ? error.message : String(error);
    }
    this.checked = performance.now();
    this.fullCost = this.checked - before;
  }

  /** @param {Scene} scene @param {readonly string[]} ids */
  takeNotes(scene, ids) {
    const linked = (/** @type {Note[]} */ notes) => notes.map(({text, items}) => ({text, ids: items.map(i => ids[i])}));
    this.problems = linked(scene.problems);
    this.advisories = linked(scene.advisories);
  }

  /** Lay out only these items, which is quick enough for every frame. The rest of the page is checked now and then.
   * @param {readonly string[]} changed */
  measureSome(changed) {
    if (this.fullCost < 4 || performance.now() - this.checked > Math.max(NOTES_EVERY, this.fullCost * 8)) return this.measure();
    const wanted = new Set(changed.flatMap(id => this.joinedWith(id))), ids = this.current.entries.map(entry => entry.id).filter(id => wanted.has(id));
    try {
      const scene = this.ask(ids);
      scene.items.forEach((info, i) => this.info.set(ids[i], info));
      this.paint(scene, ids, false);
    } catch (error) {
      this.failure = error instanceof Error ? error.message : String(error);
    }
  }

  /** Whether an item's words would fit in its bubble with these fields. @param {string} id @param {Record<string, any>} fields */
  fits(id, fields) {
    const snapshot = withItems(this.history.current, new Map([[id, fields]]));
    return !this.ask([id], snapshot).problems.some(({text}) => text.includes("don't fit in its bubble"));
  }

  // ---- Editing ----

  /** Show an edit without adding it to the history, as during a drag. @param {ReadonlyMap<string, Record<string, any>>} edits */
  try(edits) {
    this.draft = withItems(this.history.current, edits);
    this.measureSome([...edits.keys()]);
    this.show(true);
  }

  /** @param {Record<string, any>} fields */
  tryPage(fields) {
    this.draft = withPage(this.history.current, fields);
    this.show(true);
  }

  /** Keep the edit that is being tried. @param {string | null} [tag] */
  keep(tag = null) { if (this.draft) this.commit(this.draft, tag); }

  /** Drop the edit that is being tried. */
  drop() {
    if (!this.draft) return;
    this.draft = null;
    this.measure();
    this.show(false);
  }

  /** @param {Snapshot} snapshot @param {string | null} [tag] */
  commit(snapshot, tag = null) {
    this.draft = null;
    if (this.readOnly) return this.show(false);
    const changed = this.history.commit(snapshot, tag);
    this.settle();
    if (changed) this.committed();
  }

  /** @param {number} way */
  travel(way) {
    if (this.draft || this.readOnly || !this.history.travel(way)) return false;
    this.settle();
    this.committed();
    return true;
  }

  settle() {
    this.selected = this.selected.filter(id => this.entry(id));
    if (this.region && !this.regionBox(this.region)) this.region = null;
    if (!this.only || !this.raw(this.only).behind?.[this.shape ?? 0]) this.shape = null;
    this.measure();
    this.show(false);
  }

  /** Change some fields of some items. A value of undefined removes a field.
   * @param {readonly string[]} ids @param {Record<string, any>} fields @param {string | null} [tag] */
  edit(ids, fields, tag = null) { this.commit(withItems(this.current, new Map(ids.map(id => [id, fields]))), tag && `${ids.join()} ${tag}`); }

  /** @param {Record<string, any>} fields @param {string | null} [tag] */
  editPage(fields, tag = null) { this.commit(withPage(this.current, fields), tag && `page ${tag}`); }

  // ---- Selecting ----

  /** @param {readonly string[]} ids @param {string} [handle] */
  select(ids, handle = "body") {
    this.selected = ids;
    this.region = null;
    this.shape = null;
    this.handle = handle;
    this.show(false);
  }

  /** Add an item to the selection, or take it out. @param {string} id */
  toggle(id) { this.select(this.selected.includes(id) ? this.selected.filter(other => other !== id) : [...this.selected.filter(other => this.entry(other)), id]); }

  /** @param {boolean} on */
  selectSeveral(on) {
    this.several = on;
    if (on) { this.region = null; this.shape = null; this.trace = []; this.drawing = null; this.pane.suspendPan(false); }
    this.show(false);
  }

  /** @param {Region | null} region */
  selectRegion(region) {
    this.region = region;
    this.shape = null;
    this.selected = region?.id ? [region.id] : [];
    this.handle = "body";
    this.show(false);
  }

  /** @param {Drawing | null} drawing */
  draw(drawing) {
    this.drawing = drawing;
    this.shape = null;
    this.trace = [];
    this.hover = null;
    if (drawing) this.several = false;
    this.pane.suspendPan(Boolean(drawing));
    this.show(false);
  }

  // ---- Rectangles ----

  /** The fields that hold rectangles. "boxes" are lists that belong to the page, and "box" is one of an item. @param {"box" | "boxes"} type @returns {Field[]} */
  boxFields(type) { return this.schema.fields.filter(field => field.type === type && field.scope === (type === "box" ? "item" : "layout")); }

  /** @param {Region} region @returns {Box | null} */
  regionBox({field, index, id}) {
    const box = id !== null ? this.entry(id)?.raw[field] : this.current.page[field]?.[index ?? 0];
    return Array.isArray(box) && box.length === 4 ? /** @type {Box} */ (box) : null;
  }

  /** Every rectangle that can be seen now. @returns {{region: Region, box: Box}[]} */
  regions() {
    const all = this.showRegions || this.drawing?.id === null || (this.region && this.region.id === null), chosen = this.boxes(this.selected);
    // An area that a selected item covers shows by itself, because that is a problem.
    const page = this.boxFields("boxes").flatMap(({name}) => (this.current.page[name] ?? []).map((/** @type {Box} */ box, /** @type {number} */ index) => ({region: {field: name, index, id: null}, box})))
      .filter(({region, box}) => all || (region.field === "keep_clear" && chosen.some(other => touches(other, box))));
    const items = this.current.entries.filter(({id}) => this.showRegions || this.selected.includes(id))
      .flatMap(({id, raw}) => this.boxFields("box").filter(({name}) => Array.isArray(raw[name])).map(({name}) => ({region: {field: name, index: null, id}, box: raw[name]})));
    return [...page, ...items];
  }

  /** The fields that put a rectangle in its place, or take it away. @param {Region} region @param {Box | null} box @returns {Record<string, any>} */
  regionFields({field, index, id}, box) {
    if (id !== null) return {[field]: box ?? undefined};
    const boxes = [...(this.current.page[field] ?? [])];
    if (box) boxes[index ?? boxes.length] = box; else boxes.splice(index ?? 0, 1);
    return {[field]: boxes};
  }

  /** @param {Region} region @param {Box | null} box @param {string | null} [tag] */
  setRegion(region, box, tag = null) {
    const fields = this.regionFields(region, box);
    if (region.id !== null) this.edit([region.id], fields, tag); else this.editPage(fields, tag);
  }
}
