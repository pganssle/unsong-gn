// @ts-check
// Opens the caption editor on a page. It and its engine are a megabyte, so they load when first asked for.

/** @import {Page, LayoutEdit, Guest} from "./types.js" */
/** @import {Source} from "./data.js" */
/** @import {Stage} from "./stage.js" */
/** @import {Store} from "./store.js" */

import { h, plural, toast } from "./dom.js";
import { PAGE_WIDTH } from "./geometry.js";
import { getImage } from "./images.js";

const APP = new URL("../", import.meta.url).href;

/** @type {Promise<{engine: any, mountEditor: (options: object) => any, drawLettering: (options: object) => () => void, blobHash: (text: string, length: number) => string}> | null} */
let loading = null;

function loadTools() {
  // Names in variables, because these files are other people's and the type checker needn't follow them.
  const [engineModule, editorModule] = ["./engine.js", "./editor/index.js"];
  loading ??= Promise.all([import(engineModule).then((module) => module.loadEngine(APP)), import(editorModule)]).then(([engine, editor]) => ({ engine, mountEditor: editor.mountEditor, drawLettering: editor.drawLettering, blobHash: editor.blobHash }));
  // After a failure, the next try starts afresh.
  loading.catch(() => (loading = null));
  return loading;
}

export class Editing {
  /** @param {Source} source @param {Stage} stage @param {Store} store */
  constructor(source, stage, store) {
    this.source = source;
    this.stage = stage;
    this.store = store;
    this.open = false;
    /** @type {any} */
    this.editor = null;
    /** @type {any} */
    this.engine = null;
    /** @type {Page | null} */
    this.page = null;
    /** @type {readonly Guest[]} */
    this.guests = [];
    /** Whose edits are shown; null for one's own. @type {Guest | null} */
    this.guest = null;
    this.turn = 0;
    this.saving = false;
    /** The kind of lettering to add once the editor has loaded. @type {string | null} */
    this.adding = null;
    /** Undo and redo in the editor may have become possible or impossible. @type {() => void} */
    this.onChange = () => {};
    /** The edits that are shown while commenting. @type {{page: Page, layout: LayoutEdit} | null} */
    this.shown = null;
    this.hidden = false;
    /** @type {() => void} */
    this.stopDrawing = () => {};
    /** Says on the page that it shows edits. */
    this.note = h("div", { class: "edits-note", hidden: true, onpointerdown: (/** @type {Event} */ event) => event.stopPropagation() });
    stage.panes[1].element.append(this.note);
    this.head = h("header", { class: "panel-head" });
    this.body = h("div", { class: "editor-panel" });
    this.element = h("aside", { class: "panel panel-editor", "aria-label": "Lettering", hidden: true }, this.head, this.body);
  }

  /** Why a page can't be edited, or "". @param {Page} page */
  whyNot(page) {
    if (this.source.data.engineError) return `The lettering editor failed to build: ${this.source.data.engineError}`;
    if (!page.after) return "This page was removed.";
    if (page.outdated) return "This is an older version. Compare with the latest version to edit its lettering.";
    if (!page.layout?.after || !page.details) return "This page has no layout file, so its lettering can't be edited.";
    return "";
  }

  /** Lets the next click on the page place something. @param {string} voice */
  add(voice) {
    if (this.editor && !this.guest) this.editor.add(voice);
    else {
      this.adding = voice;
      if (this.guest && this.page) this.start(this.page);
    }
  }

  /** The clean art as the stage wants it. @param {Page} page @param {import("./types.js").Details} details */
  artOf(page, { artAfter }) {
    return artAfter ? { url: this.source.preview(artAfter), full: this.source.full(artAfter, "after"), height: (PAGE_WIDTH * artAfter.height) / artAfter.width } : null;
  }

