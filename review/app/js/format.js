// @ts-check
// Reads and writes reviews: as Markdown for pull request comments, and as links. It runs in browsers and in
// Node, and depends on nothing. review/format/README.md describes the format, and scripts/review_file.py reads
// the same one in Python.
//
// Anyone can write a pull request comment, so everything that is read here counts as hostile until validate()
// has copied the known fields out of it.

/**
 * @typedef {[number, number]} Point
 * @typedef {[number, number, number, number]} Box
 * @typedef {"red" | "yellow" | "green" | "blue" | "magenta" | "white"} Colour
 * @typedef {{colour: Colour} & ({type: "pin", at: Point}
 *   | {type: "box" | "ellipse", box: Box}
 *   | {type: "arrow" | "line", from: Point, to: Point}
 *   | {type: "pen", points: Point[]}
 *   | {type: "text", at: Point, text: string, size?: Point})} Mark
 * @typedef {{id: string, side: "before" | "after", text: string, created: string, resolved?: boolean, marks: Mark[],
 *   blob?: string | null}} Comment  "blob" is the picture on that side when the comment was written, if it isn't the one in PageReview.blobs
 * @typedef {{index: number, fields: Record<string, any>}
 *   | {index: number, remove: true}
 *   | {insert: Record<string, any>, at: number}
 *   | {layout: Record<string, any>}} Change
 * @typedef {{path: string, base: string, names?: Record<string, string>, changes: Change[]}} LayoutEdit
 * @typedef {{verdict: "approved" | "changes" | null, blobs: {before: string | null, after: string | null},
 *   comments: Comment[], layout: LayoutEdit | null}} PageReview
 * @typedef {{format: "unsong-review/1", id: string, author?: string, created: string, updated: string,
 *   repository: string, pull: number | null, base: string, head: string, summary: string,
 *   pages: Record<string, PageReview>, missing?: number[]}} Review
 *   "missing" is only there when fromMarkdown() didn't find every part of a review.
 *
 * @typedef {{blob: string, path: string, image?: string, width: number, height: number}} Picture
 * @typedef {{id: string, label: string, before: Picture | null, after: Picture | null, [other: string]: any}} Page
 * @typedef {{repository: string, pull: {number: number} | null, base: {commit: string}, head: {commit: string},
 *   pages: Page[], [other: string]: any}} Data  review.json
 */

export const FORMAT = "unsong-review/1";
export const COLOURS = Object.freeze(/** @type {Colour[]} */ (["red", "yellow", "green", "blue", "magenta", "white"]));

/** What a review may hold. review.schema.json and review_file.py have the same numbers. */
export const LIMITS = Object.freeze({
  text: 8000,             // characters in a comment or the summary; one always fits in a GitHub comment
  markText: 500,
  pages: 500,
  comments: 300,          // on a page
  marks: 200,             // in a comment
  points: 5000,           // in a pen stroke
  changes: 500,           // to a layout
  change: 20_000,         // characters of JSON in one change
  coordinate: 10_000,
  input: 4_000_000,       // characters of text to read a review from
  url: 8000,              // characters in a link; some servers and chat programs refuse longer ones
});

const GITHUB_LIMIT = 65_536;
const PART_SIZE = 60_000;     // what a part is planned to fit in
const PIECE_SIZE = 50_000;    // the most that one comment may take in a part; the rest is for the headings
const PEN_POINTS = 1000;      // the most that a stroke keeps when it is written
const PAGE_WIDTH = 2048;
const FENCE_INFO = "json unsong-review";
const LAYOUT_FIELDS = ["panels", "keep_clear", "elsewhere"];
const JOINER = "\u2060";      // invisible, and has no width

// --- Checking ---

/** @param {string} where @param {string} problem @returns {never} */
function fail(where, problem) {
  throw new Error(`This review can't be used: ${where} ${problem}.`);
}

/** @param {any} value @param {string} where @returns {Record<string, any>} */
function object(value, where) {
  if (typeof value !== "object" || value === null || Array.isArray(value)) fail(where, "is not an object");
  return value;
}

/** @param {any} value @param {string} where @param {number} longest @returns {any[]} */
function list(value, where, longest) {
  if (!Array.isArray(value)) fail(where, "is not a list");
  if (value.length > longest) fail(where, `has more than ${longest} entries`);
  return value;
}

/** @template {string} T @param {any} value @param {string} where @param {readonly T[]} options @returns {T} */
function oneOf(value, where, options) {
  if (!options.includes(value)) fail(where, `is not one of ${options.join(", ")}`);
  return value;
}

/** @param {any} value @param {string} where @param {RegExp} pattern @param {string} what @returns {string} */
function matching(value, where, pattern, what) {
  if (typeof value !== "string" || !pattern.test(value)) fail(where, `is not ${what}`);
  return value;
}

/** @param {any} value @param {string} where @param {number} low @param {number} high @returns {number} */
function whole(value, where, low, high) {
  if (!Number.isInteger(value) || value < low || value > high) fail(where, `is not a whole number from ${low} to ${high}`);
  return value;
}

/** Text without the characters that could upset a terminal or turn the text around it backwards.
 * @param {any} value @param {string} where @param {number} longest @returns {string} */
function plainText(value, where, longest) {
  if (typeof value !== "string") fail(where, "is not text");
  // A lone half of a surrogate pair can't be written as UTF-8.
  const text = value.replace(/\r\n?|[\u2028\u2029]/g, "\n").replace(UNSAFE, "").replace(/\p{Surrogate}/gu, "\ufffd");
  if (text.length > longest) fail(where, `is longer than ${longest} characters`);
  return text;
}
const UNSAFE = /[\0-\x08\x0b-\x1f\x7f-\x9f\u202a-\u202e\u2066-\u2069\ufeff]/g;

/** @param {any} value @param {string} where @returns {number} */
function coordinate(value, where) {
  if (typeof value !== "number" || !Number.isFinite(value) || Math.abs(value) > LIMITS.coordinate) fail(where, "is not a usable coordinate");
  return value === 0 ? 0 : value;  // there is no -0 in the page's coordinates
}

