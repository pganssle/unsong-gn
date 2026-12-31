// @ts-check
// How the words of an item are written in its fields. Nothing here touches the page.
//
// An item's words are either "lines", or a line of the script given by "from", "breaks", "split", "shout" and
// "stress". Changes that keep the script's words keep the link to it. letter_page.py explains the fields.
/** @import {ItemInfo, RawItem} from "./types.js" */
import {same} from "./geometry.js";

/** The usual mark for emphasis in each voice. A null means that its font has no second style.
 * @type {Record<string, string | null>} */
const MARKS = {speech: "*", voiceover: "*", caption: "_", telepathy: "_", verse: "_", scripture: "_", uriel: null, sfx: null, ring: null};
const CAPITALS = ["speech", "voiceover", "sfx"];
const GLUE = "\u2060";  // the engine puts this after a part of a long Name that has no space after it
const SCRIPT_FIELDS = ["from", "breaks", "split", "shout", "stress"];
/** Every field that says what an item's words are. */
export const WORD_FIELDS = ["lines", ...SCRIPT_FIELDS, "stands_for"];

/** @param {string} voice */
export const markOf = voice => MARKS[voice] ?? null;
/** @param {string} c */
const isMark = c => c === "*" || c === "_";
/** @typedef {{c: string, on: boolean}} Letter */

/** Reduce text to what has to match the script, as plain() and joined() do in letter_page.py. @param {string} text */
export const plain = text => text.replace(/([\p{L}\p{N}_]-) (?=[\p{L}\p{N}_])/gu, "$1").replace(/[‘’]/g, "'").replace(/[“”]/g, '"')
  .replace(/…/g, "...").replace(/[–—]/g, "-").replaceAll("--", "-").replace(/[*_{}♪]/g, "").replaceAll(" / ", " ")
  .replace(/\s*\.\.\.\s*/g, "...").replace(/\s+/g, " ").trim().toUpperCase().replace(/\.$/, "");

/** Each character of some text without its marks, and whether it is emphasised. Emphasis ends with its line.
 * @param {string} text @returns {Letter[]} */
export function read(text) {
  /** @type {Letter[]} */ const letters = [];
  let on = false;
  for (const c of text) {
    if (c === "\n") on = false;
    if (isMark(c)) on = !on; else letters.push({c, on});
  }
  return letters;
}

/** Put the marks back, tight around the words. @param {readonly Letter[]} letters @param {string} mark */
export function write(letters, mark) {
  let text = "", on = false, spaces = "";
  for (const {c, on: wanted} of letters) {
    if (/\s/.test(c)) {
      if (c === "\n" && on) { text += mark; on = false; }
      spaces += c;
      if (!on) { text += spaces; spaces = ""; }
      continue;
    }
    if (on && !wanted) { text += mark; on = false; }
    text += spaces;
    spaces = "";
    if (wanted && !on) { text += mark; on = true; }
    text += c;
  }
  return text + (on ? mark : "") + spaces;
}

/** Emphasise the selected words, or stop if they all are. Without a selection, take the word at the cursor.
 * @param {string} text @param {number} start @param {number} end @param {string} voice */
export function emphasise(text, start, end, voice) {
  const mark = markOf(voice), letters = read(text);
  if (!mark) return {text, start, end};
  let [from, to] = [start, end].map(place => [...text.slice(0, place)].filter(c => !isMark(c)).length);
  const inWord = (/** @type {number} */ i) => letters[i] && !/\s/.test(letters[i].c);
  if (from === to) {
    while (inWord(from - 1)) from--;
    while (inWord(to)) to++;
  }
  const chosen = letters.slice(from, to).filter(({c}) => !/\s/.test(c));
  if (!chosen.length) return {text, start, end};
  const on = !chosen.every(c => c.on);
  // The selection still covers the same words, with the marks around them.
  const written = write(letters.map((c, i) => i >= from && i < to ? {...c, on} : c), mark);
  /** @type {number[]} */ const places = [];
  for (let i = 0; i < written.length; i++) if (!isMark(written[i])) for (let k = 0; k < written[i].length; k++) places.push(i);
  places.push(written.length);
  return {text: written, start: places[from], end: places[to - 1] + 1};
}

/** Break the same words into other lines. @param {readonly string[]} lines @param {readonly number[]} breaks  the number of words on each line @param {string} voice */
export function rebroken(lines, breaks, voice) {
  const mark = markOf(voice), letters = mark ? read(lines.join("\n")) : [...lines.join("\n")].map(c => ({c, on: false}));
  /** @type {Letter[][]} */ const words = [[]];
  for (const letter of letters) if (/\s/.test(letter.c)) { if (words.at(-1)?.length) words.push([]); } else words.at(-1)?.push(letter);
  if (!words.at(-1)?.length) words.pop();
  if (breaks.reduce((sum, n) => sum + n, 0) !== words.length) return null;
  let place = 0;
  return breaks.map(n => {
    // A space between two emphasised words belongs to the emphasis, so that it stays one run.
    const line = words.slice(place, place += n).flatMap((word, i, all) => i ? [{c: " ", on: word[0].on && all[i - 1][0].on}, ...word] : word);
    return mark ? write(line, mark) : line.map(({c}) => c).join("");
  });
}

