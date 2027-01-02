// @ts-check
// Everything that can be done to the selection with a button or a key.
/** @import {Box, Entry, Point, RawItem} from "./types.js" */
/** @import {Region, Session} from "./session.js" */
import {add, around, centre, clamp, minus, same, shifted, simplified, whole} from "./geometry.js";
import {angleOf, bodyBox, handlesOf, movedBy, reshaped, boxHandles, tailKind, tipFields, tipsOf} from "./handles.js";
import {changed, withItems} from "./model.js";
import {WORD_FIELDS, markOf, rebroken, remarked} from "./wording.js";

const NEW_REGION = [260, 180];  // the size of a rectangle that was added without drawing it

/** What a new item of each voice starts with. Tails lead away from it by this much. @type {Record<string, RawItem>} */
const NEW = {
  speech: {lines: ["NEW BALLOON"], tail: [60, 160]},
  caption: {lines: ["New caption"]},
  voiceover: {lines: ["NEW VOICEOVER"]},
  uriel: {lines: ["New Words"], tail: [60, 160]},
  telepathy: {lines: ["New thought"], tail: [120, 220]},
  sfx: {lines: ["SOUND"]},
  verse: {lines: ["New verse"]},
  scripture: {lines: ["New scripture"]},
  ring: {lines: ["NEW RING"]},
};

/** Every kind of item that can be added. Telepathy has one for each colour of its frame. @param {Session} session @returns {{label: string, voice: string, fields: RawItem}[]} */
export const kinds = session => session.schema.voices.flatMap(({name, label}) => {
  const frames = name === "telepathy" ? session.fields.get("frame")?.options ?? [] : [];
  return frames.length ? frames.map(frame => ({label: `${label}, ${valueOf(frame)}`, voice: name, fields: {frame: valueOf(frame)}})) : [{label, voice: name, fields: {}}];
});

/** An option in the schema is a value, or an object with a label. @param {any} option */
export const valueOf = option => option !== null && typeof option === "object" ? option.value : option;

/** @param {Session} session @param {Point} point @returns {Point} */
const onPage = (session, [x, y]) => whole([clamp(x, 0, session.pane.size.width), clamp(y, 0, session.height)]);

/** The middle of the part of the page that can be seen. @param {Session} session @returns {Point} */
export function middleOfView({pane, height}) {
  const {left, top, width, height: tall} = pane.element.getBoundingClientRect();
  const [x, y] = pane.toPage({clientX: left + width / 2, clientY: top + tall / 2});
  return [clamp(x, 200, pane.size.width - 200), clamp(y, 150, height - 150)];
}

/** @param {Session} session @param {string} voice @param {RawItem} [fields] @param {Point} [at] */
export function addItem(session, voice, fields = {}, at = middleOfView(session)) {
  const {tail, ...rest} = NEW[voice] ?? {lines: ["New words"]}, place = onPage(session, at);
  const raw = {voice, at: place, ...rest, ...fields, ...(session.scriptLines && {stands_for: ""}), ...(tail && session.applies("tail", voice) && {tail: onPage(session, add(place, tail))})};
  const id = `added-${session.fresh++}`;
  session.commit({...session.current, entries: [...session.current.entries, {id, raw}]});
  session.select([id]);
  return id;
}

/** The item as it is in the file, if it is there and the user changed it. @param {Session} session @param {string} id @returns {Entry | null} */
export function originalOf({original, current}, id) {
  const before = original.entries.find(entry => entry.id === id), now = current.entries.find(entry => entry.id === id);
  return before && !(now && same(before.raw, now.raw)) ? before : null;
}

/** Discard the changes to some items. Deleted ones come back where they were. @param {Session} session @param {readonly string[]} ids */
export function revert(session, ids) {
  const {original, current} = session, places = new Map(original.entries.map((entry, i) => [entry.id, i]));
  let entries = [...current.entries];
  for (const id of ids) {
    const before = originalOf(session, id);
    if (!before) continue;
    const place = /** @type {number} */ (places.get(id));
    if (entries.some(entry => entry.id === id)) entries = entries.map(entry => entry.id === id ? before : entry);
    else {
      const next = entries.findIndex(entry => (places.get(entry.id) ?? -1) > place);
      entries.splice(next < 0 ? entries.length : next, 0, before);
    }
  }
  session.commit({...current, entries});
}