/** @param {any} value @param {string} where @returns {Point} */
function point(value, where) {
  if (!Array.isArray(value) || value.length !== 2) fail(where, "is not a position");
  return [coordinate(value[0], where), coordinate(value[1], where)];
}

/** @param {any} value @param {string} where @returns {Box} */
function box(value, where) {
  if (!Array.isArray(value) || value.length !== 4) fail(where, "is not a box");
  const [x0, y0, x1, y1] = value.map(entry => coordinate(entry, where));
  return [Math.min(x0, x1), Math.min(y0, y1), Math.max(x0, x1), Math.max(y0, y1)];
}

/** @param {any} value @param {string} where @returns {string} */
function time(value, where) {
  matching(value, where, /^\d{4}-\d\d-\d\dT\d\d:\d\d(:\d\d(\.\d{1,9})?)?Z$/, "a time in UTC, such as 2026-01-31T12:00:00Z");
  if (Number.isNaN(Date.parse(value))) fail(where, "is not a time");
  return value;
}

/** @param {any} value @param {string} where */
const commit = (value, where) => value === "" ? "" : matching(value, where, /^[0-9a-f]{7,64}$/, "a commit");

/** @param {any} value @param {string} where */
const blob = (value, where) => value === null || value === undefined ? null : matching(value, where, /^[0-9a-f]{7,64}$/, "a git hash or null");

/** @param {string} name */
const pageId = name => name.length <= 100 && /^[A-Za-z0-9][\w-]*(\/[A-Za-z0-9][\w-]*)+$/.test(name);

/** Names such as "constructor" and "__proto__" mean something else on a JavaScript object. @param {string} name */
const fieldName = name => /^[A-Za-z]\w{0,39}$/.test(name) && !(name in Object.prototype);

/** @param {any} value @param {string} where @returns {string} */
function layoutPath(value, where) {
  if (typeof value !== "string" || value.length > 300 || !/^[\p{L}\p{N}_. ()+-]+(\/[\p{L}\p{N}_. ()+-]+)*\.json$/u.test(value)
    || value.split("/").some(part => /^\.+$/.test(part))) fail(where, "is not the path of a layout");
  return value;
}

/** Copy a value from JSON. @param {any} value @param {string} where @param {number} [depth] @returns {any} */
function jsonValue(value, where, depth = 0) {
  if (depth > 6) fail(where, "is nested too deeply");
  if (value === null || typeof value === "boolean") return value;
  if (typeof value === "string") return value.length > LIMITS.change || /\p{Surrogate}/u.test(value) ? fail(where, "is too long or has broken characters") : value;
  if (typeof value === "number") return Number.isFinite(value) && Math.abs(value) <= 1e6 ? value : fail(where, "is not a usable number");
  if (Array.isArray(value)) return list(value, where, 2000).map(entry => jsonValue(entry, where, depth + 1));
  if (typeof value !== "object") fail(where, "is not JSON");
  return fields(value, where, depth);
}

/** @param {any} value @param {string} where @param {number} [depth] @returns {Record<string, any>} */
function fields(value, where, depth = 0) {
  const entries = Object.entries(object(value, where));
  if (entries.length > 60) fail(where, "has too many fields");
  return Object.fromEntries(entries.map(([name, entry]) => {
    if (!fieldName(name)) fail(where, `has a field with an unusable name`);
    return [name, jsonValue(entry, `${where}.${name}`, depth + 1)];
  }));
}

/** Collects the warnings of one validation. */
class Checker {
  constructor() {
    /** @type {string[]} */ this.warnings = [];
  }

  /** @param {string} text */
  warn(text) {
    if (this.warnings.length < 50) this.warnings.push(text);
  }

  /** @param {Record<string, any>} value @param {string} where @param {readonly string[]} known */
  onlyKnown(value, where, known) {
    for (const name of Object.keys(value)) {
      if (!known.includes(name)) this.warn(`${where} has a field that this version doesn't know: ${JSON.stringify(name.slice(0, 40))}`);
    }
  }

  /** @param {any} value @param {string} where @returns {Mark} */
  mark(value, where) {
    const raw = object(value, where);
    const type = oneOf(raw.type, `${where}.type`, ["pin", "box", "ellipse", "arrow", "line", "pen", "text"]);
    if (raw.colour === undefined) this.warn(`${where} has no colour, so it is red`);
    const colour = raw.colour === undefined ? "red" : oneOf(raw.colour, `${where}.colour`, COLOURS);
    /** @param {...string} names */
    const known = (...names) => this.onlyKnown(raw, where, ["type", "colour", ...names]);
    switch (type) {
      case "pin":
        known("at");
        return {type, colour, at: point(raw.at, `${where}.at`)};
      case "box": case "ellipse":
        known("box");
        return {type, colour, box: box(raw.box, `${where}.box`)};
      case "arrow": case "line":
        known("from", "to");
        return {type, colour, from: point(raw.from, `${where}.from`), to: point(raw.to, `${where}.to`)};
      case "pen": {
        known("points");
        const points = list(raw.points, `${where}.points`, LIMITS.points);
        if (!points.length) fail(`${where}.points`, "is empty");
        return {type, colour, points: points.map(entry => point(entry, `${where}.points`))};
      }
      case "text":
        known("at", "text", "size");
        return {type, colour, at: point(raw.at, `${where}.at`), text: plainText(raw.text, `${where}.text`, LIMITS.markText),
          ...(raw.size !== undefined && {size: /** @type {Point} */ (point(raw.size, `${where}.size`).map(length => Math.max(length, 1)))})};
    }
  }

  /** @param {any} value @param {string} where @returns {Comment} */
  comment(value, where) {
    const raw = object(value, where);
    this.onlyKnown(raw, where, ["id", "side", "text", "created", "resolved", "marks", "blob"]);
    if (raw.resolved !== undefined && typeof raw.resolved !== "boolean") fail(`${where}.resolved`, "is neither true nor false");
    return {
      id: matching(raw.id, `${where}.id`, /^[\w-]{1,64}$/, "an id"),
      side: oneOf(raw.side, `${where}.side`, ["before", "after"]),
      text: plainText(raw.text, `${where}.text`, LIMITS.text),
      created: time(raw.created, `${where}.created`),
      ...(raw.resolved === undefined ? {} : {resolved: raw.resolved}),
      marks: list(raw.marks, `${where}.marks`, LIMITS.marks).map((entry, i) => this.mark(entry, `${where}.marks[${i}]`)),
      ...(raw.blob === undefined ? {} : {blob: blob(raw.blob, `${where}.blob`)}),
    };
  }

