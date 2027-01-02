// @ts-check
// The panel beside the pages: verdict, comments on this page, and an outline of the whole review.

/** @import {Comment, Page, Guest, PageReview, Verdict} from "./types.js" */
/** @import {Store} from "./store.js" */

import { describeStatus } from "./data.js";
import { announce, formatDate, h, icon, iconButton, plural, toast } from "./dom.js";
import { blobOf, commentIsStale, copyComment, placedComments, verdictIsStale } from "./store.js";

/** @typedef {{element: HTMLElement, text: HTMLTextAreaElement, update: (comment: Comment, number: number, entry: PageReview, active: boolean) => void}} Card */

/**
 * What the panel asks the viewer to do.
 * @typedef {{
 *   go: (page: Page, comment?: string) => void,
 *   setVerdict: (verdict: Verdict) => void,
 *   select: (id: string | null) => void,
 *   addMark: (id: string) => void,
 *   showOld: (side: "before" | "after", blob: string | null) => void,
 *   openReviews: () => void,
 *   leaveText: () => void
 * }} Actions
 */

export class CommentPanel {
  /** @param {Store} store @param {readonly Page[]} pages @param {readonly Page[]} all  also the pages that this comparison leaves out @param {Actions} actions */
  constructor(store, pages, all, actions) {
    this.store = store;
    this.pages = pages;
    this.names = new Map(all.map((page) => [page.id, page.label]));
    this.actions = actions;
    /** @type {Page} */
    this.page = pages[0];
    /** @type {readonly Guest[]} */
    this.guests = [];
    /** @type {string | null} */
    this.active = null;
    /** @type {string | null} */
    this.adding = null;
    /** @type {string | null} the old picture that is on the stage */
    this.old = null;
    /** @type {Map<string, Card>} */
    this.cards = new Map();
    this.showsAll = false;

    this.title = h("h2");
    this.note = h("p", { class: "page-note" });
    // There are two pairs: one in the panel, and one in the bar that small screens have below the page.
    const pairs = [false, true].map((small) => [this.verdictButton("approved", "Approve", "G", "check", small), this.verdictButton("changes", "Request changes", "X", "changes", small)]);
    this.verdictButtons = pairs.flat();
    this.quickVerdicts = h("div", { class: "verdicts", role: "group", "aria-label": "Review status" }, ...pairs[1]);
    this.stale = h("p", { class: "notice", hidden: true }, "This page has changed since you reviewed it.");
    this.own = h("div", { class: "cards" });
    this.others = h("div", { class: "cards" });
    this.empty = h("p", { class: "empty" }, "No comments yet. Pick a tool on the left and draw on the page, or add a page comment.");
    this.onPage = h(
      "div",
      { class: "panel-body" },
      this.stale,
      this.own,
      this.empty,
      h("button", { type: "button", class: "button wide", title: "Add page comment (M)", onclick: () => this.addPageComment() }, icon("plus"), h("span", null, "Add page comment")),
      this.others,
    );

    this.summary = h("textarea", {
      class: "summary",
      rows: 3,
      placeholder: "Overall comments",
      "aria-label": "Review summary",
      maxlength: 8000,
      oninput: () => store.set({ ...store.review, summary: this.summary.value }, { tag: "summary" }),
    });
    this.outline = h("div", { class: "outline" });
    this.wholeReview = h("div", { class: "panel-body", hidden: true }, h("label", { class: "field" }, h("span", null, "Summary"), this.summary), this.outline);

    this.tabs = [h("button", { type: "button", role: "tab", onclick: () => this.showAll(false) }, "This page"), h("button", { type: "button", role: "tab", onclick: () => this.showAll(true) }, "Whole review")];
    this.element = h(
      "aside",
      { class: "panel", "aria-label": "Comments" },
      h("header", { class: "panel-head" }, this.title, this.note, h("div", { class: "verdicts", role: "group", "aria-label": "Review status" }, ...pairs[0])),
      h("div", { class: "tabs", role: "tablist" }, ...this.tabs),
      this.onPage,
      this.wholeReview,
    );
    this.showAll(false);
  }