  /** While commenting, shows the page with its lettering edits: one's own, or else those of a review that was opened. @param {Page} page */
  async showEdits(page) {
    const own = this.store.review.pages[page.id]?.layout;
    const guest = own ? null : this.guests.find((each) => each.shown && each.review.pages[page.id]?.layout);
    const layout = own ?? guest?.review.pages[page.id]?.layout;
    if (this.open || !layout || this.whyNot(page)) {
      this.dropEdits();
      return;
    }
    if (this.shown?.page === page && this.shown.layout === layout) return;
    this.dropEdits();
    const shown = (this.shown = { page, layout });
    const whose = `${guest ? `${guest.author}'s` : "your"} ${plural(layout.changes.length, "lettering edit")}`;
    try {
      const [{ engine, drawLettering, blobHash }, details] = await Promise.all([loadTools(), this.source.getDetails(page)]);
      if (this.shown !== shown || !details) return;
      const art = this.artOf(page, details) ?? this.stage.sources.after;
      // Otherwise the old lettering would show under the new for a moment.
      if (art) await getImage(art.url);
      if (this.shown !== shown) return;
      this.stopDrawing = drawLettering({ layer: this.stage.panes[1].lettering, height: this.stage.height, engine, page, details, draft: layout, local: this.source.data.local && { fonts: this.source.resolve(this.source.data.local.fonts) } });
      const old = details.layoutAfter && blobHash(details.layoutAfter, layout.base.length) !== layout.base;
      const update = () => {
        this.stage.setEdited(this.hidden ? null : art);
        this.note.replaceChildren(
          h("span", null, `${this.hidden ? "Hiding" : "Showing"} ${whose}${old ? ", made on an older version" : ""}`),
          h("button", { type: "button", class: "link", onclick: () => { this.hidden = !this.hidden; update(); } }, this.hidden ? "Show edits" : "Hide edits"),
          ...(own ? [h("button", { type: "button", class: "link", onclick: () => this.discard(page) }, "Discard edits")] : []),
        );
      };
      update();
    } catch (error) {
      if (this.shown !== shown) return;
      console.warn(error);
      this.note.replaceChildren(h("span", null, `Couldn't show ${whose}. The edits are still saved.`));
    }
    this.note.hidden = false;
  }

  dropEdits() {
    this.stopDrawing();
    this.stopDrawing = () => {};
    this.shown = null;
    this.note.hidden = true;
    this.stage.panes[1].lettering.replaceChildren();
    this.stage.setEdited(null);
  }

  /** Goes back to the lettering that is in the file now. @param {Page} page */
  discard(page) {
    const { editor, store } = this;
    const { layout } = store.page(page);
    if (this.open && editor) editor.discard();
    else store.editPage(page, (entry) => ({ ...entry, layout: null }));
    const undo = () => {
      store.editPage(page, (entry) => ({ ...entry, layout }));
      if (this.open && this.page === page) this.start(page);
    };
    toast("Lettering edits discarded.", { label: "Undo", action: undo });
  }

  /** @param {Page} page @param {Guest | null} [guest] */
  async start(page, guest = null) {
    this.dropEdits();
    this.stopEditor();
    this.open = true;
    this.page = page;
    this.guest = guest;
    this.element.hidden = false;
    this.turn += 1;
    const { turn } = this;
    this.drawHead();
    const reason = this.whyNot(page);
    if (reason) {
      this.adding = null;
      this.body.replaceChildren(h("p", { class: "empty" }, reason));
      return;
    }
    this.body.replaceChildren(h("p", { class: "empty" }, "Loading lettering editor…"));
    try {
      const [{ engine, mountEditor }, details] = await Promise.all([loadTools(), this.source.getDetails(page)]);
      // Somebody who leafs on doesn't want the editor of the page before.
      if (turn !== this.turn || !details) return;
      this.engine = engine;
      this.details = details;
      const art = this.artOf(page, details);
      if (art) this.stage.setArt(art);
      const panel = h("div", { class: "editor-controls" });
      this.body.replaceChildren(panel);
      const from = guest ? guest.review.pages[page.id] : this.store.review.pages[page.id];
      this.editor = mountEditor({
        pane: this.stage.panes[1],
        panel,
        engine,
        page,
        details,
        draft: from?.layout ?? null,
        readOnly: Boolean(guest),
        local: this.source.data.local && { fonts: this.source.resolve(this.source.data.local.fonts) },
        onChange: (/** @type {LayoutEdit | null} */ layout) => {
          if (guest) return;
          this.store.editPage(page, (entry) => ({ ...entry, layout }), `layout:${page.id}`);
          this.drawHead();
          this.onChange();
        },
      });
      if (this.adding && !guest) this.editor.add(this.adding);
      this.adding = null;
      this.onChange();
    } catch (error) {
      if (turn !== this.turn) return;
      console.warn(error);
      this.body.replaceChildren(
        h("p", { class: "notice" }, `The lettering editor failed to load: ${error instanceof Error ? error.message : error}`),
        h("button", { type: "button", class: "button", onclick: () => this.start(page, guest) }, "Try again"),
      );
    }
  }