/** @param {Session} session */
export function remove(session) {
  const {region, selected, only, shape} = session;
  if (only && shape !== null) {
    // One point, if that leaves a shape, or else all of it.
    const point = /^point-(\d+)$/.exec(session.handle), points = session.raw(only).behind[shape];
    if (!point || points.length < 4) return removeShape(session, only, shape);
    session.handle = "body";
    return session.edit([only], {behind: session.raw(only).behind.map((/** @type {Point[]} */ old, /** @type {number} */ i) => i === shape ? old.toSpliced(Number(point[1]), 1) : old)});
  }
  if (region) {
    session.region = null;
    return session.setRegion(region, null);
  }
  if (!selected.length) return;
  session.commit({...session.current, entries: session.current.entries.filter(({id}) => !selected.includes(id))});
}

/** Move the selection forward or back in the order of painting. @param {Session} session @param {1 | -1} way @param {boolean} [far] */
export function reorder(session, way, far = false) {
  const entries = [...session.current.entries], chosen = entries.filter(({id}) => session.selected.includes(id));
  if (!chosen.length) return;
  const rest = entries.filter(entry => !chosen.includes(entry));
  const edge = way > 0 ? Math.max(...chosen.map(entry => entries.indexOf(entry))) : Math.min(...chosen.map(entry => entries.indexOf(entry)));
  // Step past the next item that isn't selected.
  const below = entries.slice(0, edge).filter(entry => !chosen.includes(entry)).length;
  const place = far ? (way > 0 ? rest.length : 0) : clamp(below + (way > 0 ? 1 : -1), 0, rest.length);
  session.commit({...session.current, entries: [...rest.slice(0, place), ...chosen, ...rest.slice(place)]});
}

/** @param {Session} session */
function freshJoin(session) {
  const used = new Set(session.current.entries.map(({raw}) => raw.join));
  let n = 1;
  while (used.has(`join${n}`)) n++;
  return `join${n}`;
}

/** Why the selection can't be joined, or null if it can. @param {Session} session */
export function joinTrouble(session) {
  const raws = session.selected.map(id => session.raw(id));
  if (raws.length < 2) return "Select two or more balloons to join.";
  if (raws.some(({voice}) => voice !== raws[0].voice || !session.applies("join", voice))) return "Only balloons of the same kind can be joined.";
  if (raws.some(({voice}) => voice !== "speech")) return "Only speech balloons can be joined.";
  if (raws[0].join && raws.every(({join}) => join === raws[0].join)) return "Already joined.";
  return null;
}

/** @param {Session} session */
export function join(session) {
  if (joinTrouble(session)) return false;
  const ids = [...new Set(session.selected.flatMap(id => session.joinedWith(id)))];
  // Joining what the file has joined already, after parting it, should leave nothing changed.
  const before = new Set(ids.map(id => session.original.entries.find(entry => entry.id === id)?.raw.join)), [old] = before;
  const name = session.selected.map(id => session.raw(id).join).find(Boolean) ?? (before.size === 1 && old && !session.current.entries.some(({raw}) => raw.join === old) ? old : freshJoin(session));
  session.edit(ids, {join: name});
  return true;
}

/** Take the selection out of the balloons it is joined to. A balloon that would be left alone is freed too. @param {Session} session */
export function unjoin(session) {
  const freed = new Set(session.selected.filter(id => session.raw(id).join));
  if (!freed.size) return false;
  for (const id of [...freed]) {
    const left = session.joinedWith(id).filter(other => !freed.has(other));
    if (left.length === 1) freed.add(left[0]);
  }
  session.edit([...freed], {join: undefined});
  return true;
}

/** @typedef {"left" | "centre" | "right" | "top" | "middle" | "bottom"} Edge */

/** Line up the selected items. @param {Session} session @param {Edge} edge */
export function align(session, edge) {
  const boxes = boxesOf(session), all = around([...boxes.values()]);
  /** @type {(box: Box) => Point} */ const step = box => {
    switch (edge) {
      case "left": return [all[0] - box[0], 0];
      case "right": return [all[2] - box[2], 0];
      case "centre": return [centre(all)[0] - centre(box)[0], 0];
      case "top": return [0, all[1] - box[1]];
      case "bottom": return [0, all[3] - box[3]];
      default: return [0, centre(all)[1] - centre(box)[1]];
    }
  };
  moveEach(session, new Map([...boxes].map(([id, box]) => [id, step(box)])));
}