  /** @param {Exclude<Verdict, null>} verdict @param {string} label @param {string} key @param {any} name @param {boolean} small */
  verdictButton(verdict, label, key, name, small) {
    return h(
      "button",
      {
        type: "button",
        class: `button verdict-${verdict}`,
        "aria-pressed": "false",
        "aria-label": label,
        dataset: { verdict },
        title: `${label} (${key})`,
        onclick: () => {
          const now = this.store.page(this.page);
          // The same button again takes the verdict back, unless it was about an older version.
          this.actions.setVerdict(now.verdict === verdict && !verdictIsStale(now, this.page) ? null : verdict);
        },
      },
      icon(name),
      small ? null : h("span", null, label),
    );
  }

  /** @param {boolean} all */
  showAll(all) {
    this.showsAll = all;
    this.onPage.hidden = all;
    this.wholeReview.hidden = !all;
    this.tabs[0].setAttribute("aria-selected", String(!all));
    this.tabs[1].setAttribute("aria-selected", String(all));
    this.update();
  }

  /** @param {Page} page */
  setPage(page) {
    this.page = page;
    this.active = null;
    this.adding = null;
    this.old = null;
    this.cards.clear();
    this.own.replaceChildren();
    this.update();
  }

  addPageComment() {
    const side = this.page.after ? "after" : "before";
    const id = this.store.addComment(this.page, { side });
    this.actions.select(id);
    this.focus(id);
  }

  /** Lets the reviewer write in a comment straight away. @param {string} id */
  focus(id) {
    if (this.showsAll) this.showAll(false);
    const card = this.cards.get(id);
    card?.text.focus({ preventScroll: true });
    card?.element.scrollIntoView({ block: "nearest" });
  }

  /** @param {string | null} id @param {boolean} [scroll] */
  setActive(id, scroll = false) {
    this.active = id;
    if (id === null || id !== this.adding) this.adding = null;
    for (const element of this.element.querySelectorAll("[data-comment]")) {
      const on = /** @type {HTMLElement} */ (element).dataset.comment === id;
      element.classList.toggle("active", on);
      if (on && scroll) element.scrollIntoView({ block: "nearest" });
    }
  }

  /** @param {string | null} id */
  setHover(id) {
    for (const element of this.element.querySelectorAll(".card")) element.classList.toggle("hover", /** @type {HTMLElement} */ (element).dataset.comment === id);
  }

  update() {
    const { page, store } = this;
    const entry = store.page(page);
    const stale = verdictIsStale(entry, page);
    this.title.textContent = page.label;
    this.note.textContent = describeStatus(page);
    this.stale.hidden = !stale;
    for (const button of this.verdictButtons) button.setAttribute("aria-pressed", String(entry.verdict === button.dataset.verdict && !stale));

    // Cards stay the same elements, so that writing in one is never interrupted.
    const ids = new Set(entry.comments.map((comment) => comment.id));
    for (const [id, card] of this.cards) {
      if (ids.has(id)) continue;
      card.element.remove();
      this.cards.delete(id);
    }
    entry.comments.forEach((comment, index) => {
      let card = this.cards.get(comment.id);
      if (!card) {
        card = this.makeCard(comment.id);
        this.cards.set(comment.id, card);
      }
      card.update(comment, index + 1, entry, comment.id === this.active);
      if (this.own.children[index] !== card.element) this.own.insertBefore(card.element, this.own.children[index] ?? null);
    });
    this.updateOthers();
    this.empty.hidden = entry.comments.length > 0 || this.others.childElementCount > 0;
    if (this.showsAll) this.updateOutline();
  }

