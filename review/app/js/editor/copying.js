// @ts-check
// Splitting an item in two, and copying items or only their style.
/** @import {ItemInfo, Point, RawItem} from "./types.js" */
/** @import {Session} from "./session.js" */
import {add, clamp, whole} from "./geometry.js";
import {bodyBox, movedBy, tipFields, tipsOf} from "./handles.js";
import {changed} from "./model.js";
import {markOf, read, rebroken, wordFields, write} from "./wording.js";

const COPY_STEP = /** @type {Point} */ ([40, 40]);
const SPLIT_GAP = 14;  // between the two parts; letter_page.py warns about items that are closer than its GAP
const TAIL = ["tail", "tails", "tail_from", "tail_width", "tail_behind", "bend"];
/** What "paste style" takes over. The numbers only suit the same font. */
const LOOK = ["style", "fill", "frame", "colour", "thought", "burst", "radio", "sms", "centred", "lowercase", "margin"], TYPE = ["size", "lead", "tracking", "swell"];

/** What was copied. It outlives the editor, so that it can be pasted on another page. @type {{raws: readonly RawItem[]} | null} */
let copied = null;

export const hasCopy = () => copied !== null;

/** What the engine says about an item that isn't on the page. @param {Session} session @param {RawItem} raw */
function measured(session, raw) {
  const {items: [info], problems} = session.ask(["one"], {...session.current, entries: [{id: "one", raw}]});
  const box = bodyBox(raw, info);
  return {info, box, size: /** @type {Point} */ ([box[2] - box[0], box[3] - box[1]]), fits: !problems.some(({text}) => text.includes("don't fit in its bubble"))};
}

/**
 * The "bubble" that gives an item the width and the room around the words that a model has.
 * @param {Session} session @param {RawItem} raw @param {RawItem} model @returns {Point | undefined}
 */
function matchingBubble(session, raw, model) {
  if (!model.bubble) return undefined;
  const natural = measured(session, changed(raw, {bubble: undefined})).size, usual = measured(session, changed(model, {bubble: undefined})).size;
  const width = Math.max(model.bubble[0], natural[0]);
  let height = natural[1] + Math.max(0, model.bubble[1] - usual[1]);
  // A wide balloon with few lines needs more height than its words, because its corners are round.
  for (let i = 0; i < 40 && !measured(session, {...raw, bubble: [width, height]}).fits; i++) height += 5;
  return whole([width, height]);
}

// ---- Splitting ----

