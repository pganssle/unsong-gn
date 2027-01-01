// @ts-check
// Keeps the reviewer's own review: changes, undo, and saving it in this browser.
//
// A review is never changed in place. Every change makes a new one that shares what stayed the
// same, so undo is a list of old reviews, and "did this page change?" is a comparison.

/** @import {Review, PageReview, Page, ReviewData, Comment, Side} from "./types.js" */

import * as format from "./format.js";

const DELAY = 600;
const UNDO_STEPS = 200;

/** @typedef {{state: "saved" | "waiting" | "failed", reason?: string}} SaveState */

/** @param {ReviewData} data */
export function storageKey(data) {
  const { repository, pull, base, head } = data;
  return `unsong-review:${repository}:${pull ? pull.number : `${base.label}..${head.label}`}`;
}

/** @param {Page} page @returns {PageReview} */
export function emptyPage(page) {
  return { verdict: null, blobs: blobsOf(page), comments: [], layout: null };
}

/** @param {Page} page */
export function blobsOf(page) {
  return { before: page.before?.blob ?? null, after: page.after?.blob ?? null };
}

/** Whether there is anything in it. @param {Review} review */
export function isEmpty(review) {
  return !review.summary.trim() && Object.keys(review.pages).length === 0;
}

/** @param {PageReview} entry @param {Page} page @param {import("./types.js").Verdict} verdict @returns {PageReview} */
function judged(entry, page, verdict) {
  const blobs = blobsOf(page);
  // A verdict is about what is there now, but the comments stay with the pictures they were made on.
  const comments = entry.comments.map((comment) => {
    const blob = blobOf(entry, comment);
    const { blob: _, ...rest } = comment;
    return blob === blobs[comment.side] ? rest : { ...rest, blob };
  });
  return { ...entry, verdict, blobs, comments };
}

/** Whether the verdict was about another picture than the one here now. What that is compared with doesn't matter. @param {PageReview | undefined} entry @param {Page} page */
export function verdictIsStale(entry, page) {
  const now = blobsOf(page);
  return Boolean(entry?.verdict) && (entry?.blobs.after ?? entry?.blobs.before) !== (now.after ?? now.before);
}

/** The picture that a comment is about. @param {PageReview} entry @param {Comment} comment */
export function blobOf(entry, comment) {
  return comment.blob === undefined ? entry.blobs[comment.side] : comment.blob;
}

/** @param {PageReview} entry @param {Comment} comment @param {Page} page */
export function commentIsStale(entry, comment, page) {
  return blobOf(entry, comment) !== blobsOf(page)[sideOf(entry, comment, page)];
}

/** The side that has the picture a comment is about. Next to a newer version, the one that was new then is the old one.
 * @param {PageReview} entry @param {Comment} comment @param {Page} page @returns {Side} */
export function sideOf(entry, comment, page) {
  const now = blobsOf(page);
  const blob = blobOf(entry, comment);
  const other = comment.side === "after" ? "before" : "after";
  return blob && now[comment.side] !== blob && now[other] === blob ? other : comment.side;
}

/** The comments on a page, each on the side where its picture is now. @param {PageReview | undefined} entry @param {Page} page @returns {Comment[]} */
export function placedComments(entry, page) {
  return (entry?.comments ?? []).map((comment) => {
    const side = sideOf(/** @type {PageReview} */ (entry), comment, page);
    return side === comment.side ? comment : { ...comment, side };
  });
}

/**
 * Brings together two reviews that started out the same: what the other tab changed, and what this one did.
 * @param {Review} start @param {Review} mine @param {Review} theirs @returns {Review}
 */