  /** @param {any} value @param {string} where @returns {Change} */
  change(value, where) {
    const raw = object(value, where);
    /** @type {Change} */ let change;
    if ("layout" in raw) {
      this.onlyKnown(raw, where, ["layout"]);
      change = {layout: fields(raw.layout, `${where}.layout`)};
      for (const name of Object.keys(change.layout)) oneOf(name, `a field in ${where}.layout`, LAYOUT_FIELDS);
    } else if ("insert" in raw) {
      this.onlyKnown(raw, where, ["insert", "at"]);
      change = {insert: fields(raw.insert, `${where}.insert`), at: whole(raw.at, `${where}.at`, 0, 10_000)};
    } else {
      const index = whole(raw.index, `${where}.index`, 0, 10_000);
      if ("remove" in raw) {
        this.onlyKnown(raw, where, ["index", "remove"]);
        if (raw.remove !== true) fail(`${where}.remove`, "is not true");
        change = {index, remove: true};
      } else {
        this.onlyKnown(raw, where, ["index", "fields"]);
        change = {index, fields: fields(raw.fields, `${where}.fields`)};
      }
    }
    if (JSON.stringify(change).length > LIMITS.change) fail(where, `is longer than ${LIMITS.change} characters`);
    return change;
  }

  /** @param {any} value @param {string} where @returns {LayoutEdit | null} */
  layout(value, where) {
    if (value === null || value === undefined) return null;
    const raw = object(value, where);
    this.onlyKnown(raw, where, ["path", "base", "names", "changes"]);
    const path = layoutPath(raw.path, `${where}.path`);
    const base = matching(raw.base, `${where}.base`, /^([0-9a-f]{40}|[0-9a-f]{64})$/, "a complete git hash");
    /** @type {[string, string][]} */ let names = [];
    if (raw.names !== undefined) {
      names = Object.entries(object(raw.names, `${where}.names`)).map(([index, name]) => [
        matching(index, `a number in ${where}.names`, /^\d{1,5}$/, "the number of an item"),
        plainText(name, `${where}.names`, LIMITS.markText),
      ]);
      if (names.length > LIMITS.changes) fail(`${where}.names`, "has too many entries");
    }
    const changes = list(raw.changes, `${where}.changes`, LIMITS.changes).map((entry, i) => this.change(entry, `${where}.changes[${i}]`));
    return changes.length ? {path, base, ...(names.length ? {names: Object.fromEntries(names)} : {}), changes} : null;
  }

  /** @param {any} value @param {string} where @returns {PageReview} */
  page(value, where) {
    const raw = object(value, where);
    this.onlyKnown(raw, where, ["verdict", "blobs", "comments", "layout"]);
    const blobs = object(raw.blobs ?? {}, `${where}.blobs`);
    this.onlyKnown(blobs, `${where}.blobs`, ["before", "after"]);
    const comments = list(raw.comments ?? [], `${where}.comments`, LIMITS.comments).map((entry, i) => this.comment(entry, `${where}.comments[${i}]`));
    if (new Set(comments.map(comment => comment.id)).size < comments.length) fail(`${where}.comments`, "has two comments with the same id");
    return {
      verdict: raw.verdict === null || raw.verdict === undefined ? null : oneOf(raw.verdict, `${where}.verdict`, /** @type {const} */ (["approved", "changes"])),
      blobs: {before: blob(blobs.before, `${where}.blobs.before`), after: blob(blobs.after, `${where}.blobs.after`)},
      comments,
      layout: this.layout(raw.layout, `${where}.layout`),
    };
  }

  /** @param {any} value @returns {Review} */
  review(value) {
    const raw = object(value, "it");
    const version = typeof raw.format === "string" ? /^unsong-review\/(\d{1,6})$/.exec(raw.format) : null;
    if (!version) fail("its format", `is not ${FORMAT}`);
    if (Number(version[1]) > 1) throw new Error(`This review was made with a newer version of the review tool (format ${version[1]}; this version reads format 1). Update the tool or reload the page to read it.`);
    if (raw.format !== FORMAT) fail("its format", `is not ${FORMAT}`);
    this.onlyKnown(raw, "the review", ["format", "id", "author", "created", "updated", "repository", "pull", "base", "head", "summary", "part", "missing", "pages"]);
    const pages = Object.entries(object(raw.pages, "pages"));
    if (pages.length > LIMITS.pages) fail("pages", `has more than ${LIMITS.pages} entries`);
    return {
      format: FORMAT,
      id: matching(raw.id, "id", /^[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}$/i, "a UUID").toLowerCase(),
      ...(raw.author === undefined || raw.author === null ? {} : {author: plainText(raw.author, "author", 100).replace(/\s+/g, " ")}),
      created: time(raw.created, "created"),
      updated: time(raw.updated, "updated"),
      repository: matching(raw.repository, "repository", /^(?!\.+\/)[\w.-]{1,100}\/(?!\.+$)[\w.-]{1,100}$/, "a repository such as owner/name"),
      pull: raw.pull === null || raw.pull === undefined ? null : whole(raw.pull, "pull", 1, 1e9),
      base: commit(raw.base, "base"),
      head: commit(raw.head, "head"),
      summary: plainText(raw.summary ?? "", "summary", LIMITS.text),
      pages: Object.fromEntries(pages.map(([name, page]) => {
        if (!pageId(name)) fail("pages", `has an unusable page id, ${JSON.stringify(name.slice(0, 60))}`);
        return [name, this.page(page, `pages[${JSON.stringify(name)}]`)];
      })),
    };
  }
}

/**
 * Check a review from anywhere, and copy it without the fields that this version doesn't know.
 * Throws an Error with a message for the user if it can't be used.
 * @param {unknown} value @returns {{review: Review, warnings: string[]}}
 */