/** Leave the same space between the selected items. The outer two stay. @param {Session} session @param {0 | 1} axis */
export function distribute(session, axis) {
  const boxes = [...boxesOf(session)].sort(([, a], [, b]) => centre(a)[axis] - centre(b)[axis]);
  if (boxes.length < 3) return;
  const first = boxes[0][1], last = boxes[boxes.length - 1][1], long = (/** @type {Box} */ box) => box[axis + 2] - box[axis];
  const gap = (last[axis + 2] - first[axis] - boxes.reduce((sum, [, box]) => sum + long(box), 0)) / (boxes.length - 1);
  let place = first[axis];
  moveEach(session, new Map(boxes.map(([id, box]) => {
    const by = place - box[axis];
    place += long(box) + gap;
    return [id, /** @type {Point} */ (axis ? [0, by] : [by, 0])];
  })));
}

/** @param {Session} session @returns {Map<string, Box>} */
const boxesOf = session => new Map(session.selected.flatMap(id => { const info = session.info.get(id); return info ? [[id, info.box]] : []; }));

/** @param {Session} session @param {ReadonlyMap<string, Point>} steps */
function moveEach(session, steps) {
  const {current} = session;
  session.commit({...current, entries: current.entries.map(entry => {
    const by = steps.get(entry.id);
    return by ? {...entry, raw: {...entry.raw, ...movedBy(entry.raw, whole(by))}} : entry;
  })});
}

/** How far a selection may move before it leaves the page. @param {Session} session @param {Box} box @param {Point} by @returns {Point} */
export function heldOnPage(session, box, by) {
  const {width} = session.pane.size, limits = [width, session.height];
  return whole(/** @type {Point} */ (by.map((step, i) => clamp(step, Math.min(0, -box[i]), Math.max(0, limits[i] - box[i + 2])))));
}

/** Move what the arrow keys move: the handle that was used last, the selected items or a rectangle. @param {Session} session @param {Point} step */
export function nudge(session, step) {
  const {region, only, handle, selected} = session;
  if (region) {
    const box = session.regionBox(region), way = box && boxHandles(box, Infinity).find(({name}) => name === handle)?.way;
    if (box) session.setRegion(region, reshaped(session, box, way ?? null, step), `nudge ${handle}`);
    return Boolean(box);
  }
  if (!selected.length) return false;
  const info = only && session.info.get(only), found = only && handlesOf(session, only).find(({name}) => name === handle);
  if (only && info && found) {
    session.edit([only], found.nudge({id: only, raw: session.raw(only), info}, step), `nudge ${handle}`);
    return true;
  }
  const by = heldOnPage(session, around([...boxesOf(session).values()]), step);
  const {current} = session;
  session.commit({...current, entries: current.entries.map(entry => selected.includes(entry.id) ? {...entry, raw: {...entry.raw, ...movedBy(entry.raw, by)}} : entry)}, `${selected.join()} nudge`);
  return true;
}

// ---- One item ----

/** Give an item another voice. Its middle stays where it is, and fields that the new voice doesn't have go. @param {Session} session @param {string} id @param {string} voice */
export function setVoice(session, id, voice) {
  const raw = session.raw(id), before = session.info.get(id);
  if (voice === raw.voice || !before) return;
  /** @type {Record<string, any>} */ const fields = {voice};
  for (const name of Object.keys(raw)) if (session.fields.has(name) && !session.applies(name, voice)) fields[name] = undefined;
  if (raw.lines) fields.lines = remarked(raw.lines, raw.voice, voice);
  // Words in the script have no marks of their own, and "stress" only works where there is a second style.
  if (!markOf(voice)) Object.assign(fields, {stress: undefined, shout: undefined});
  if (session.applies("frame", voice) && !raw.room && !raw.frame) fields.frame = valueOf(session.fields.get("frame")?.options?.[0]);
  // The size was chosen for the other font.
  for (const name of ["size", "lead", "tracking", "bubble"]) fields[name] = undefined;
  const next = changed(raw, fields), {entries} = session.current;
  const snapshot = {...session.current, entries: entries.map(entry => entry.id === id ? {...entry, raw: next} : entry)};
  let at = raw.at;
  try {
    const [after] = session.ask([id], snapshot).items;
    at = whole(add(raw.at, minus(centre(before.box), centre(after.box))));
  } catch { /* It stays where it is, and the panel shows what is wrong. */ }
  session.commit({...snapshot, entries: snapshot.entries.map(entry => entry.id === id ? {...entry, raw: {...next, at}} : entry)});
}