export function merge(start, mine, theirs) {
  /** @type {Review["pages"]} */
  const pages = {};
  for (const id of new Set([...Object.keys(theirs.pages), ...Object.keys(mine.pages)])) {
    const [old, own, other] = [start.pages[id], mine.pages[id], theirs.pages[id]];
    const same = (/** @type {any} */ a, /** @type {any} */ b) => a === b || JSON.stringify(a) === JSON.stringify(b);
    if (same(own, old)) {
      if (other) pages[id] = other;
    } else if (same(other, old) || !other) {
      if (own) pages[id] = own;
    } else if (!own) pages[id] = other;
    else {
      // Both tabs worked on this page. Keep every comment, and this tab's version of the ones that both changed.
      const oldComments = new Map(old?.comments.map((comment) => [comment.id, comment]));
      const ownIds = new Set(own.comments.map((comment) => comment.id));
      const added = other.comments.filter((comment) => !ownIds.has(comment.id) && !oldComments.has(comment.id));
      const otherComments = new Map(other.comments.map((comment) => [comment.id, comment]));
      const kept = own.comments.map((comment) => {
        const theirsNow = otherComments.get(comment.id);
        return theirsNow && same(comment, oldComments.get(comment.id)) ? theirsNow : comment;
      });
      // What this tab didn't touch comes from the other one.
      const layout = same(own.layout, old?.layout ?? null) ? other.layout : own.layout;
      const judged = own.verdict === (old?.verdict ?? null) ? other : own;
      pages[id] = { ...own, verdict: judged.verdict, layout, comments: [...kept, ...added] };
    }
  }
  // Two tabs that both began with an empty review gave it different ids. The one that was saved first counts.
  return { ...mine, id: theirs.id, created: theirs.created, summary: mine.summary === start.summary ? theirs.summary : mine.summary, pages };
}

export class Store {
  /** @param {ReviewData} data */
  constructor(data) {
    this.data = data;
    this.key = storageKey(data);
    /** @type {SaveState} */
    this.saving = { state: "saved" };
    /** @type {Set<(what: "review" | "saving" | "history") => void>} */
    this.listeners = new Set();
    /** @type {{review: Review, page: string | null}[]} */
    this.undos = [];
    /** @type {{review: Review, page: string | null}[]} */
    this.redos = [];
    /** Changes with the same tag in a row, such as typing, are one step. @type {string | null} */
    this.tag = null;
    /** @type {number | undefined} */
    this.timer = undefined;
    /** What is in the storage, as far as this tab knows. @type {string | null} */
    this.stored = null;

    this.review = this.load() ?? this.fresh();
    this.savedReview = this.review;
    window.addEventListener("storage", (event) => {
      if (event.key === this.key && event.newValue !== this.stored) this.adopt(event.newValue);
    });
    // On phones these are the last things that a page hears.
    window.addEventListener("pagehide", () => this.save());
    document.addEventListener("visibilitychange", () => document.visibilityState === "hidden" && this.save());
  }

  /** @returns {Review} */
  fresh() {
    return format.newReview(this.data);
  }

  /** @returns {Review | null} */
  load() {
    try {
      this.stored = localStorage.getItem(this.key);
    } catch {
      this.saving = { state: "failed", reason: "This browser is blocking storage for the site." };
      return null;
    }
    if (!this.stored) return null;
    try {
      return format.validate(JSON.parse(this.stored)).review;
    } catch (error) {
      // Don't let the next save overwrite something that might still be rescued by hand.
      try {
        localStorage.setItem(`${this.key}:unreadable`, this.stored);
      } catch {
        // There is nothing else to try.
      }
      console.warn("The saved review couldn't be read, and was put aside.", error);
      return null;
    }
  }

  /** @param {(what: "review" | "saving" | "history") => void} listener */
  on(listener) {
    this.listeners.add(listener);
  }

  /** @param {"review" | "saving" | "history"} what */
  emit(what) {
    for (const listener of this.listeners) listener(what);
  }

  /**
   * @param {Review} review
   * @param {{page?: string | null, tag?: string | null}} [options]
   */
  set(review, { page = null, tag = null } = {}) {
    if (review === this.review) return;
    if (!tag || tag !== this.tag) {
      this.undos.push({ review: this.review, page });
      if (this.undos.length > UNDO_STEPS) this.undos.shift();
    }
    this.tag = tag;
    this.redos = [];
    this.put(review);
  }

  /** @param {Review} review */
  put(review) {
    const { base, head } = this.data;
    this.review = { ...review, base: base.commit, head: head.commit, updated: new Date().toISOString() };
    this.saveSoon();
    this.emit("review");
  }