/** How many parts of the script are on each line, if the lines have exactly its words. A part is a word, or a piece of
 * a long Name. @param {readonly string[]} lines @param {readonly string[]} parts @returns {number[] | null} */
function countParts(lines, parts) {
  let place = 0;
  const counts = lines.map(line => {
    let text = "", count = 0;
    while (place < parts.length && text.length < line.length) {
      text += parts[place].endsWith(GLUE) ? parts[place].slice(0, -1) : `${parts[place]} `;
      place++;
      count++;
    }
    return text.trimEnd() === line ? count : 0;
  });
  return place === parts.length && counts.every(Boolean) ? counts : null;
}

/**
 * The fields to change so that an item says this, or a mistake to tell the user about.
 * @param {RawItem} raw @param {ItemInfo} info  what the engine said about the item
 * @param {string} text @param {readonly string[] | null} script  every line of the page's script
 * @returns {{fields: Record<string, any>, mistake?: undefined} | {mistake: string, fields?: undefined}}
 */
export function wordFields(raw, info, text, script) {
  const lines = text.split("\n").map(line => line.trim().replace(/\s+/g, " ")).filter(Boolean);
  if (!lines.length) return {mistake: "Enter some text."};
  const marked = markOf(raw.voice) !== null;
  const odd = marked && lines.find(line => [...line].filter(isMark).length % 2);
  if (odd) return {mistake: `Unmatched * or _ in “${odd}”.`};
  if (lines.some(line => !line.replace(/[*_\s]/g, ""))) return {mistake: "Empty line."};
  const none = Object.fromEntries(WORD_FIELDS.map(field => [field, undefined]));

  if (raw.from && info.scriptWords.length) {
    const capitals = (/** @type {string} */ word) => CAPITALS.includes(raw.voice) ? word.toUpperCase() : word;
    const bare = marked ? lines.map(line => line.replace(/[*_]/g, "")) : lines;
    const breaks = countParts(bare.map(capitals), info.scriptWords.map(capitals));
    /** @type {boolean[][]} */ const emphasis = [[]];
    if (breaks && marked) {
      // Walk through the letters and the parts together, to see which parts are emphasised.
      const letters = read(lines.join("\n")).filter(({c}) => !/\s/.test(c));
      let place = 0;
      emphasis.splice(0, 1, ...info.scriptWords.map(part => { const count = [...part.replace(GLUE, "")].length; return letters.slice(place, place += count).map(({on}) => on); }));
    }
    if (breaks && (!marked || emphasis.every(part => part.every(on => on === part[0])))) {
      const stress = marked ? emphasis.flatMap((part, i) => part[0] ? [i] : []) : [], all = stress.length === info.scriptWords.length;
      // "stress" counts whole words, so it can't be worked out from the parts of a split Name.
      if (!raw.split || !stress.length || all) return {fields: {...none, from: raw.from, breaks, split: raw.split, shout: all || undefined, stress: stress.length && !all ? stress : undefined}};
      if (same(read(info.lines.join("\n")).filter(({c}) => c !== "\n" && c !== " "), read(lines.join("\n")).filter(({c}) => c !== "\n" && c !== " "))) {
        return {fields: {...none, from: raw.from, breaks, split: raw.split, shout: raw.shout, stress: raw.stress}};
      }
    }
  }
  const said = plain(lines.join(" ")), before = raw.stands_for ?? (raw.from ? info.scriptWords.join(" ").replace(/\u2060 ?/g, "") : (raw.lines ?? []).join(" "));
  const departs = script && said !== plain(before) && !script.some(line => plain(line) === said);
  return {fields: {...none, lines, stands_for: departs || (raw.stands_for === "" && !script?.some(line => plain(line) === said)) ? before.replace(/[*_]/g, "") : undefined}};
}

/** Every line of a page's script, as script_lines() reads it. @param {any[] | null | undefined} panels @returns {string[] | null} */
export function scriptLines(panels) {
  if (!Array.isArray(panels)) return null;
  return scriptPlaces(panels).map(({text}) => text);
}

/** Every place in a page's script that an item can take its words from. @param {any[] | null | undefined} panels */
export function scriptPlaces(panels) {
  return (panels ?? []).flatMap(panel => ["dialogue", "captions", "sfx"].flatMap(kind => (panel[kind] ?? []).map((/** @type {any} */ entry, /** @type {number} */ i) => {
    const text = String(typeof entry === "string" ? entry : entry?.text ?? "");
    return {place: [panel.panel, kind, i], text: entry?.type === "telepathy" ? text.trim().replace(/^\[|\]$/g, "") : text};
  })));
}

/** The marks for emphasis that another voice uses. @param {readonly string[]} lines @param {string} from @param {string} to */
export function remarked(lines, from, to) {
  if (markOf(from) === markOf(to) || !markOf(from)) return lines;
  const mark = markOf(to);
  return lines.map(line => mark ? write(read(line), mark) : line.replace(/[*_]/g, ""));
}