export function validate(value) {
  const checker = new Checker();
  return {review: checker.review(value), warnings: checker.warnings};
}

/** An empty review of what the viewer shows. @param {Data} data @returns {Review} */
export function newReview(data) {
  const now = new Date().toISOString();
  return {
    format: FORMAT, id: crypto.randomUUID(), created: now, updated: now,
    repository: data.repository, pull: data.pull?.number ?? null, base: data.base.commit, head: data.head.commit,
    summary: "", pages: {},
  };
}

// --- Making a review smaller without changing what it shows ---

/** Leave out the points of a line that are within some distance of the line without them (Douglas-Peucker).
 * @param {readonly Point[]} points @param {number} tolerance @returns {Point[]} */
function simplified(points, tolerance) {
  if (points.length < 3) return [...points];
  const kept = new Set([0, points.length - 1]);
  const stack = [[0, points.length - 1]];
  while (stack.length) {
    const [first, last] = /** @type {[number, number]} */ (stack.pop());
    const [ax, ay] = points[first], [bx, by] = points[last];
    const length = (bx - ax) ** 2 + (by - ay) ** 2;
    let furthest = tolerance, place = -1;
    for (let i = first + 1; i < last; i++) {
      const [x, y] = points[i];
      const along = length ? Math.min(1, Math.max(0, ((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / length)) : 0;
      const distance = Math.hypot(x - ax - along * (bx - ax), y - ay - along * (by - ay));
      if (distance > furthest) { furthest = distance; place = i; }
    }
    if (place < 0) continue;
    kept.add(place);
    stack.push([first, place], [place, last]);
  }
  return points.filter((_, i) => kept.has(i));
}

/** @template {number[]} T @param {T} numbers @returns {T} */
const rounded = numbers => /** @type {T} */ (numbers.map(value => Math.round(value) || 0));

/** A mark in whole pixels. A pen stroke loses the points that make no visible difference. @param {Mark} mark @returns {Mark} */
function compactMark(mark) {
  switch (mark.type) {
    case "box": case "ellipse": return {...mark, box: rounded(mark.box)};
    case "arrow": case "line": return {...mark, from: rounded(mark.from), to: rounded(mark.to)};
    case "pin": return {...mark, at: rounded(mark.at)};
    case "text": return {...mark, at: rounded(mark.at), ...(mark.size && {size: rounded(mark.size)})};
  }
  const points = mark.points.map(rounded).filter((p, i, all) => !i || p[0] !== all[i - 1][0] || p[1] !== all[i - 1][1]);
  let tolerance = 1, result = simplified(points, tolerance);
  while (result.length > PEN_POINTS) result = simplified(points, tolerance *= 1.5);
  return {...mark, points: result};
}

/** The review as it is shared: checked, compact, and without the pages that nothing was said about. @param {Review} review @returns {Review} */
function compact(review) {
  const {review: checked} = validate(review);
  const said = Object.entries(checked.pages).filter(([, page]) => page.verdict || page.comments.length || page.layout);
  return {...checked, pages: Object.fromEntries(said.map(([id, page]) => [id, {
    ...page, comments: page.comments.map(comment => ({...comment, marks: comment.marks.map(compactMark)})),
  }]))};
}

// --- Words ---

/** Make text look the same on GitHub as it was typed: no formatting, and no links to people or issues, which
 * would notify them. @param {string} text @returns {string} */
function literal(text) {
  const maths = text.split("$").length > 2;  // GitHub reads $x$ as a formula, and a backslash doesn't stop it
  return text.split(/(https?:\/\/[^\s<>]*[^\s<>.,;:!?()"'“”‘’])/).map((piece, i) => i % 2 ? `<${piece}>` : piece
    .replace(/[\\`*[<~|]/g, "\\$&")
    .replace(/&(?=#?\w+;)/g, "\\&")
    .replace(/(?<![\p{L}\p{N}])_|_(?![\p{L}\p{N}])/gu, "\\_")
    .replace(/@(?=[\w-])/g, `@${JOINER}`)
    .replace(/#(?=\d)/g, `#${JOINER}`)
    .replace(/\b(GH-)(?=\d)/gi, `$1${JOINER}`)
    .replace(/:(?=[\w+-]+:)/g, `:${JOINER}`)
    .replace(/\$/g, maths ? `${JOINER}$$${JOINER}` : "$$")).join("");
}

const CODE = /(?<![`\\])(`+)(?!`)(.*?[^`])\1(?!`)/g;
const LINKS = /(\]\([^()<>\s]*\)|<https?:[^<>\s]*>|https?:\/\/[^\s<>]*)/;

/** Someone's words as lines of Markdown. Their formatting works, but nothing that would break out of the list they are
 * put in: no HTML, headings, tables or code fences. Names and numbers don't become links to people or issues, which
 * would notify them. @param {string} text @returns {string[]} */
function markdownLines(text) {
  const maths = text.split("$").length > 2;  // GitHub reads $x$ as a formula, and a backslash doesn't stop it
  const lines = text.trim().replace(/\n{3,}/g, "\n\n").split("\n");
  // A backtick without a partner could turn what looks like code here into text, and the other way round.
  const paired = lines.every(line => !line.replace(CODE, "").includes("`"));
  const safe = (/** @type {string} */ piece) => piece.split(LINKS).map((part, i) => i % 2 ? part : part
    .replace(/(\\*)([<|])/g, (_, slashes, letter) => `${slashes}${slashes.length % 2 ? "" : "\\"}${letter}`)
    .replace(/@(?=[\w-])/g, `@${JOINER}`)
    .replace(/#(?=\d)/g, `#${JOINER}`)
    .replace(/\b(GH-)(?=\d)/gi, `$1${JOINER}`)
    .replace(/\$/g, maths ? `${JOINER}$$${JOINER}` : "$$")).join("");
  return lines.map(line => {
    const [, space, rest] = /** @type {RegExpExecArray} */ (/^(\s*)(.*)$/s.exec(line));
    if (!rest) return "";
    let words = "", place = 0;
    if (paired) for (const found of rest.matchAll(CODE)) {
      words += safe(rest.slice(place, found.index)) + found[0];
      place = found.index + found[0].length;
    }
    words += safe(rest.slice(place));
    const listed = /^([-+*]|\d{1,9}[.)])\s/.test(rest);
    const start = words
      .replace(/^(`{3,})(?=[^`]*$)|^(~{3,})/, run => run.replace(/./g, "\\$&"))
      .replace(/^(?=#{1,6}(\s|$)|=+\s*$|-+\s*$|:?-+:?\s*(\\\||$)|\[[^\]]*\]:)/, "\\");
    // Four spaces would make a code block, so indentation is kept with spaces that Markdown doesn't count.
    return (listed ? " " : "\u00a0").repeat(Math.min(space.length, 20)) + start;
  });
}

/** @param {string} text @returns {string} */
const quoted = text => markdownLines(text).map(line => line ? `> ${line}` : ">").join("\n");

/** @param {string} text @param {number} longest */
function shortened(text, longest) {
  const letters = [...text.replace(UNSAFE, "").replace(/\s+/g, " ").trim()];
  return letters.length > longest ? `${letters.slice(0, longest - 1).join("").trimEnd()}…` : letters.join("");
}

/** @param {string} text @param {number} [longest] */
const inline = (text, longest = 60) => literal(shortened(text, longest));

// --- Writing Markdown ---

/** One thing that has to stay together in a part. @typedef {{page: string, comment?: Comment, number?: number, continued?: boolean, change?: Change}} Piece */
/** The outlines of a page's panels in each version, where they are known.
 * @typedef {{before: readonly Box[] | null, after: readonly Box[] | null}} Panels */
/** @typedef {{review: Review, data: Data | null, link: string | null, panels: Readonly<Record<string, Panels>>}} Context */

/** @param {string} text  how much of GitHub's limit it takes, if a browser sends each line break as two characters */
const size = text => text.length + (text.match(/\n/g)?.length ?? 0);

/** JSON that can sit in a fenced block and be pasted: no invisible characters, and no long runs of backticks. @param {unknown} value */
const json = value => JSON.stringify(value)
  .replace(/[\x7f-\x9f\u2028\u2029\u202a-\u202e\u2066-\u2069\ufeff]/g, letter => `\\u${letter.charCodeAt(0).toString(16).padStart(4, "0")}`)
  .replace(/`{10}/g, "`".repeat(9) + "\\u0060");

/** @param {Context} context */
const viewerLink = ({review, link}) => link && `${link}#?review=${review.id}`;

/** The issue of a page and its name there, such as "Issue 2" and "Page 3". @param {Context} context @param {string} id */
function placeOf({data}, id) {
  const label = data?.pages.find(entry => entry.id === id)?.label ?? "";
  const [, issue, page] = /^(.*), (page .*)$/.exec(label) ?? [null, id.split("/")[0], label || id.slice(id.indexOf("/") + 1)];
  const number = /^page[- ]0*(\d+)$/.exec(page)?.[1];
  return {issue: inline(issue, 100), page: number ? `Page ${number}` : inline(page[0].toUpperCase() + page.slice(1), 100), number: number ? Number(number) : null};
}

/** Numbers as people write them: 1–4, 6 and 7. @param {readonly number[]} numbers @returns {string[]} */
function runs(numbers) {
  /** @type {number[][]} */ const found = [];
  for (const n of [...new Set(numbers)].sort((a, b) => a - b)) {
    const last = found.at(-1);
    if (last && last[last.length - 1] === n - 1) last.push(n); else found.push([n]);
  }
  return found.flatMap(run => run.length > 2 ? [`${run[0]}–${run[run.length - 1]}`] : run.map(String));
}

/** @param {readonly string[]} parts */
const listed = parts => parts.length > 1 ? `${parts.slice(0, -1).join(", ")} and ${parts[parts.length - 1]}` : parts.join("");
/** @param {string} noun @param {readonly number[]} numbers */
const counted = (noun, numbers) => numbers.length ? `${noun}${new Set(numbers).size > 1 ? "s" : ""} ${listed(runs(numbers))}` : "";

/** @param {Context} context @param {readonly string[]} ids @param {string} noun  "page" or "Page" */
function pagesNamed(context, ids, noun) {
  const places = ids.map(id => placeOf(context, id)), named = places.filter(({number}) => number === null).map(({page}) => page);
  return listed([counted(noun, places.flatMap(({number}) => number === null ? [] : [number])), ...named].filter(Boolean));
}

/**
 * The outlines of the panels, if they are certain. Some layouts only have those that matter for the lettering, so their
 * numbers only count if there are as many as in the script.
 * @param {string | null | undefined} layout  the text of the file @param {readonly unknown[] | null | undefined} script @returns {readonly Box[] | null}
 */
export function panelsIn(layout, script) {
  try {
    const {panels} = JSON.parse(layout ?? "{}");
    const boxes = Array.isArray(panels) && panels.length > 0 && panels.every(box => Array.isArray(box) && box.length === 4 && box.every(Number.isFinite));
    return boxes && script?.length === panels.length ? panels : null;
  } catch {
    return null;
  }
}

/** Points that are spread over what a mark is about. For an arrow that is the place it points at. @param {Mark} mark @returns {readonly (readonly number[])[]} */
function pointsOf(mark) {
  const steps = [0.1, 0.3, 0.5, 0.7, 0.9];
  switch (mark.type) {
    case "box": case "ellipse": {
      const [x0, y0, x1, y1] = mark.box;
      return steps.flatMap(x => steps.map(y => [x0 + x * (x1 - x0), y0 + y * (y1 - y0)]));
    }
    case "line": return steps.map(share => [0, 1].map(i => mark.from[i] + share * (mark.to[i] - mark.from[i])));
    case "pen": return mark.points;
    case "arrow": return [mark.to];
    default: return [mark.at];
  }
}

/** The numbers of the panels that a comment is about. @param {Context} context @param {string} page @param {Comment} comment @returns {number[]} */
function panelsOf({panels}, page, {side, marks}) {
  const boxes = Object.hasOwn(panels, page) ? panels[page][side] : null;
  if (!boxes) return [];
  // Words are often written next to what they are about.
  const drawn = marks.filter(({type}) => type !== "text"), size = (/** @type {Box} */ [x0, y0, x1, y1]) => (x1 - x0) * (y1 - y0);
  /** @type {Set<number>} */ const found = new Set();
  for (const mark of drawn.length ? drawn : marks) {
    const points = pointsOf(mark), counts = boxes.map(() => 0);
    for (const [x, y] of points) {
      // A panel can be inside another one.
      const at = boxes.flatMap((box, i) => box[0] <= x && x <= box[2] && box[1] <= y && y <= box[3] ? [i] : []).sort((a, b) => size(boxes[a]) - size(boxes[b]))[0];
      if (at !== undefined) counts[at]++;
    }
    counts.forEach((count, i) => {
      // A small panel can be a small part of a large box and still be all inside it.
      const [x0, y0, x1, y1] = boxes[i], [a, b, c, d] = mark.type === "box" || mark.type === "ellipse" ? mark.box : [0, 0, 0, 0];
      const covered = Math.max(0, Math.min(x1, c) - Math.max(x0, a)) * Math.max(0, Math.min(y1, d) - Math.max(y0, b));
      if (count >= points.length / 4 || covered > size(boxes[i]) / 2) found.add(i + 1);
    });
  }
  return [...found];
}

/** The words of a comment as lines of Markdown. @param {Comment} comment */
function wordsOf(comment) {
  const written = comment.marks.flatMap(mark => mark.type === "text" ? [mark.text] : []).join("\n");
  return markdownLines(comment.text.trim() ? comment.text : shortened(written, 1000) || "(no text)");
}

/** What was said about a page, as an item of the list. The marks and resolved comments are only in the data. @param {Context} context @param {string} id @param {readonly Piece[]} pieces @returns {string[]} */
function pageItem(context, id, pieces) {
  const {page} = placeOf(context, id), said = pieces.flatMap(({comment, continued}) => comment && !continued && !comment.resolved ? [comment] : []);
  /** @param {string} indent @param {string} label @param {Comment} comment */
  const item = (indent, label, comment) => {
    const old = comment.side === "before";
    // Further lines line up with the first one, so that they belong to the same item.
    const words = wordsOf(comment).map((line, i) => i && line ? `${indent}  ${line}` : line).join("\n");
    const name = `${label}${old ? `${label ? " " : ""}(old version)` : ""}`;
    return `${indent}- ${name ? `${name}: ` : ""}${words}`;
  };
  const where = (/** @type {Comment} */ comment) => counted("Panel", panelsOf(context, id, comment));
  if (said.length === 1) return [item("", [page, where(said[0])].filter(Boolean).join(", "), said[0])];
  return said.length ? [`- ${page}:`, ...said.map(comment => item("  ", where(comment) || (comment.marks.length ? "" : "Overall"), comment))] : [];
}

/** @param {Context} context @param {readonly Piece[]} pieces @param {number} number @param {number} of @returns {string} */
function writePart(context, pieces, number, of) {
  const {review, data: known} = context, link = viewerLink(context);
  const ids = [...new Set(pieces.map(piece => piece.page))], edited = new Set(pieces.filter(piece => piece.change).map(piece => piece.page));
  // A review has its pages in the order in which they were read.
  const order = new Map(known?.pages.map((page, i) => [page.id, i])), last = order.size;
  const sorted = [...ids].sort((a, b) => (order.get(a) ?? last) - (order.get(b) ?? last) || (a < b ? -1 : 1));
  /** @type {Map<string, string[]>} */ const issues = new Map();
  for (const id of sorted) {
    const {issue} = placeOf(context, id);
    issues.set(issue, [...issues.get(issue) ?? [], id]);
  }
  const several = new Set([...known?.pages.map(({id}) => id) ?? [], ...Object.keys(review.pages)].map(id => placeOf(context, id).issue)).size > 1;
  const sections = [...issues].flatMap(([issue, pages]) => {
    const items = pages.flatMap(id => {
      const here = pieces.filter(piece => piece.page === id), {verdict, comments, layout} = review.pages[id];
      // Otherwise nothing would say that something is wrong with this page.
      if (verdict === "changes" && !comments.length && !layout) return [`- ${placeOf(context, id).page}: Changes requested`];
      return pageItem(context, id, here);
    });
    const lettering = pagesNamed(context, pages.filter(id => edited.has(id)), "page"), approved = pagesNamed(context, pages.filter(id => review.pages[id].verdict === "approved"), "Page");
    if (!items.length && !lettering && !approved) return [];
    return [
      ...(several ? [`### ${issue}`] : []), ...(items.length ? [items.join("\n")] : []),
      ...(lettering ? [`Lettering changes requested on ${lettering}`] : []), ...(approved ? [`Approved: ${approved}`] : []),
    ];
  });
  const commented = pieces.some(({comment}) => comment && !comment.resolved);
  const blocks = [
    `## Comic review${review.author ? ` by ${inline(review.author, 100)}` : ""}${of > 1 ? `, part ${number} of ${of}` : ""}`,
    ...(number === 1 && review.summary.trim() ? [quoted(review.summary)] : []), ...sections,
    ...(link ? [`[See ${commented ? "these comments" : "this review"} in the viewer](${link})`] : []),
  ];
  const {pages: _, missing: __, summary, ...head} = review;
  const start = json({...head, summary: number === 1 ? summary : "", ...(of > 1 ? {part: {number, of}} : {})}).slice(0, -1);
  const body = ids.map(id => pageJson(review, id, pieces.filter(piece => piece.page === id))).join(",\n");
  const data = `${start},"pages":{\n${body}\n}}`;
  const fence = "`".repeat(Math.max(3, ...(data.match(/`+/g) ?? []).map(run => run.length + 1)));
  const about = `Marks are in pixels from the top left corner of a page ${PAGE_WIDTH} px wide.${edited.size ? " To apply the lettering edits, run `python3 scripts/review_file.py apply <URL of this comment>`." : ""}`;
  blocks.push(`<details>\n<summary>Review data (JSON)</summary>\n\n${about}\n\n${fence}${FENCE_INFO}\n${data}\n${fence}\n\n</details>`);
  return `${blocks.join("\n\n")}\n`;
}

/** @param {Review} review @param {string} id @param {readonly Piece[]} pieces */
function pageJson({pages}, id, pieces) {
  const {verdict, blobs, layout} = pages[id];
  const comments = pieces.flatMap(({comment}) => comment ? [json(comment)] : []), changes = pieces.flatMap(({change}) => change ? [json(change)] : []);
  const lines = (/** @type {string[]} */ entries) => entries.length ? `[\n${entries.join(",\n")}\n]` : "[]";
  const edit = layout && changes.length ? `${json({...layout, changes: undefined}).slice(0, -1)},"changes":${lines(changes)}}` : "null";
  return `${json(id)}:{"verdict":${json(verdict)},"blobs":${json(blobs)},"comments":${lines(comments)},"layout":${edit}}`;
}

/** Share a comment with very many marks out over several pieces. fromMarkdown() puts them together by its id.
 * @param {string} page @param {Comment} comment @param {number} number @returns {Piece[]} */
function commentPieces(page, comment, number) {
  /** @type {Piece[]} */ const pieces = [];
  let marks = /** @type {Mark[]} */ ([]);
  const base = size(json({...comment, marks: []})) + size(quoted(comment.text)) + 500;
  let used = base;
  const finish = () => pieces.push({page, number, continued: pieces.length > 0, comment: {...comment, text: pieces.length ? "" : comment.text, marks}});
  for (const mark of comment.marks) {
    const cost = size(json(mark)) + 4;
    if (used + cost > PIECE_SIZE) {
      finish();
      marks = [];
      used = 500;
    }
    marks.push(mark);
    used += cost;
  }
  finish();
  return pieces;
}

/** @param {Context} context @returns {string[]} */
function writeReview(context) {
  const {review} = context;
  /** @type {Piece[][]} */ const parts = [[]];
  const frame = size(writePart({...context, review: {...review, summary: "", pages: {}}}, [], 999, 999)) + 300;
  let used = frame + size(json(review.summary)) + size(quoted(review.summary));
  const next = () => {
    parts.push([]);
    used = frame;
  };
  for (const [id, page] of Object.entries(review.pages)) {
    /** @type {Piece[]} */ const pieces = [
      ...page.comments.flatMap((comment, i) => commentPieces(id, comment, i + 1)),
      ...(page.layout?.changes ?? []).map(change => ({page: id, change})),
    ];
    const heading = 3 * size(Object.values(placeOf(context, id)).join()) + size(pageJson(review, id, [])) + (page.layout ? size(json({...page.layout, changes: []})) : 0) + 100;
    const costs = pieces.map(piece => (piece.comment && !piece.continued ? size(wordsOf(piece.comment).join("\n")) + 4 * wordsOf(piece.comment).length + 80 : 0) + size(json(piece.comment ?? piece.change)) + 12);
    const total = heading + costs.reduce((sum, cost) => sum + cost, 0);
    // A page moves to the next part as a whole if it fits there. Only a page that fits nowhere is divided.
    if (used + total > PART_SIZE && used > frame && (total + frame <= PART_SIZE || used + heading + (costs[0] ?? 0) > PART_SIZE)) next();
    used += heading;
    if (!pieces.length) parts[parts.length - 1].push({page: id});
    pieces.forEach((piece, i) => {
      if (used + costs[i] > PART_SIZE && parts[parts.length - 1].some(entry => entry.page === id)) {
        next();
        used += heading;
      }
      parts[parts.length - 1].push(piece);
      used += costs[i];
    });
  }
  return parts.map((pieces, i) => {
    const text = writePart(context, pieces, i + 1, parts.length);
    if (size(text) > GITHUB_LIMIT) throw new Error("A comment or edit in this review is too long for GitHub. Shorten it, or download the review instead.");
    return text;
  });
}

/**
 * Write reviews as Markdown, with one string for each comment to post. Marks are rounded to whole pixels, and
 * pages without a verdict, comments or edits are left out.
 * @param {Review | readonly Review[]} reviews
 * @param {Data | null} data
 * @param {{link?: string | null, panels?: Readonly<Record<string, Panels>>}} [options]
 *   link: address of the viewer. panels: from panelsIn(), by page id.
 * @returns {string[]}
 */
export function toMarkdown(reviews, data, {link = null, panels = {}} = {}) {
  const viewer = link ? viewerAddress(link) : null;
  return (Array.isArray(reviews) ? reviews : [reviews]).flatMap(review => writeReview({review: compact(review), data, link: viewer, panels}));
}

/** @param {string} link */
function viewerAddress(link) {
  const url = new URL(link);
  if (url.protocol !== "https:" && url.protocol !== "http:") throw new Error("The viewer's address has to start with https://.");
  url.hash = "";
  return url.href.replace(/#$/, "").replace(/[()]/g, letter => letter === "(" ? "%28" : "%29");
}

// --- Reading Markdown ---

/** The contents of the review blocks in some Markdown. Blocks in quotes and in other code blocks don't count.
 * @param {string} text @returns {string[]} */
function blocksIn(text) {
  /** @type {string[]} */ const found = [];
  /** @type {{fence: string, lines: string[] | null} | null} */ let open = null;
  for (const line of text.split(/\r\n|\r|\n/)) {
    if (open) {
      const end = /^ {0,3}(`+|~+)[ \t]*$/.exec(line);
      if (end && end[1][0] === open.fence[0] && end[1].length >= open.fence.length) {
        if (open.lines) found.push(open.lines.join("\n"));
        open = null;
      } else open.lines?.push(line);
      continue;
    }
    const start = /^ {0,3}(`{3,}|~{3,})(.*)$/.exec(line);
    if (start && !(start[1][0] === "`" && start[2].includes("`"))) open = {fence: start[1], lines: start[2].trim() === FENCE_INFO ? [] : null};
  }
  return found;
}

/** @typedef {{review: Review, number: number, of: number}} Part */

/** @param {string} text @returns {Part} */
function readPart(text) {
  /** @type {any} */ let raw;
  try {
    raw = JSON.parse(text);
  } catch {
    throw new Error("This review can't be used: its data is damaged or incomplete.");
  }
  const {review} = validate(raw);
  if (raw.part === undefined) return {review, number: 1, of: 1};
  const of = whole(object(raw.part, "part").of, "part.of", 1, 1000);
  return {review, number: whole(raw.part.number, "part.number", 1, of), of};
}

/** @param {readonly Part[]} parts  of the same version of a review, one for each number @returns {Review} */
function joined(parts) {
  const sorted = [...parts].sort((a, b) => a.number - b.number), [{review: first, of}] = sorted;
  /** @type {Map<string, PageReview>} */ const pages = new Map();
  for (const {review} of sorted) {
    for (const [id, page] of Object.entries(review.pages)) {
      const known = pages.get(id);
      if (!known) {
        pages.set(id, page);
        continue;
      }
      const comments = [...known.comments];
      for (const comment of page.comments) {
        const place = comments.findIndex(other => other.id === comment.id);
        if (place < 0) comments.push(comment);
        else comments[place] = {...comments[place], text: comments[place].text || comment.text, marks: [...comments[place].marks, ...comment.marks]};
      }
      const {layout} = known;
      if (layout && page.layout && (layout.path !== page.layout.path || layout.base !== page.layout.base)) throw new Error("This review can't be used: its parts edit different layouts for the same page.");
      pages.set(id, {...known, comments, layout: layout && page.layout ? {...layout, changes: [...layout.changes, ...page.layout.changes]} : layout ?? page.layout});
    }
  }
  const numbers = new Set(sorted.map(part => part.number));
  const missing = Array.from({length: of}, (_, i) => i + 1).filter(number => !numbers.has(number));
  const {review} = validate({...first, summary: sorted.map(part => part.review.summary).find(Boolean) ?? "", pages: Object.fromEntries(pages)});
  return missing.length ? {...review, missing} : review;
}

/**
 * Find the reviews in pull request comments, or in the text of a saved review. The parts of a review can come in
 * any order. If a review was posted again after more work on it, the newest version counts.
 *
 * A review's id says nothing about who wrote it. When comments come from several people, call this once for the
 * comments of each GitHub user, or one of them could replace another's review.
 * @param {readonly string[]} texts
 * @param {{onProblem?: (message: string) => void}} [options]  hears about reviews that can't be read; they are left out
 * @returns {Review[]}
 */
export function fromMarkdown(texts, {onProblem = () => {}} = {}) {
  /** @type {Map<string, Part[]>} */ const found = new Map();
  /** @param {() => void} action */
  const attempt = action => {
    try {
      action();
    } catch (error) {
      onProblem(error instanceof Error ? error.message : String(error));
    }
  };
  for (const text of texts) {
    if (text.length > LIMITS.input) {
      onProblem("This text is too long to be a review.");
      continue;
    }
    const bare = text.trim();
    for (const block of bare.startsWith("{") ? [bare] : blocksIn(text)) {
      attempt(() => {
        const part = readPart(block);
        found.set(part.review.id, [...found.get(part.review.id) ?? [], part]);
      });
    }
  }
  /** @type {Review[]} */ const reviews = [];
  for (const parts of found.values()) {
    attempt(() => {
      const newest = Math.max(...parts.map(part => Date.parse(part.review.updated)));
      const current = parts.filter(part => Date.parse(part.review.updated) === newest);
      // The same version can have been exported in different ways. The most complete one counts.
      const ways = [...new Set(current.map(part => part.of))].map(of => new Map(current.filter(part => part.of === of).reverse().map(part => [part.number, part])));
      const [best] = ways.sort((a, b) => b.size / [...b.values()][0].of - a.size / [...a.values()][0].of);
      reviews.push(joined([...best.values()]));
    });
  }
  return reviews;
}

// --- Links ---

/** @param {ReadableStream<Uint8Array>} stream @param {number} most @returns {Promise<Uint8Array>} */
async function collect(stream, most) {
  const reader = stream.getReader();
  /** @type {Uint8Array[]} */ const chunks = [];
  let total = 0;
  for (;;) {
    const {done, value} = await reader.read();
    if (done) break;
    total += value.length;
    if (total > most) {
      await reader.cancel().catch(() => {});
      throw new Error("too long");
    }
    chunks.push(value);
  }
  const result = new Uint8Array(total);
  let place = 0;
  for (const chunk of chunks) {
    result.set(chunk, place);
    place += chunk.length;
  }
  return result;
}

/**
 * A link that holds the whole review, or null if the review is too long for one.
 * @param {Review} review @param {string} link  address of the viewer @returns {Promise<string | null>}
 */
export async function toLink(review, link) {
  const bytes = new TextEncoder().encode(JSON.stringify(compact(review)));
  if (bytes.length > LIMITS.input) return null;
  const packed = await collect(new Blob([bytes]).stream().pipeThrough(new CompressionStream("deflate-raw")), Infinity);
  if (packed.length > LIMITS.url) return null;
  const data = btoa(Array.from(packed, byte => String.fromCharCode(byte)).join("")).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
  const url = `${viewerAddress(link)}#?load=${data}`;
  return url.length > LIMITS.url ? null : url;
}

/**
 * The review in a link from toLink(), or null if the link has none. Throws if it is damaged.
 * @param {string} link  the address, or only the part from "#" @returns {Promise<Review | null>}
 */
export async function fromLink(link) {
  const data = /[?&]load=([^&#]*)/.exec(link.slice(link.indexOf("#") + 1))?.[1];
  if (data === undefined) return null;
  /** @type {any} */ let raw;
  try {
    if (data.length > 4 * LIMITS.url || !/^[\w-]+$/.test(data)) throw new Error("not base64url");
    const bytes = Uint8Array.from(atob(data.replace(/-/g, "+").replace(/_/g, "/")), letter => letter.charCodeAt(0));
    // A few bytes can unpack to gigabytes, so the unpacking stops at a limit.
    raw = JSON.parse(new TextDecoder("utf-8", {fatal: true}).decode(await collect(new Blob([bytes]).stream().pipeThrough(new DecompressionStream("deflate-raw")), LIMITS.input)));
  } catch {
    throw new Error("The review in this link is damaged. Perhaps the link was cut off when it was copied.");
  }
  return validate(raw).review;
}