  /** @param {Page} page @returns {PageReview} */
  page(page) {
    return this.review.pages[page.id] ?? emptyPage(page);
  }

  /**
   * @param {Page} page
   * @param {(entry: PageReview) => PageReview} change
   * @param {string | null} [tag]
   */
  editPage(page, change, tag = null) {
    const entry = change(this.page(page));
    const pages = { ...this.review.pages, [page.id]: entry };
    if (!entry.verdict && !entry.comments.length && !entry.layout) delete pages[page.id];
    this.set({ ...this.review, pages }, { page: page.id, tag });
  }

  /** @param {Page} page @param {import("./types.js").Verdict} verdict */
  setVerdict(page, verdict) {
    this.editPage(page, (entry) => judged(entry, page, verdict));
  }

  /** Approves several pages in one step, so that it can be undone as one. @param {readonly Page[]} pages */
  approve(pages) {
    const approved = pages.map((page) => [page.id, judged(this.page(page), page, "approved")]);
    if (approved.length) this.set({ ...this.review, pages: { ...this.review.pages, ...Object.fromEntries(approved) } });
  }

  /** @param {Page} page @param {{side: Side, text?: string, marks?: import("./types.js").Mark[]}} content @returns {string} */
  addComment(page, { side, text = "", marks = [] }) {
    const id = newId();
    this.editPage(page, (entry) => {
      const blob = blobsOf(page)[side];
      /** @type {Comment} */
      const comment = { id, side, text, created: new Date().toISOString(), marks };
      if (blob !== entry.blobs[side]) comment.blob = blob;
      return { ...entry, comments: [...entry.comments, comment] };
    });
    return id;
  }

  /** @param {Page} page @param {string} id @param {(comment: Comment) => Comment} change @param {string | null} [tag] */
  editComment(page, id, change, tag = null) {
    this.editPage(page, (entry) => ({ ...entry, comments: entry.comments.map((comment) => (comment.id === id ? change(comment) : comment)) }), tag);
  }

  /** @param {Page} page @param {string} id */
  removeComment(page, id) {
    this.editPage(page, (entry) => ({ ...entry, comments: entry.comments.filter((comment) => comment.id !== id) }));
  }

  // Undo

  /** @returns {string | null | undefined} the page it was on; undefined if there was nothing to undo */
  undo() {
    return this.travel(this.undos, this.redos);
  }

  /** @returns {string | null | undefined} */
  redo() {
    return this.travel(this.redos, this.undos);
  }

  /** @param {Store["undos"]} from @param {Store["undos"]} to */
  travel(from, to) {
    const step = from.pop();
    if (!step) return undefined;
    to.push({ review: this.review, page: step.page });
    this.tag = null;
    this.put(step.review);
    return step.page;
  }

  // Saving

  saveSoon() {
    clearTimeout(this.timer);
    this.timer = window.setTimeout(() => this.save(), DELAY);
    if (this.saving.state !== "failed") this.setSaving({ state: "waiting" });
  }

  /** @param {SaveState} saving */
  setSaving(saving) {
    this.saving = saving;
    this.emit("saving");
  }

  save() {
    clearTimeout(this.timer);
    if (this.review === this.savedReview) return;
    try {
      const now = localStorage.getItem(this.key);
      if (now && now !== this.stored) this.combine(now);
      if (isEmpty(this.review)) {
        localStorage.removeItem(this.key);
        this.stored = null;
      } else {
        const text = JSON.stringify(this.review);
        localStorage.setItem(this.key, text);
        this.stored = text;
      }
      this.savedReview = this.review;
      this.setSaving({ state: "saved" });
    } catch (error) {
      const full = error instanceof DOMException && error.name === "QuotaExceededError";
      this.setSaving({
        state: "failed",
        reason: full ? "Browser storage for this site is full." : "This browser is blocking storage for the site.",
      });
    }
  }

  /** Takes in what another tab saved before this one could. @param {string} text */
  combine(text) {
    try {
      const { review } = format.validate(JSON.parse(text));
      this.review = { ...merge(this.savedReview, this.review, review), updated: this.review.updated };
      this.emit("review");
    } catch {
      // Whatever it is, it isn't a review that could be kept.
    }
  }