/** Break the words of an item into this many lines, as evenly as possible. @param {Session} session @param {string} id @param {number} lines */
export function setLines(session, id, lines) {
  const raw = session.raw(id), info = session.info.get(id);
  if (!info) return;
  const words = raw.from ? info.scriptWords.length : info.lines.join(" ").split(/\s+/).length;
  const count = clamp(lines, 1, words);
  const breaks = session.engine.evenBreaks({item: raw, script: session.script, lines: count});
  if (raw.from) return session.edit([id], {breaks});
  const broken = rebroken(raw.lines, breaks, raw.voice);
  if (broken) session.edit([id], {lines: broken});
}

/** Take an item's words from another line of the script, or from nowhere. @param {Session} session @param {string} id @param {[number, string, number] | null} place */
export function setPlace(session, id, place) {
  const raw = session.raw(id), info = session.info.get(id), none = Object.fromEntries(WORD_FIELDS.map(name => [name, undefined]));
  if (!info) return;
  if (!place) return session.edit([id], {...none, lines: info.lines});
  // An added item has no link to the script to keep, so only the look of the words stays.
  const next = changed(raw, {...none, from: place, split: raw.split, shout: raw.shout});
  session.edit([id], {...none, from: place, split: raw.split, shout: raw.shout, breaks: session.engine.evenBreaks({item: next, script: session.script, lines: Math.max(info.lines.length, 1)})});
}

/** Turn "split" on or off. It changes how many parts there are to count. @param {Session} session @param {string} id @param {boolean} on */
export function setSplit(session, id, on) {
  const raw = session.raw(id), info = session.info.get(id);
  if (!info || !raw.from) return session.edit([id], {split: on || undefined});
  const next = changed(raw, {split: on || undefined});
  session.edit([id], {split: on || undefined, breaks: session.engine.evenBreaks({item: next, script: session.script, lines: info.lines.length})});
}

/** @param {Session} session @param {string} id */
export function addTail(session, id) {
  const raw = session.raw(id), info = session.info.get(id);
  if (!info) return;
  const tips = tipsOf(raw), body = bodyBox(raw, info), [x] = centre(body);
  if (tips.length && !session.applies("tails", raw.voice)) return;
  // A second tail starts on the side where there is the most room next to the others.
  const spots = /** @type {Point[]} */ ([[x + 40, body[3] + 90], [body[0] - 90, body[3] + 60], [body[2] + 90, body[3] + 60], [x - 40, body[1] - 90]]).map(spot => onPage(session, spot));
  const room = (/** @type {Point} */ spot) => Math.min(...tips.map(tip => Math.hypot(...minus(tip, spot))));
  const tip = tips.length ? spots.reduce((best, spot) => room(spot) > room(best) ? spot : best) : spots[0];
  session.handle = `tip-${tips.length}`;
  session.edit([id], tipFields([...tips, tip]));
}

/** @param {Session} session @param {string} id @param {number} [which] */
export const removeTail = (session, id, which = tipsOf(session.raw(id)).length - 1) => session.edit([id], tipFields(tipsOf(session.raw(id)).filter((_, i) => i !== which)));

/** @param {Session} session */
export function straighten(session) {
  const {only} = session, info = only && session.info.get(only);
  if (!only || !info || !tailKind(session.raw(only), info) || !session.applies("bend", info.voice)) return false;
  session.edit([only], {bend: 0});
  return true;
}

/** Turn an item by some degrees, against the clock. @param {Session} session @param {number} by */
export function turn(session, by) {
  const ids = session.selected.filter(id => session.applies("angle", session.raw(id).voice));
  if (!ids.length) return false;
  const {current} = session;
  session.commit({...current, entries: current.entries.map(entry => ids.includes(entry.id) ? {...entry, raw: {...entry.raw, angle: ((angleOf(session, entry.raw) + by + 540) % 360) - 180}} : entry)}, `${ids.join()} turn`);
  return true;
}

/** Stretch the words between four corners, or lay them flat again. @param {Session} session @param {string} id */
export function toggleQuad(session, id) {
  const raw = session.raw(id), box = session.info.get(id)?.box;
  if (raw.quad) return session.edit([id], {quad: undefined, at: whole([Math.min(...raw.quad.map((/** @type {Point} */ p) => p[0])), Math.min(...raw.quad.map((/** @type {Point} */ p) => p[1]))])});
  if (!box) return;
  const [x0, y0, x1, y1] = box.map(Math.round);
  session.edit([id], {quad: [[x0, y0], [x1, y0], [x1, y1], [x0, y1]]});
}

