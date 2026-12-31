// @ts-check
// The list of pages: small pictures, what happened to each page, and how far the review is.

/** @import {Page, Guest} from "./types.js" */
/** @import {Source} from "./data.js" */
/** @import {Store} from "./store.js" */

import { STATUS, describeStatus } from "./data.js";
import { h, icon, plural } from "./dom.js";
import { getThumbnail } from "./images.js";
import { verdictIsStale } from "./store.js";

/** @typedef {"all" | "unreviewed" | "commented" | "changed" | "added" | "changes" | "edited"} Filter */

/** @type {[Filter, string][]} */
const FILTERS = [
  ["all", "All pages"],
  ["unreviewed", "Not reviewed"],
  ["changes", "Needs changes"],
  ["commented", "With comments"],
  ["edited", "With lettering edits"],
  ["changed", "Changed pages"],
  ["added", "New pages"],
];

export class PageList {
  /** @param {Source} source @param {Store} store @param {(index: number) => void} go */
  constructor(source, store, go) {
    this.source = source;
    this.store = store;
    this.pages = source.data.pages;
    /** @type {readonly Guest[]} */
    this.guests = [];
    this.current = -1;
    /** @type {Filter} */
    this.filter = "all";

    this.progressText = h("span");
    this.bar = h("progress", { max: this.pages.length, value: 0, "aria-label": "Pages reviewed" });
    this.select = h(
      "select",
      { "aria-label": "Filter pages", onchange: () => this.setFilter(this.select.value) },
      ...FILTERS.map(([value, label]) => h("option", { value }, label)),
    );
    this.none = h("p", { class: "empty", hidden: true }, "No matching pages.");
    this.list = h("div", { class: "page-rows" });
    this.element = h(
      "nav",
      { class: "page-list", "aria-label": "Pages" },
      h("div", { class: "page-list-head" }, h("div", { class: "progress" }, this.progressText, this.bar), this.select),
      this.list,
    );

    const observer = new IntersectionObserver(
      (entries) => {
        for (const { isIntersecting, target } of entries) {
          if (!isIntersecting) continue;
          observer.unobserve(target);
          this.drawThumbnail(/** @type {HTMLCanvasElement} */ (target));
        }
      },
      { root: this.list, rootMargin: "200px" },
    );

    /** @type {{row: HTMLElement, group: HTMLElement, verdict: HTMLElement, count: HTMLElement, edits: HTMLElement, canvas: HTMLCanvasElement}[]} */
    this.rows = [];
    /** @type {HTMLElement | null} */
    let group = null;
    let issue = "";
    this.pages.forEach((page, index) => {
      if (page.issue !== issue || !group) {
        issue = page.issue;
        group = h("section", { "aria-label": page.title }, h("h3", { title: page.title }, page.title));
        this.list.append(group);
      }
      const canvas = h("canvas", { width: 1, height: 1, dataset: { index }, "aria-hidden": "true" });
      const verdict = h("span", { class: "row-verdict" });
      const count = h("span", { class: "row-count" });
      const edits = h("span", { class: "row-edits", hidden: true }, icon("lettering"), h("span", { class: "visually-hidden" }, "Lettering edits"));
      const row = h(
        "button",
        { type: "button", class: "page-row", title: `${page.label}. ${describeStatus(page)}`, onclick: () => go(index) },
        canvas,
        h("span", { class: "row-name" }, h("span", null, shortLabel(page)), h("span", { class: `status status-${page.status}` }, STATUS[page.status])),
        h("span", { class: "row-marks" }, edits, count),
        verdict,
      );
      group?.append(row);
      this.rows.push({ row, group: /** @type {HTMLElement} */ (group), verdict, count, edits, canvas });
    });
    this.list.append(this.none);
    // The page itself comes first; the list can wait until the browser has nothing else to do.
    const observe = () => this.rows.forEach(({ canvas }) => observer.observe(canvas));
    if ("requestIdleCallback" in window) requestIdleCallback(observe, { timeout: 1500 });
    else setTimeout(observe, 400);
    this.update();
  }

  /** @param {HTMLCanvasElement} canvas */
  async drawThumbnail(canvas) {
    const page = this.pages[Number(canvas.dataset.index)];
    const picture = page.after ?? page.before;
    if (!picture) return;
    const bitmap = await getThumbnail(this.source.thumbnail(picture), Math.round(36 * Math.min(devicePixelRatio, 2)));
    if (!bitmap) return;
    canvas.width = bitmap.width;
    canvas.height = bitmap.height;
    canvas.getContext("bitmaprenderer")?.transferFromImageBitmap(bitmap);
  }