  stopEditor() {
    this.turn += 1;
    this.editor?.destroy();
    this.editor = null;
    this.stage.suspended = false;
    this.stage.panes[1].svg.replaceChildren();
    this.stage.setArt(null);
  }

  stop() {
    this.stopEditor();
    this.adding = null;
    this.open = false;
    this.element.hidden = true;
    this.body.replaceChildren();
    this.onChange();
  }

  drawHead() {
    const { page, store } = this;
    if (!page) return;
    const layout = store.review.pages[page.id]?.layout;
    const others = this.guests.filter((guest) => guest.review.pages[page.id]?.layout);
    const whose = h("select", { "aria-label": "Whose edits to show", onchange: () => this.start(page, others[Number(whose.value)] ?? null) }, h("option", { value: -1 }, "My edits"), ...others.map((guest, index) => h("option", { value: index }, `${guest.author}'s edits (read-only)`)));
    whose.value = String(this.guest ? others.indexOf(this.guest) : -1);
    const canSave = this.source.data.local?.save && layout && !this.guest;
    this.head.replaceChildren(
      h("h2", null, page.label),
      h("p", { class: "page-note" }, layout ? `${plural(layout.changes.length, "lettering edit")}, saved with your review` : "Edits are saved with your review"),
      ...(layout && !this.guest ? [h("button", { type: "button", class: "button", title: "Revert to the lettering in the file", onclick: () => this.discard(page) }, "Discard edits")] : []),
      ...(others.length ? [whose] : []),
      ...(canSave
        ? [
            h(
              "div",
              { class: "verdicts" },
              h("button", { type: "button", class: "button", disabled: this.saving, title: "Write the layout file", onclick: () => this.saveFile(false) }, "Save layout"),
              h("button", { type: "button", class: "button", disabled: this.saving, title: "Write the layout file and re-render the finished page", onclick: () => this.saveFile(true) }, "Save and render"),
            ),
          ]
        : []),
    );
  }

  /** Writes the edits into the working tree, by way of the local server. @param {boolean} render */
  async saveFile(render) {
    const { page, engine, details, store } = this;
    const url = this.source.data.local?.save;
    const layout = page && store.review.pages[page.id]?.layout;
    if (!url || !layout || !page || !details?.layoutAfter || this.saving) return;
    this.saving = true;
    this.drawHead();
    try {
      const text = engine.applyChanges(details.layoutAfter, layout.changes);
      const response = await fetch(this.source.resolve(url), {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ path: layout.path, base: layout.base, text, render }),
      });
      const answer = await response.json();
      if (!response.ok || answer.error) throw new Error(answer.error ?? response.statusText);
      // The edits are in the file now. Everything about the page may be different, so it loads again.
      store.editPage(page, (entry) => ({ ...entry, layout: null }));
      store.save();
      sessionStorage.setItem("unsong-review:after-reload", JSON.stringify({ edit: true, messages: answer.messages ?? [] }));
      location.reload();
    } catch (error) {
      toast(`Couldn't save the layout: ${error instanceof Error ? error.message : error}`);
    } finally {
      this.saving = false;
      this.drawHead();
    }
  }
}