  /** @param {string} id @returns {Card} */
  makeCard(id) {
    const { store, page } = this;
    const number = h("span", { class: "card-number" });
    const about = h("span", { class: "card-about" });
    const text = h("textarea", {
      rows: 1,
      placeholder: "Add a comment",
      maxlength: 8000,
      oninput: () => store.editComment(page, id, (comment) => ({ ...comment, text: text.value }), `text:${id}`),
      onfocus: () => this.active !== id && this.actions.select(id),
      onkeydown: (/** @type {KeyboardEvent} */ event) => {
        if (event.key === "Escape" || (event.key === "Enter" && (event.ctrlKey || event.metaKey))) {
          event.preventDefault();
          event.stopPropagation();
          this.actions.leaveText();
        }
      },
    });
    const old = h("button", { type: "button", class: "link" });
    const notice = h("p", { class: "notice", hidden: true }, h("span", null, "This page has changed since this comment was written. "), old);
    const resolve = iconButton("resolve", "Mark as resolved", () => store.editComment(page, id, ({ resolved, ...comment }) => (resolved ? comment : { ...comment, resolved: true })));
    const add = iconButton("addmark", "Add another mark", () => {
      this.adding = this.adding === id ? null : id;
      this.actions.addMark(id);
      this.update();
    });
    const element = h(
      "article",
      { class: "card", dataset: { comment: id }, onclick: (/** @type {Event} */ event) => !(/** @type {Element} */ (event.target).closest("button, textarea")) && this.actions.select(id) },
      h(
        "header",
        null,
        number,
        about,
        add,
        resolve,
        iconButton("trash", "Delete comment", () => (store.removeComment(page, id), toast("Comment deleted.", { label: "Undo", action: () => store.undo() }))),
      ),
      text,
      notice,
    );
    element.addEventListener("pointerenter", () => element.classList.contains("active") || this.onHover(id));
    element.addEventListener("pointerleave", () => this.onHover(null));
    return {
      element,
      text,
      update: (comment, index, entry, active) => {
        number.textContent = String(index);
        number.className = `card-number ${comment.marks[0]?.colour ?? "none"}`;
        about.textContent = describePlace(placedComments({ ...entry, comments: [comment] }, page)[0], page);
        text.setAttribute("aria-label", `Comment ${index}`);
        if (text.value !== comment.text) text.value = comment.text;
        element.classList.toggle("active", active);
        element.classList.toggle("is-resolved", Boolean(comment.resolved));
        resolve.setAttribute("aria-pressed", String(Boolean(comment.resolved)));
        add.setAttribute("aria-pressed", String(this.adding === id));
        const blob = blobOf(entry, comment);
        notice.hidden = !commentIsStale(entry, comment, page);
        old.hidden = !blob;
        old.textContent = this.old === blob ? "Show current version" : "Show version commented on";
        old.onclick = () => this.toggleOld(comment.side, blob);
      },
    };
  }

  /** @type {(id: string | null) => void} */
  onHover = () => {};

  /** @param {"before" | "after"} side @param {string | null} blob */
  toggleOld(side, blob) {
    this.old = this.old === blob ? null : blob;
    this.actions.showOld(side, this.old);
    this.update();
  }