  /** @param {number} index */
  isReviewed(index) {
    const page = this.pages[index];
    const entry = this.store.review.pages[page.id];
    return Boolean(entry?.verdict) && !verdictIsStale(entry, page);
  }

  /** @param {number} index */
  countComments(index) {
    const { id } = this.pages[index];
    const own = this.store.review.pages[id]?.comments.filter((comment) => !comment.resolved).length ?? 0;
    return this.guests.reduce((sum, guest) => sum + (guest.shown ? (guest.review.pages[id]?.comments.length ?? 0) : 0), own);
  }

  /** How many lettering edits a page has. @param {number} index */
  countEdits(index) {
    const { id } = this.pages[index];
    return [this.store.review, ...this.guests.filter((guest) => guest.shown).map((guest) => guest.review)].reduce((sum, review) => sum + (review.pages[id]?.layout?.changes.length ?? 0), 0);
  }

  /** @param {number} index */
  fits(index) {
    const page = this.pages[index];
    switch (this.filter) {
      case "unreviewed":
        return !this.isReviewed(index);
      case "commented":
        return this.countComments(index) > 0;
      case "edited":
        return this.countEdits(index) > 0;
      case "changes":
        return this.store.review.pages[page.id]?.verdict === "changes";
      case "changed":
        return page.status === "changed" || page.status === "lettering";
      case "added":
        return page.status === "added";
      default:
        return true;
    }
  }

  /** @param {Filter} filter */
  setFilter(filter) {
    this.filter = filter;
    this.select.value = filter;
    this.update();
  }

  /** @param {number} index */
  setCurrent(index) {
    this.rows[this.current]?.row.removeAttribute("aria-current");
    this.current = index;
    const { row } = this.rows[index];
    row.setAttribute("aria-current", "page");
    row.hidden = false;
    row.scrollIntoView({ block: "nearest" });
    this.update();
  }

  update() {
    let reviewed = 0;
    let wanting = 0;
    let listed = 0;
    /** @type {Set<HTMLElement>} */
    const groups = new Set();
    this.rows.forEach(({ row, group, verdict, count, edits }, index) => {
      const page = this.pages[index];
      const entry = this.store.review.pages[page.id];
      const stale = verdictIsStale(entry, page);
      const state = !entry?.verdict ? "none" : stale ? "stale" : entry.verdict;
      if (state === "approved" || state === "changes") reviewed += 1;
      if (state === "changes") wanting += 1;
      if (verdict.dataset.state !== state) {
        verdict.dataset.state = state;
        const label = { none: "", stale: "Changed since review", approved: "Approved", changes: "Changes requested" }[state];
        verdict.title = label;
        verdict.replaceChildren(...(state === "none" ? [] : [icon(state === "approved" ? "check" : state === "changes" ? "changes" : "undo"), h("span", { class: "visually-hidden" }, label)]));
      }
      const comments = this.countComments(index);
      const text = comments ? String(comments) : "";
      if (count.textContent !== text) {
        count.textContent = text;
        count.title = comments ? plural(comments, "comment") : "";
      }
      const edited = this.countEdits(index);
      edits.hidden = !edited;
      edits.title = plural(edited, "lettering edit");
      // The page being read stays in the list, or it would vanish as soon as it is approved.
      row.hidden = !this.fits(index) && index !== this.current;
      if (!row.hidden) {
        listed += 1;
        groups.add(group);
      }
    });
    for (const { group } of this.rows) group.hidden = !groups.has(group);
    this.none.hidden = listed > 0;
    this.reviewed = reviewed;
    this.bar.value = reviewed;
    this.progressText.textContent = `${reviewed} of ${this.pages.length} reviewed${wanting ? `, ${wanting} ${wanting === 1 ? "needs" : "need"} changes` : ""}`;
  }

  /**
   * The next page in the list, in some direction.
   * @param {number} step 1 or -1
   * @param {(index: number) => boolean} [wanted]
   */
  next(step, wanted = (index) => this.fits(index)) {
    for (let index = this.current + step; index >= 0 && index < this.pages.length; index += step) {
      if (wanted(index)) return index;
    }
    return -1;
  }

  /** The next page without a verdict, starting again from the front if need be. */
  nextUnreviewed() {
    const { length } = this.pages;
    for (let offset = 1; offset < length; offset += 1) {
      const index = (this.current + offset) % length;
      if (!this.isReviewed(index)) return index;
    }
    return -1;
  }
}

/** The list has the issue as a heading already. @param {Page} page */
function shortLabel(page) {
  const [, rest] = page.label.split(/,\s*/, 2);
  return rest ? rest[0].toUpperCase() + rest.slice(1) : page.label;
}