/** Add a rectangle without drawing it: around an item, or in the middle of the view. @param {Session} session @param {string} field @param {string | null} id @param {Point} [at] */
export function addRegion(session, field, id, at) {
  const own = id !== null && !at ? session.info.get(id)?.box : null, [x, y] = at ?? middleOfView(session), [w, h] = NEW_REGION;
  const box = /** @type {Box} */ ((own ? shifted([own[0], own[1], own[2], own[3]], [0, 0]) : [x - w / 2, y - h / 2, x + w / 2, y + h / 2]).map(Math.round));
  placeRegion(session, field, id, box);
}

/** @param {Session} session @param {string} field @param {string | null} id @param {Box} box */
export function placeRegion(session, field, id, box) {
  /** @type {Region} */ const region = {field, id, index: id === null ? (session.current.page[field] ?? []).length : null};
  session.drawing = null;
  session.pane.suspendPan(false);
  session.setRegion(region, box);
  session.selectRegion(region);
}

const MOST_CORNERS = 300;  // the engine takes 500
const SMALLEST_SHAPE = 6;  // how wide or high a traced shape has to be, in page pixels

/** Turn what was traced into a shape of the selected item. @param {Session} session @returns {boolean} whether it was enough for one */
export function finishTrace(session) {
  const {tracing, trace, drawing} = session, id = drawing?.id;
  if (!tracing || !id) return false;
  /** @type {Point[]} */ let shape = [];
  // About one pixel on the screen, and never so fine that the file gets huge.
  for (let tolerance = Math.min(1 / session.pane.scale, 2); !shape.length || shape.length > MOST_CORNERS; tolerance *= 1.5) {
    shape = simplified(trace, tolerance).map(([x, y]) => whole([clamp(x, 0, session.pane.size.width), clamp(y, 0, session.height)]));
    if (shape.length < 3) return false;
  }
  if (shape[0].join() === shape[shape.length - 1].join()) shape.pop();
  const [xs, ys] = [0, 1].map(i => shape.map(point => point[i]));
  if (shape.length < 3 || Math.max(...xs) - Math.min(...xs) < SMALLEST_SHAPE || Math.max(...ys) - Math.min(...ys) < SMALLEST_SHAPE) return false;
  session.draw(null);
  session.edit([id], {[tracing]: [...(session.raw(id)[tracing] ?? []), shape]});
  return true;
}

/** @param {Session} session @param {string} id @param {number} which */
export function removeShape(session, id, which) {
  const left = session.raw(id).behind.filter((/** @type {any} */ _, /** @type {number} */ i) => i !== which);
  session.shape = null;
  session.edit([id], {behind: left.length ? left : undefined});
}

/** Show or hide the points of a shape. @param {Session} session @param {number | null} which */
export function editShape(session, which) {
  session.shape = which;
  session.handle = "body";
  session.show(false);
}

/** Select the next or previous item. @param {Session} session @param {1 | -1} way */
export function step(session, way) {
  const ids = session.current.entries.map(({id}) => id);
  if (!ids.length) return false;
  const now = session.selected.length ? ids.indexOf(session.selected[way > 0 ? session.selected.length - 1 : 0]) : way > 0 ? -1 : ids.length;
  session.select([ids[(now + way + ids.length) % ids.length]]);
  return true;
}

/** The largest type that leaves the whole margin free in a balloon with a fixed size. Lines keep their relative distance.
 * @param {Session} session @param {string} id @param {{margin?: number}} fields @returns {Record<string, any>} */
export function filled(session, id, fields) {
  // What was there before a drag, because rounding at every step of it would add up.
  const [before] = session.ask([id], session.history.current).items;
  if (!before) return fields;
  const at = (/** @type {number} */ size) => ({...fields, size, lead: Math.round(size * before.lead / before.size)});
  const fits = (/** @type {number} */ size) => session.ask([id], withItems(session.current, new Map([[id, at(size)]]))).items[0].roomy;
  let low = 6, high = 400;
  while (high - low > 1) {
    const middle = (low + high) >> 1;
    if (fits(middle)) low = middle;
    else high = middle;
  }
  return at(low);
}