  /** Follows a change from another tab. @param {string | null} text */
  adopt(text) {
    if (this.review !== this.savedReview) {
      // Both have changes. The next save brings them together.
      this.saveSoon();
      return;
    }
    try {
      this.review = text ? format.validate(JSON.parse(text)).review : this.fresh();
    } catch {
      return;
    }
    this.stored = text;
    this.savedReview = this.review;
    // The steps back would undo the other tab's work.
    this.undos = [];
    this.redos = [];
    this.emit("review");
  }

  // Starting again

  reset() {
    try {
      localStorage.setItem(`${this.key}:discarded`, JSON.stringify(this.review));
    } catch {
      // Undo still has it until the page closes.
    }
    this.set(this.fresh());
    this.save();
  }

  /** The review that was discarded last. @returns {Review | null} */
  discarded() {
    try {
      const text = localStorage.getItem(`${this.key}:discarded`);
      return text ? format.validate(JSON.parse(text)).review : null;
    } catch {
      return null;
    }
  }

  restore() {
    const review = this.discarded();
    if (!review) return;
    this.set(review);
    try {
      localStorage.removeItem(`${this.key}:discarded`);
    } catch {
      // It stays on offer, which does no harm.
    }
  }

  /**
   * Adds the comments of another review to this one, as copies.
   * @param {Review} other
   * @param {ReadonlyMap<string, Page>} known the pages that are here
   * @returns {number} how many comments were new
   */
  copyFrom(other, known) {
    let count = 0;
    const pages = { ...this.review.pages };
    for (const [id, entry] of Object.entries(other.pages)) {
      const page = known.get(id);
      const own = pages[id] ?? (page ? emptyPage(page) : { ...entry, comments: [], verdict: null, layout: null });
      const comments = entry.comments
        .filter((comment) => !own.comments.some((mine) => mine.text === comment.text && JSON.stringify(mine.marks) === JSON.stringify(comment.marks)))
        .map((comment) => copyComment(entry, comment, own));
      count += comments.length;
      const layout = own.layout ?? entry.layout;
      if (comments.length || layout) pages[id] = { ...own, comments: [...own.comments, ...comments], layout };
    }
    const summary = [this.review.summary, this.review.summary.includes(other.summary) ? "" : other.summary].filter((text) => text.trim()).join("\n\n");
    this.set({ ...this.review, summary, pages });
    return count;
  }
}

/** @param {PageReview} from @param {Comment} comment @param {PageReview} to @returns {Comment} */
export function copyComment(from, comment, to) {
  const { blob: _, ...rest } = comment;
  const blob = blobOf(from, comment);
  return { ...rest, id: newId(), ...(blob === to.blobs[comment.side] ? {} : { blob }) };
}

/** A UUID, also where the page isn't served over HTTPS and so has no randomUUID. */
export function newId() {
  if (crypto.randomUUID) return crypto.randomUUID();
  const bytes = crypto.getRandomValues(new Uint8Array(16));
  bytes[6] = (bytes[6] & 15) | 64;
  bytes[8] = (bytes[8] & 63) | 128;
  const text = [...bytes].map((byte) => byte.toString(16).padStart(2, "0")).join("");
  return [text.slice(0, 8), text.slice(8, 12), text.slice(12, 16), text.slice(16, 20), text.slice(20)].join("-");
}

/** Settings of the viewer itself, such as the comparing mode. They are the same for every pull request. */
export const settings = {
  /** @type {Record<string, any>} */
  values: {},
  load() {
    try {
      this.values = JSON.parse(localStorage.getItem("unsong-review:settings") ?? "{}") ?? {};
    } catch {
      this.values = {};
    }
  },
  /** @param {string} name @param {any} fallback */
  get(name, fallback) {
    return this.values[name] ?? fallback;
  },
  /** @param {string} name @param {any} value */
  set(name, value) {
    this.values[name] = value;
    try {
      localStorage.setItem("unsong-review:settings", JSON.stringify(this.values));
    } catch {
      // It just won't be remembered.
    }
  },
};