  updateOthers() {
    const { page, store } = this;
    const sections = this.guests
      .filter((guest) => guest.shown && guest.review.pages[page.id])
      .map((guest) => {
        const entry = guest.review.pages[page.id];
        const verdict = { approved: "Approved", changes: "Changes requested" }[/** @type {string} */ (entry.verdict)];
        return h(
          "section",
          { class: "guest-comments" },
          h("h3", null, h("span", { class: "tag" }, guest.tag), h("span", null, guest.author), h("time", null, formatDate(guest.date))),
          verdict && h("p", { class: `guest-verdict ${entry.verdict}` }, `${verdict}${verdictIsStale(entry, page) ? " (older version)" : ""}`),
          ...entry.comments.map((comment, index) =>
            h(
              "article",
              {
                class: `card guest ${comment.id === this.active ? "active" : ""}`,
                tabindex: 0,
                dataset: { comment: comment.id },
                onclick: () => this.actions.select(comment.id),
                onkeydown: (/** @type {KeyboardEvent} */ event) => event.key === "Enter" && event.target === event.currentTarget && this.actions.select(comment.id),
              },
              h(
                "header",
                null,
                h("span", { class: `card-number ${comment.marks[0]?.colour ?? "none"}` }, `${guest.tag}${index + 1}`),
                h("span", { class: "card-about" }, describePlace(placedComments({ ...entry, comments: [comment] }, page)[0], page), commentIsStale(entry, comment, page) ? ", older version" : ""),
                iconButton("copy", "Copy to my review", () => {
                  store.editPage(page, (own) => ({ ...own, comments: [...own.comments, copyComment(entry, comment, own)] }));
                  announce("Copied to your review.");
                }),
              ),
              h("p", { class: comment.text ? "" : "empty" }, commentText(comment)),
            ),
          ),
          entry.layout && h("p", { class: "empty" }, `${plural(entry.layout.changes.length, "lettering edit")}. Open Edit lettering to view.`),
        );
      });
    this.others.replaceChildren(...sections);
  }

  updateOutline() {
    const { store } = this;
    if (this.summary.value !== store.review.summary) this.summary.value = store.review.summary;
    /** @type {HTMLElement[]} */
    const rows = [];
    for (const page of this.pages) {
      const entry = store.review.pages[page.id];
      if (!entry) continue;
      const stale = verdictIsStale(entry, page);
      const verdict = stale ? "changed since review" : { approved: "approved", changes: "changes requested" }[/** @type {string} */ (entry.verdict)];
      rows.push(
        h(
          "section",
          null,
          h("h3", null, h("button", { type: "button", class: "link", onclick: () => this.actions.go(page) }, page.label), verdict && h("span", { class: `outline-verdict ${stale ? "" : entry.verdict}` }, verdict)),
          h(
            "ul",
            null,
            ...entry.comments.map((comment, index) =>
              h(
                "li",
                { class: comment.resolved ? "is-resolved" : "" },
                h(
                  "button",
                  { type: "button", class: "outline-comment", onclick: () => this.actions.go(page, comment.id) },
                  h("span", { class: `card-number ${comment.marks[0]?.colour ?? "none"}` }, String(index + 1)),
                  h("span", null, commentText(comment)),
                ),
              ),
            ),
            entry.layout && h("li", { class: "empty" }, `Lettering: ${plural(entry.layout.changes.length, "change")}`),
          ),
        ),
      );
    }
    // Pages that a push took away. Their comments still count, so they shouldn't just vanish.
    const known = new Set(this.pages.map((page) => page.id));
    for (const [id, entry] of Object.entries(store.review.pages)) {
      if (known.has(id)) continue;
      rows.push(
        h(
          "section",
          null,
          h("h3", null, this.names.get(id) ?? id, h("span", { class: "outline-verdict" }, "not in this comparison")),
          h("ul", null, ...entry.comments.map((comment) => h("li", null, h("p", null, commentText(comment))))),
        ),
      );
    }
    this.outline.replaceChildren(...(rows.length ? rows : [h("p", { class: "empty" }, "Nothing reviewed yet.")]));
  }
}

/** What a comment says: its text, or what is written on the page. @param {Comment} comment */
function commentText(comment) {
  const written = comment.marks.flatMap((mark) => (mark.type === "text" ? [`“${mark.text}”`] : []));
  return comment.text || written.join(" ") || "(no text)";
}

/** @param {Comment} comment @param {Page} page */
function describePlace(comment, page) {
  const both = page.before && page.after;
  const side = both ? (comment.side === "before" ? "before" : "after") : "";
  const what = comment.marks.length ? (comment.marks.length > 1 ? `${comment.marks.length} marks` : "") : "whole page";
  return [what, side].filter(Boolean).join(", ");
}