/** Where to split without a cursor: at the end of a sentence, or else of a line or a word, as near to the middle as possible. @param {string} text */
function middleOf(text) {
  for (const pattern of [/[.!?…][*_}”"’']*\s/g, /\n/g, /\s/g]) {
    const places = [...text.matchAll(pattern)].map(found => found.index + found[0].length).filter(place => text.slice(place).trim());
    if (places.length) return places.reduce((best, place) => Math.abs(place - text.length / 2) < Math.abs(best - text.length / 2) ? place : best);
  }
  return 0;
}

/** Both halves of some text, each with its own marks for emphasis. @param {string} text @param {number} place @param {string} voice @returns {[string, string]} */
function halves(text, place, voice) {
  const mark = markOf(voice);
  if (!mark) return [text.slice(0, place), text.slice(place)];
  const letters = read(text), at = read(text.slice(0, place)).length;
  let [first, second] = [write(letters.slice(0, at), mark), write(letters.slice(at), mark)];
  // Red letters in scripture are in braces.
  if (first.lastIndexOf("{") > first.lastIndexOf("}")) [first, second] = [`${first.trimEnd()}}`, `{${second.trimStart()}`];
  return [first, second];
}

/** @param {string} text */
const linesOf = text => text.split("\n").map(line => line.trim()).filter(Boolean);

/**
 * Split an item into two that look the same, one below the other.
 * @param {Session} session @param {string} id @param {string} text  its words @param {number} [cursor]  where to split them
 * @returns {string | null} why it can't be done
 */
export function split(session, id, text, cursor = 0) {
  const raw = session.raw(id), info = session.info.get(id);
  if (!info || session.readOnly) return "This item can't be split.";
  let place = cursor;
  // Not inside a word.
  while (place > 0 && place < text.length && !/\s/.test(text[place - 1]) && !/\s/.test(text[place])) place--;
  if (!text.slice(0, place).trim() || !text.slice(place).trim()) place = middleOf(text);
  const parts = halves(text, place, raw.voice);
  if (parts.some(part => !part.trim())) return "Cannot split a single word.";
  const atLineEnd = /\n\s*$/.test(text.slice(0, place)) || /^\s*\n/.test(text.slice(place));

  const wide = measured(session, changed(raw, {bubble: undefined})).size[0];
  /** The lines of a part. A line that was cut in two would be short, so the words are spread again. @param {string} part */
  const spread = part => {
    const lines = linesOf(part), count = lines.join(" ").split(/\s+/).length;
    if (atLineEnd) return lines;
    const item = changed(raw, {from: undefined, breaks: undefined, split: undefined, shout: undefined, stress: undefined, bubble: undefined, lines});
    for (let n = 1; n <= count; n++) {
      const broken = rebroken(lines, session.engine.evenBreaks({item, script: session.script, lines: n}), raw.voice);
      if (broken && measured(session, {...item, lines: broken}).size[0] <= wide + 1) return broken;
    }
    return lines;
  };

  const [one, two] = parts.map(spread);
  // The first part accounts for the line of the script, and the second is extra.
  const said = wordFields(raw, info, one.join("\n"), session.scriptLines), extra = wordFields({voice: raw.voice, at: raw.at, lines: two, stands_for: ""}, info, two.join("\n"), session.scriptLines);
  if (!said.fields || !extra.fields) return said.mistake ?? extra.mistake ?? null;
  const model = changed(raw, {});
  let first = changed(raw, said.fields);
  let second = changed({...raw, ...Object.fromEntries([...TAIL, "cover"].map(name => [name, undefined]))}, {...extra.fields, ...(!session.scriptLines && {stands_for: undefined})});
  first = changed(first, {bubble: matchingBubble(session, first, model)});
  second = changed(second, {bubble: matchingBubble(session, second, model)});

  const top = bodyBox(raw, info)[1], upper = measured(session, first), lower = measured(session, second);
  const height = upper.size[1] + SPLIT_GAP + lower.size[1], start = Math.max(0, Math.min(top, session.height - height));
  first = {...first, ...movedBy(first, whole([0, start - upper.box[1]]))};
  second = {...second, ...movedBy(second, whole([0, start + upper.size[1] + SPLIT_GAP - lower.box[1]]))};
  const added = `added-${session.fresh++}`;
  session.commit({...session.current, entries: session.current.entries.flatMap(entry => entry.id === id ? [{...entry, raw: first}, {id: added, raw: second}] : [entry])});
  session.select([added]);
  return null;
}

// ---- Copying ----

/** The selected items with their words written out, since a copy has no place in the script. @param {Session} session @returns {RawItem[]} */
const taken = session => session.current.entries.filter(({id}) => session.selected.includes(id)).map(({id, raw}) => {
  const {from: _, breaks: _b, split: _s, shout: _h, stress: _t, stands_for: _f, ...rest} = raw;
  return changed(rest, {lines: session.info.get(id)?.lines ?? raw.lines});
});

/** Add items and select them. @param {Session} session @param {readonly RawItem[]} raws @param {Point} by */
function insert(session, raws, by) {
  const {entries} = session.current, {width} = session.pane.size;
  const used = new Set(entries.map(({raw}) => raw.join));
  /** @type {Map<string, string>} */ const joins = new Map();
  // Copies of joined balloons are joined to each other, and not to the ones they were made from.
  for (const {join} of raws) {
    if (!join || joins.has(join) || raws.filter(raw => raw.join === join).length < 2) continue;
    let n = 1;
    while (used.has(`join${n}`)) n++;
    used.add(`join${n}`);
    joins.set(join, `join${n}`);
  }
  const onPage = (/** @type {Point} */ [x, y]) => whole([clamp(x, 0, width), clamp(y, 0, session.height)]);
  const made = raws.map(raw => {
    const tips = tipsOf(raw), moved = {...raw, ...movedBy(raw, by), ...(tips.length && tipFields(tips.map(tip => onPage(add(tip, by)))))};
    return {id: `added-${session.fresh++}`, raw: changed(moved, {stands_for: session.scriptLines ? "" : undefined, join: raw.join && joins.get(raw.join)})};
  });
  session.commit({...session.current, entries: [...entries, ...made]});
  session.select(made.map(({id}) => id));
}

/** @param {Session} session */
export function duplicate(session) {
  if (session.selected.length) insert(session, taken(session), COPY_STEP);
}

/** @param {Session} session */
export function copy(session) {
  if (!session.selected.length) return false;
  // What is in front of it is part of this page.
  copied = {raws: taken(session).map(raw => changed(raw, {behind: undefined}))};
  session.show(false);
  return true;
}

/** @param {Session} session */
export function paste(session) {
  if (!copied || session.readOnly) return false;
  const {raws} = copied, there = new Set(session.current.entries.map(({raw}) => raw.at.join()));
  let steps = 0;
  // In the same place on another page, but next to what is there already.
  while (steps < 20 && raws.some(({at}) => there.has(add(at, [COPY_STEP[0] * steps, COPY_STEP[1] * steps]).join()))) steps++;
  insert(session, raws, [COPY_STEP[0] * steps, COPY_STEP[1] * steps]);
  return true;
}

/** Give the selected items the look, type and width of the first one that was copied. @param {Session} session */
export function pasteStyle(session) {
  const model = copied?.raws[0];
  if (!model || !session.selected.length || session.readOnly) return false;
  const {current} = session;
  session.commit({...current, entries: current.entries.map(entry => {
    const {raw} = entry;
    if (!session.selected.includes(entry.id)) return entry;
    const alike = raw.voice === model.voice;
    const names = [...LOOK, ...(alike ? TYPE : [])].filter(name => session.applies(name, raw.voice) && session.applies(name, model.voice) && !(name === "frame" && (raw.room || model.room)));
    const next = changed(raw, Object.fromEntries(names.map(name => [name, model[name]])));
    if (!alike || raw.quad || raw.room || !session.applies("bubble", raw.voice)) return {...entry, raw: next};
    return {...entry, raw: changed(next, {bubble: matchingBubble(session, next, model)})};
  })});
  return true;
}
