// @ts-check
// Puts the parts together: the bars, the panels, the keyboard, and what page is open.

/** @import {Side, Guest, Review} from "./types.js" */
/** @import {Mode, Fit} from "./stage.js" */
/** @import {Tool} from "./markup.js" */

import { CommentPanel } from "./comments.js";
import { loadSource } from "./data.js";
import { compare } from "./differ.js";
import { announce, confirmDialog, h, icon, iconButton, openDialog, plural, s, toast } from "./dom.js";
import { Editing } from "./editing.js";
import { fromLink, fromMarkdown } from "./format.js";
import { PAGE_WIDTH, bounds } from "./geometry.js";
import { getImage } from "./images.js";
import { COLOURS, Markup } from "./markup.js";
import { PageList } from "./pagelist.js";
import { Stage } from "./stage.js";
import { Store, isEmpty, placedComments, settings } from "./store.js";

/** @type {[Mode, string, string, any][]} */
const MODES = [
  ["single", "Single page", "1", "single"],
  ["side", "Side by side", "2", "side"],
  ["swipe", "Swipe", "3", "swipe"],
  ["overlay", "Overlay", "4", "overlay"],
  ["difference", "Differences", "5", "difference"],
];

/** @type {[Tool, string, string][]} */
const TOOLS = [
  ["select", "Select", "V"],
  ["pin", "Pin", "C"],
  ["box", "Box", "B"],
  ["ellipse", "Ellipse", "O"],
  ["arrow", "Arrow", "A"],
  ["line", "Line", "L"],
  ["pen", "Pen", "D"],
  ["text", "Text", "T"],
];

const SHORTCUTS = [
  ["Pages", [["J / K", "Next, previous page"], ["U", "Next unreviewed page"], ["G", "Approve and go to next"], ["X", "Request changes and go to next"], ["Shift+G / X", "Approve or request changes without advancing"], ["Ctrl+click", "Select pages in the list"], ["Shift+click", "Select a range of pages"]]],
  ["Comparing", [["1", "Single page; press again to flip, hold to peek"], ["2 3 4 5", "Side by side, swipe, overlay, differences"], ["N / Shift+N", "Next, previous change"], ["R", "Outline changes"], ["+ / -", "Zoom"], ["0 / 9 / 8", "Fit page, fit width, actual size"], ["Space, or middle button", "Pan"]]],
  ["Marks", [["V C B O", "Select, pin, box, ellipse"], ["A L D T", "Arrow, line, pen, text"], ["Enter", "Edit comment, or place a mark at the center"], ["Arrow keys", "Move mark or pan (Shift: faster, Alt: resize)"], ["Shift while drawing", "Square, circle or 15° steps"], ["Shift+click with Pin", "Add to the selected comment"], ["Delete", "Delete mark"], ["Ctrl+Z / Ctrl+Shift+Z", "Undo, redo"]]],
  ["Comments", [["M", "Comment on the whole page"], ["] / [", "Next, previous comment"], ["Esc or Ctrl+Enter", "Finish editing"], ["H", "Show or hide marks"]]],
  ["Other", [["E", "Edit lettering"], ["P", "Page list"], ["\\", "Comments panel"], ["S", "Share review"], ["?", "Keyboard shortcuts"]]],
];

class App {
  // Parts of the page, which build() makes.
  /** @type {Map<Mode, HTMLButtonElement>} */
  modeButtons = /** @type {any} */ (undefined);
  /** @type {Map<Tool, HTMLButtonElement>} */
  toolButtons = /** @type {any} */ (undefined);
  /** @type {Map<string, HTMLButtonElement>} */
  colourButtons = /** @type {any} */ (undefined);
  /** @type {HTMLElement} */
  root = /** @type {any} */ (undefined);
  /** @type {Record<Side, HTMLButtonElement>} */
  sideButtons = /** @type {any} */ (undefined);
  /** @type {HTMLElement[]} */
  ghosts = /** @type {any} */ (undefined);
  /** @type {any} */
  blend;
  /** @type {any} */
  colourButton;
  /** @type {any} */
  editButton;
  /** @type {any} */
  listButton;
  /** @type {any} */
  main;
  /** @type {any} */
  menuEdit;
  /** @type {any} */
  pageBar;
  /** @type {any} */
  pageName;
  /** @type {any} */
  panelButton;
  /** @type {any} */
  readerLink;
  /** @type {{undo: HTMLButtonElement, redo: HTMLButtonElement}[]} */
  historyButtons = [];
  /** @type {any} */
  regionButton;
  /** @type {any} */
  regionText;
  /** @type {any} */
  regionTools;
  /** @type {any} */
  restoreButton;
  /** @type {any} */
  reviewCount;
  /** @type {any} */
  saved;
  /** @type {any} */
  sensitivity;
  /** @type {any} */
  stageBox;
  /** @type {any} */
  strip;
  /** @type {any} */
  threshold;
  /** @type {any} */
  tools;
  /** @type {any} */
  commentButton;
  /** @type {any} */
  zoomButton;

  /** @param {import("./data.js").Source} source @param {Store} store */
  constructor(source, store) {
    this.source = source;
    this.data = source.data;
    this.pages = source.data.pages;
    this.known = new Map(this.pages.map((page) => [page.id, page]));
    this.store = store;
    /** Whether this compares versions of the pull request and not all of it. */
    this.partial = source.whole !== source;
    this.stage = new Stage();
    this.stage.wheel = settings.get("wheel", "auto");
    this.markup = new Markup(this.stage, this.store);
    this.list = new PageList(source, this.store, (index) => (this.go(index), this.closeDrawers()));
    this.editing = new Editing(source, this.stage, this.store);
    this.panel = new CommentPanel(this.store, this.pages, source.whole.data.pages, {
      go: (page, comment) => {
        this.go(this.pages.indexOf(page));
        if (comment) this.selectComment(comment);
        if (this.narrow.matches && !comment) this.closeDrawers();
      },
      setVerdict: (verdict) => this.setVerdict(verdict, false),
      select: (id) => this.selectComment(id),
      addMark: (id) => this.addMark(id),
      showOld: (side, blob) => this.showOld(side, blob),
      openReviews: () => this.openReviews(),
      leaveText: () => this.focusStage(),
    });
    /** @type {Guest[]} */
    this.guests = [];
    this.index = -1;
    this.narrow = matchMedia("(max-width: 899px)");
    this.phone = matchMedia("(max-width: 699px)");
    /** @type {{regions: import("./types.js").Box[], share: number} | null} */
    this.differences = null;
    this.region = -1;
    this.showRegions = settings.get("regions", false);
    this.threshold = settings.get("threshold", 32);
    /** Parts of the address that belong to a loaded review. They stay when the page changes. */
    this.parameters = "";
    this.build();
    this.connect();
  }

  get page() {
    return this.pages[this.index];
  }

  // Building

  build() {
    const { data, stage } = this;
    this.modeButtons = new Map(MODES.map(([mode, label, key, name]) => [mode, h("button", { type: "button", title: `${label} (${key})`, "aria-label": label, onclick: () => this.setMode(mode) }, icon(name), h("span", null, label))]));
    this.zoomButton = h("button", { type: "button", class: "button zoom-value", popovertarget: "zoom-menu", title: "Zoom" });
    this.saved = h("span", { class: "saved", role: "status" });
    this.reviewCount = h("span", { class: "count" });
    const activity = (/** @type {any} */ name, /** @type {string} */ label, /** @type {boolean} */ edits) => h("button", { type: "button", title: `${label} (E)`, "aria-label": label, "aria-pressed": String(!edits), onclick: () => this.editing.open !== edits && this.toggleEditor() }, icon(name), h("span", null, label));
    this.commentButton = activity("comments", "Comment", false);
    this.editButton = activity("lettering", "Edit lettering", true);
    // Small screens have no room for these at the top, so there the pair in the toolbar shows instead.
    this.historyButtons = [0, 1].map(() => ({
      undo: iconButton("undo", "Undo", () => this.undo(), { key: "Ctrl+Z", text: true }),
      redo: iconButton("redo", "Redo", () => this.redo(), { key: "Ctrl+Shift+Z", text: true }),
    }));
    this.listButton = iconButton("pages", "Page list", () => this.toggleDrawer("list"), { key: "P" });
    this.panelButton = iconButton("comments", "Comments", () => this.toggleDrawer("panel"), { key: "\\" });

    const titleText = data.pull ? data.pull.title : `${data.base.label} → ${data.head.label}`;
    const title = data.pull
      ? h("a", { class: "title", href: data.pull.url, target: "_blank", rel: "noopener", title: titleText }, h("span", { class: "pull-number" }, `#${data.pull.number}`), h("span", null, titleText))
      : h("span", { class: "title", title: titleText }, h("span", null, titleText));

    const topbar = h(
      "header",
      { class: "topbar" },
      this.listButton,
      title,
      (data.local || data.pull) && h("button", { type: "button", class: "button compare", title: "Choose versions to compare", onclick: () => this.pickVersions() }, this.partial ? "Comparing versions…" : "Compare…"),
      h("div", { class: "segments modes", role: "group", "aria-label": "Comparison view" }, ...this.modeButtons.values()),
      h("div", { class: "zoom" }, iconButton("minus", "Zoom out", () => this.zoomBy(1 / 1.25), { key: "-" }), this.zoomButton, iconButton("plus", "Zoom in", () => this.zoomBy(1.25), { key: "+" })),
      h("div", { class: "history", role: "group", "aria-label": "History" }, this.historyButtons[0].undo, this.historyButtons[0].redo),
      h("span", { class: "spacer" }),
      this.saved,
      h("div", { class: "segments activity wide-only", role: "group", "aria-label": "Mode" }, this.commentButton, this.editButton),
      iconButton("plus", "Add caption", () => this.addLettering(), { text: true, class: "wide-only" }),
      h("button", { type: "button", class: "button wide-only", title: "Reviews posted by others", "aria-label": "Reviews", onclick: () => this.openReviews() }, icon("people"), h("span", null, "Reviews"), this.reviewCount),
      h("button", { type: "button", class: "button button-main", title: "Share review (S)", "aria-label": "Share review", onclick: () => this.share() }, icon("share"), h("span", null, "Share")),
      h("button", { type: "button", class: "button button-icon", "aria-label": "More", title: "More", popovertarget: "more-menu" }, icon("more")),
      this.panelButton,
    );

    this.toolButtons = new Map(TOOLS.map(([tool, label, key]) => {
      const button = iconButton(/** @type {any} */ (tool), label, () => this.useTool(tool), { key });
      return [tool, button];
    }));
    this.colourButtons = new Map(COLOURS.map((colour) => [colour, h("button", { type: "button", role: "menuitemradio", class: `swatch ${colour}`, title: colour[0].toUpperCase() + colour.slice(1), "aria-label": colour, onclick: () => (this.markup.setColour(colour), settings.set("colour", colour), document.getElementById("colour-menu")?.hidePopover()) })]));
    this.colourButton = h("button", { type: "button", class: "button button-icon colour-button", popovertarget: "colour-menu", title: "Mark color", "aria-label": "Mark color" }, h("span", { class: "swatch" }));
    this.tools = h("div", { class: "tools", role: "toolbar", "aria-label": "Marks", "aria-orientation": "vertical" }, h("div", { class: "tool-group" }, ...this.toolButtons.values()), this.colourButton, h("div", { class: "history-small" }, this.historyButtons[1].undo, this.historyButtons[1].redo), h("button", { type: "button", class: "button button-main edit-done", onclick: () => this.toggleEditor() }, "Done"));

    // The strip above the pages says what is what, and has the controls of the comparing mode.
    this.blend = h("input", { type: "range", min: 0, max: 100, value: 50, "aria-label": "New version opacity", oninput: () => stage.show({ blend: Number(this.blend.value) / 100 }) });
    this.sensitivity = h("input", {
      type: "range",
      min: 2,
      max: 90,
      value: 92 - this.threshold,
      "aria-label": "Difference sensitivity",
      oninput: () => {
        this.threshold = 92 - Number(this.sensitivity.value);
        settings.set("threshold", this.threshold);
        this.findDifferences();
      },
    });
    this.sideButtons = /** @type {Record<Side, HTMLButtonElement>} */ ({
      before: h("button", { type: "button", onclick: () => this.showSide("before") }, "Before"),
      after: h("button", { type: "button", onclick: () => this.showSide("after") }, "After"),
    });
    this.regionText = h("span");
    this.regionButton = h("button", { type: "button", class: "button", "aria-pressed": "false", title: "Outline changes (R)", onclick: () => this.toggleRegions() }, icon("regions"), this.regionText);
    this.regionTools = h("div", { class: "region-tools" }, this.regionButton, iconButton("previous", "Previous change", () => this.goToRegion(-1), { key: "Shift+N" }), iconButton("next", "Next change", () => this.goToRegion(1), { key: "N" }));
    this.strip = h("div", { class: "strip" });

    this.stageBox = h("div", { class: "stage-box" }, this.strip, stage.element);
    this.pageBar = h(
      "div",
      { class: "page-bar" },
      iconButton("previous", "Previous page", () => this.step(-1), { key: "K" }),
      (this.pageName = h("button", { type: "button", class: "button page-name", onclick: () => this.toggleDrawer("list") })),
      iconButton("next", "Next page", () => this.step(1), { key: "J" }),
      this.panel.quickVerdicts,
    );
    this.main = h("main", { class: "main" }, this.tools, this.stageBox);
    const root = /** @type {HTMLElement} */ (document.getElementById("app"));
    root.replaceChildren(topbar, this.list.element, this.main, this.panel.element, this.editing.element, this.pageBar, h("div", { class: "scrim", onclick: () => this.closeDrawers() }));
    this.root = root;
    root.append(this.buildZoomMenu(), this.buildColourMenu(), this.buildMoreMenu());

    this.ghosts = stage.panes.map((pane) => {
      const ghost = h("div", { class: "ghost", hidden: true });
      pane.element.append(ghost);
      return ghost;
    });
  }

  async pickVersions() {
    this.store.save();
    openVersionPicker(this.source, this.store);
  }

  buildZoomMenu() {
    const item = (/** @type {string} */ label, /** @type {string} */ key, /** @type {() => void} */ action) => h("button", { type: "button", onclick: () => (action(), document.getElementById("zoom-menu")?.hidePopover()) }, label, h("kbd", null, key));
    return h("div", { popover: "auto", id: "zoom-menu", class: "menu" }, item("Fit page", "0", () => this.setFit("page")), item("Fit width", "9", () => this.setFit("width")), item("Actual size", "8", () => this.setFit("actual")));
  }

  buildColourMenu() {
    return h("div", { popover: "auto", id: "colour-menu", class: "menu colours", role: "menu" }, ...this.colourButtons.values());
  }

  buildMoreMenu() {
    const close = () => document.getElementById("more-menu")?.hidePopover();
    const item = (/** @type {string} */ label, /** @type {() => void} */ action, key = "") => h("button", { type: "button", onclick: () => (close(), action()) }, label, key && h("kbd", null, key));
    const choice = (/** @type {string} */ label, /** @type {string} */ name, /** @type {string} */ fallback, /** @type {[string, string][]} */ options, /** @type {(value: string) => void} */ apply) => {
      const select = h("select", { onchange: () => (settings.set(name, select.value), apply(select.value)) }, ...options.map(([value, text]) => h("option", { value }, text)));
      select.value = settings.get(name, fallback);
      return h("label", null, h("span", null, label), select);
    };
    this.readerLink = h("a", { target: "_blank", rel: "noopener", onclick: close }, "Open page in reader");
    this.restoreButton = item("Restore discarded review", () => this.store.restore());
    this.menuEdit = item("Edit lettering", () => this.toggleEditor(), "E");
    const menu = h(
      "div",
      { popover: "auto", id: "more-menu", class: "menu" },
      (this.data.local || this.data.pull) && item("Compare versions…", () => this.pickVersions()),
      this.menuEdit,
      item("Add caption", () => this.addLettering()),
      item("Reviews", () => this.openReviews()),
      this.readerLink,
      this.data.site && h("a", { href: this.source.resolve(this.data.site), target: "_blank", rel: "noopener", onclick: close }, "Open preview site"),
      h("hr"),
      choice("Theme", "theme", "auto", [["auto", "System"], ["light", "Light"], ["dark", "Dark"]], applyTheme),
      choice("Mouse wheel", "wheel", "auto", [["auto", "Auto"], ["zoom", "Zoom"], ["pan", "Scroll"]], (value) => (this.stage.wheel = /** @type {any} */ (value))),
      choice("Single-key shortcuts", "shortcuts", "on", [["on", "On"], ["off", "Off"]], () => {}),
      item("Keyboard shortcuts", () => showShortcuts(), "?"),
      h("hr"),
      item("Download review", async () => (await import("./share.js")).downloadReview(this.store)),
      this.restoreButton,
      item("Discard review…", () => this.reset()),
    );
    menu.addEventListener("beforetoggle", () => {
      this.restoreButton.hidden = !this.store.discarded();
      this.readerLink.hidden = !this.page?.reader;
      if (this.page?.reader) this.readerLink.href = this.source.resolve(this.page.reader);
    });
    return menu;
  }

  connect() {
    const { markup, stage, store, panel } = this;
    markup.colour = settings.get("colour", "red");
    markup.getPanels = async (page, side) => {
      const details = await this.source.getDetails(page);
      const { panels } = JSON.parse((side === "before" ? details?.layoutBefore : details?.layoutAfter) ?? "{}");
      return Array.isArray(panels) ? panels.filter((panel) => Array.isArray(panel) && panel.length === 4 && panel.every(Number.isFinite)) : [];
    };
    this.list.onApprove = (indexes) => this.approve(indexes);
    markup.onTool = () => this.updateTools();
    markup.onSelect = (id, isNew) => {
      panel.setActive(id || null, true);
      if (isNew) {
        this.focusComment(id);
      }
    };
    markup.onHover = (id) => panel.setHover(id);
    panel.onHover = (id) => {
      for (const element of this.root.querySelectorAll(".drawing [data-comment]")) element.classList.toggle("hover", id !== null && /** @type {SVGElement} */ (element).dataset.comment === id);
    };
    const hoverMarks = stage.hover;
    stage.hover = (pane, event) => {
      hoverMarks(pane, event);
      this.moveGhost(pane, event);
    };
    stage.onSettle = () => this.updateZoom();
    stage.onError = (text) => toast(text);
    stage.onView(() => this.updateZoom());
    this.editing.onChange = () => this.updateHistory();

    store.on((what) => {
      if (what === "saving") {
        this.updateSaved();
        return;
      }
      this.list.update();
      panel.update();
      markup.draw();
      // Undo, a discarded review or another tab can change the lettering too.
      if (this.page) this.editing.showEdits(this.page);
      this.updateHistory();
    });
    document.addEventListener("keydown", (event) => this.keyDown(event));
    document.addEventListener("keyup", (event) => this.keyUp(event));
    window.addEventListener("blur", () => this.releaseKeys());
    window.addEventListener("hashchange", () => this.readAddress());
    window.addEventListener("dragover", (event) => event.dataTransfer?.types.includes("Files") && event.preventDefault());
    window.addEventListener("drop", async (event) => {
      if (!event.dataTransfer?.files.length) return;
      event.preventDefault();
      const files = [...event.dataTransfer.files];
      const texts = await Promise.all(files.map((file) => file.text()));
      if (!this.addTexts(texts, files[0].name)) toast("No review found in that file.");
    });
    this.narrow.addEventListener("change", () => this.applyLayout());
    this.applyLayout();
    this.updateTools();
    this.updateSaved();
    this.updateHistory();
    this.setMode(this.phone.matches ? "single" : settings.get("mode", "side"), false);
  }

  // Panels. On small screens they are drawers over the page, and start closed.

  applyLayout() {
    const wide = !this.narrow.matches;
    const roomy = innerWidth >= 1180;
    this.root.classList.toggle("show-list", wide && settings.get("list", roomy));
    this.root.classList.toggle("show-panel", wide && settings.get("panel", true));
    this.updateDrawers();
  }

  updateDrawers() {
    const [list, panel] = ["show-list", "show-panel"].map((name) => this.root.classList.contains(name));
    this.listButton.setAttribute("aria-expanded", String(list));
    this.panelButton.setAttribute("aria-expanded", String(panel));
  }

  /** @param {"list" | "panel"} which */
  toggleDrawer(which) {
    const open = this.root.classList.toggle(`show-${which}`);
    if (this.narrow.matches) this.root.classList.remove(which === "list" ? "show-panel" : "show-list");
    else settings.set(which, open);
    this.updateDrawers();
  }

  /** @param {"list" | "panel"} which */
  openDrawer(which) {
    if (!this.root.classList.contains(`show-${which}`)) this.toggleDrawer(which);
  }

  closeDrawers() {
    if (!this.narrow.matches) return;
    this.root.classList.remove("show-list", "show-panel");
    this.updateDrawers();
  }

  // Pages

  /** @param {number} index */
  go(index) {
    if (index < 0 || index >= this.pages.length || index === this.index) return;
    this.index = index;
    const { page, source } = this;
    const picture = (/** @type {Side} */ side) => {
      const value = page[side];
      return value && { url: source.preview(value), full: source.full(value, side), height: (PAGE_WIDTH * value.height) / value.width };
    };
    this.differences = null;
    this.region = -1;
    clearTimeout(this.differTimer);
    this.stage.shown.flipped = false;
    if (this.stage.shown.mode === "single") this.stage.shown.side = "after";
    this.stage.setPage({ before: picture("before"), after: picture("after") });
    this.markup.setPage(page);
    this.panel.setPage(page);
    this.list.setCurrent(index);
    this.pageName.replaceChildren(h("span", null, page.label), h("small", null, `${index + 1} / ${this.pages.length}`));
    this.drawRegions();
    this.updateStrip();
    this.writeAddress();
    announce(`${page.label}. ${this.list.isReviewed(index) ? "Reviewed." : "Not reviewed."}`);
    if (this.editing.open) this.editing.start(page);
    else this.editing.showEdits(page);
    this.editButton.title = this.editing.whyNot(page) || "Edit lettering (E)";
    this.updateHistory();

    // The neighbours come once this page is there, so they don't slow it down.
    const wanted = [page.after, page.before].filter((each) => each !== null).map((each) => getImage(source.preview(each)));
    Promise.allSettled(wanted).then(() => {
      if (this.index !== index) return;
      for (const near of [this.pages[index + 1], this.pages[index - 1]]) {
        for (const each of [near?.after, near?.before]) if (each && !each.remote) getImage(source.preview(each), "low").catch(() => {});
      }
      this.differTimer = window.setTimeout(() => this.findDifferences(), 250);
    });
  }

  /** @type {number | undefined} */
  differTimer = undefined;

  /** @param {number} direction */
  step(direction) {
    const next = this.list.next(direction);
    if (next >= 0) this.go(next);
    else announce(direction > 0 ? "Last page." : "First page.");
  }

  /** @param {import("./types.js").Verdict} verdict @param {boolean} goOn */
  setVerdict(verdict, goOn) {
    this.store.setVerdict(this.page, verdict);
    announce({ approved: "Approved.", changes: "Changes requested." }[/** @type {string} */ (verdict)] ?? "Review status cleared.");
    if (!goOn) return;
    const next = this.list.nextUnreviewed();
    if (next >= 0) this.go(next);
    else toast("All pages reviewed.", { label: "Share review", action: () => this.share() });
  }

  /** @param {readonly number[]} indexes */
  approve(indexes) {
    this.store.approve(indexes.map((index) => this.pages[index]));
    toast(`${plural(indexes.length, "page")} approved.`, { label: "Undo", action: () => this.travelled(this.store.undo()) });
  }

  // The address

  writeAddress() {
    const hash = `#${this.page.id}${this.parameters ? `?${this.parameters}` : ""}`;
    if (location.hash !== hash) history.replaceState(null, "", hash);
  }

  /** @returns {Promise<void>} */
  async readAddress() {
    const [id, query = ""] = decodeURIComponentSafe(location.hash.slice(1)).split("?", 2);
    const parameters = new URLSearchParams(query);
    const changed = query !== this.parameters;
    this.parameters = [...parameters].some(([name]) => ["review", "comment", "load"].includes(name)) ? query : "";
    const index = this.pages.findIndex((page) => page.id === id);
    if (index >= 0) this.go(index);
    else if (this.index < 0) this.go(0);
    if (!this.parameters || !changed) return;
    try {
      const given = await fromLink(location.hash);
      if (given) {
        this.addGuest({ review: given, author: given.author || "Shared link", date: given.updated, url: null }, true);
        this.showFirst(given, index >= 0);
      }
      const comment = parameters.get("comment");
      const review = parameters.get("review");
      if (!comment && !review) return;
      const github = await import("./github.js");
      const posted = async (again = false) => (await github.listReviews(this.data, { again })).filter((each) => each.review.id === review);
      let found = comment ? await github.readComment(this.data, comment) : await posted();
      // The review may have been posted since the last answer from GitHub.
      if (!found.length && !comment) found = await posted(true);
      if (!found.length) toast("Review not found in the pull request comments.");
      for (const each of found) this.addGuest(each, true);
      if (found.length) this.showFirst(found[0].review, index >= 0);
    } catch (error) {
      toast(error instanceof Error ? error.message : String(error));
    }
  }

  // Other people's reviews

  /** @param {{review: Review, author: string, date: string, url: string | null}} found @param {boolean} shown */
  addGuest({ review, author, date, url }, shown) {
    const old = this.guests.find((guest) => guest.review.id === review.id && guest.author === author);
    if (old) Object.assign(old, { review, date, url: url ?? old.url, shown: old.shown || shown });
    else this.guests.push({ review, author, date, url, shown, tag: letters(this.guests.length) });
    this.updateGuests();
  }

  updateGuests() {
    this.guests = [...this.guests];
    this.markup.guests = this.guests;
    this.list.guests = this.guests;
    this.panel.guests = this.guests;
    this.editing.guests = this.guests;
    this.reviewCount.textContent = this.guests.length ? String(this.guests.length) : "";
    this.markup.draw();
    this.list.update();
    this.panel.update();
    if (this.page) this.editing.showEdits(this.page);
  }

  /** Goes to the first page that a review has a comment on, or else to the first that it says anything about. @param {Review} review @param {boolean} stay */
  showFirst(review, stay) {
    const commented = this.pages.findIndex((page) => review.pages[page.id]?.comments.length);
    const where = commented >= 0 ? commented : this.pages.findIndex((page) => review.pages[page.id]);
    if (!stay && where >= 0) this.go(where);
    const elsewhere = Object.keys(review.pages).filter((id) => !this.known.has(id)).length;
    if (elsewhere) toast(`That review also covers ${plural(elsewhere, "page")} not in this comparison.`);
  }

  /** @param {string[]} texts @param {string} from @returns {number} */
  addTexts(texts, from) {
    /** @type {string[]} */
    const problems = [];
    const found = fromMarkdown(texts, { onProblem: (message) => problems.push(message) });
    for (const review of found) this.addGuest({ review, author: review.author || from, date: review.updated, url: null }, true);
    if (!found.length && problems.length) throw new Error(problems[0]);
    if (found.length) this.showFirst(found[0], false);
    return found.length;
  }

  async openReviews() {
    const [{ openReviews }, github] = await Promise.all([import("./share.js"), import("./github.js")]);
    openReviews({
      data: this.data,
      own: this.store.review.id,
      guests: () => this.guests,
      refresh: async () => {
        for (const found of await github.listReviews(this.data)) this.addGuest(found, false);
      },
      toggle: (guest, shown) => {
        guest.shown = shown;
        this.updateGuests();
      },
      copy: (guest) => {
        const { store } = this;
        if (isEmpty(store.review)) {
          // Going on with one's own review on another computer: everything comes along, verdicts too.
          const { author: _, missing: __, ...review } = /** @type {any} */ (guest.review);
          store.set(review);
          toast("Review copied.", { label: "Undo", action: () => this.undo() });
        } else toast(`${plural(store.copyFrom(guest.review, new Map(this.source.whole.data.pages.map((page) => [page.id, page]))), "comment")} copied to your review.`, { label: "Undo", action: () => this.undo() });
      },
      remove: (guest) => {
        this.guests = this.guests.filter((each) => each !== guest);
        this.updateGuests();
      },
      add: (texts, from) => this.addTexts(texts, from),
    });
  }

  /** Looks for posted reviews once the page has nothing better to do, only to show how many there are. */
  async countReviews() {
    if (!this.data.pull || this.parameters) return;
    try {
      const { listReviews } = await import("./github.js");
      for (const found of await listReviews(this.data)) {
        this.addGuest(found, false);
      }
      if (!this.partial) return;
      // In a comparison with a version that was reviewed, that review is what it's about.
      const { reviewsOf } = await import("./versions.js");
      for (const found of (await reviewsOf(this.data, this.data.base.commit)).reviews) this.addGuest(found, found.review.id !== this.store.review.id);
    } catch {
      // Offline or over the limit. Opening the reviews says so.
    }
  }

  async share() {
    this.markup.commitText();
    this.store.save();
    const { openShare } = await import("./share.js");
    openShare(this.store, this.source.whole, () => {
      this.store.reset();
      toast("New review started.", { label: "Undo", action: () => this.store.restore() });
    });
  }

  async reset() {
    const { store } = this;
    if (isEmpty(store.review)) {
      toast("Nothing to discard.");
      return;
    }
    const { describeReview } = await import("./share.js");
    const yes = await confirmDialog("Discard your review?", `This deletes ${describeReview(store.review)} from this browser. Comments posted on GitHub are not affected.`, "Discard");
    if (!yes) return;
    store.reset();
    toast("Review discarded.", { label: "Undo", action: () => store.restore() });
  }

  // Comments

  /** @param {string | null} id */
  selectComment(id) {
    const mine = placedComments(this.store.page(this.page), this.page);
    const own = mine.find((each) => each.id === id);
    // With its first mark selected, the handles show.
    this.markup.select(id, own?.marks.length ? 0 : null);
    this.panel.setActive(id);
    if (!id) return;
    const comments = [...mine, ...this.guests.flatMap((guest) => (guest.shown ? placedComments(guest.review.pages[this.page.id], this.page) : []))];
    const comment = comments.find((each) => each.id === id);
    if (!comment?.marks.length) return;
    // The version with the mark has to be the one on screen.
    if (this.stage.mode === "single" && this.stage.side !== comment.side && this.page[comment.side]) this.showSide(comment.side);
    const boxes = comment.marks.map(bounds);
    this.stage.reveal([Math.min(...boxes.map((box) => box[0])), Math.min(...boxes.map((box) => box[1])), Math.max(...boxes.map((box) => box[2])), Math.max(...boxes.map((box) => box[3]))]);
  }

  /** @param {string} id */
  focusComment(id) {
    this.openDrawer("panel");
    // At once: the first letters could otherwise be taken for shortcuts.
    this.panel.focus(id);
  }

  /** @param {number} direction */
  stepComment(direction) {
    const own = this.store.page(this.page).comments;
    const all = [...own, ...this.guests.flatMap((guest) => (guest.shown ? (guest.review.pages[this.page.id]?.comments ?? []) : []))];
    if (!all.length) return;
    const now = all.findIndex((comment) => comment.id === this.panel.active);
    const next = all[(now + direction + all.length + (now < 0 && direction < 0 ? 1 : 0)) % all.length];
    this.selectComment(next.id);
    this.panel.setActive(next.id, true);
    announce(`Comment ${all.indexOf(next) + 1}: ${next.text || "no text"}`);
  }

  /** @param {string} id */
  addMark(id) {
    const { markup } = this;
    markup.addTo = markup.addTo === id ? null : id;
    if (markup.addTo && markup.tool === "select") markup.setTool("box");
    if (markup.addTo) {
      this.closeDrawers();
      announce("Draw a mark to add it to this comment.");
    }
  }

  /** Puts the picture that a comment was about in place of the one that is there now. @param {Side} side @param {string | null} blob */
  async showOld(side, blob) {
    const { page, stage, source } = this;
    const now = page[side];
    if (!blob) {
      stage.replace(side, null);
      return;
    }
    try {
      const url = this.data.local ? new URL(`full/${blob}.png`, source.images).href : await (await import("./github.js")).readBlob(this.data.repository, blob);
      if (page !== this.page || this.panel.old !== blob) return;
      if (stage.mode === "single" && now) this.showSide(side);
      stage.replace(side, { url, full: url, height: now ? (PAGE_WIDTH * now.height) / now.width : stage.height });
    } catch (error) {
      this.panel.old = null;
      this.panel.update();
      toast(error instanceof Error ? error.message : String(error));
    }
  }

  // Comparing

  /** @param {Mode} mode @param {boolean} [remember] */
  setMode(mode, remember = true) {
    if (remember) settings.set("mode", mode);
    this.stage.show({ mode, flipped: false });
    for (const [each, button] of this.modeButtons) button.setAttribute("aria-pressed", String(each === mode));
    if (mode === "difference") this.findDifferences();
    this.updateStrip();
    this.markup.draw();
    this.drawRegions();
  }

  /** @param {Side} side */
  showSide(side) {
    this.stage.show({ mode: "single", side, flipped: false });
    for (const [each, button] of this.modeButtons) button.setAttribute("aria-pressed", String(each === "single"));
    this.updateStrip();
    this.markup.draw();
    this.stage.settleSoon();
  }

  flip() {
    const { stage } = this;
    if (!this.page.before || !this.page.after) return;
    stage.show({ flipped: !stage.shown.flipped });
    this.stage.settleSoon();
    this.updateStrip();
    this.markup.draw();
  }

  updateStrip() {
    const { stage, page, data } = this;
    if (!page) return;
    const { mode, side } = stage;
    const both = page.before && page.after;
    const name = (/** @type {Side} */ which) => h("span", { class: `version ${which}` }, h("strong", null, which === "before" ? "Before" : "After"), h("span", null, which === "before" ? data.base.label : data.head.label));
    /** @type {any[]} */
    let parts;
    if (!both) parts = [h("span", { class: "version" }, h("strong", null, page.after ? "New page" : "Removed page"), h("span", null, page.after ? data.head.label : data.base.label))];
    else if (mode === "side") parts = [name("before"), name(stage.shown.flipped ? "before" : "after")];
    else if (mode === "single") {
      for (const which of /** @type {Side[]} */ (["before", "after"])) this.sideButtons[which].setAttribute("aria-pressed", String(side === which));
      parts = [h("div", { class: "segments", role: "group", "aria-label": "Version" }, this.sideButtons.before, this.sideButtons.after), h("span", { class: "version" }, h("span", null, side === "before" ? data.base.label : data.head.label))];
    } else if (mode === "swipe") parts = [name("before"), h("span", { class: "spacer" }), name("after")];
    else if (mode === "overlay") parts = [h("label", { class: "slider" }, h("span", null, "Before"), this.blend, h("span", null, "After"))];
    else parts = [h("label", { class: "slider" }, h("span", null, "Sensitivity"), this.sensitivity)];
    this.regionTools.hidden = !both;
    this.strip.dataset.mode = both ? mode : "single";
    this.strip.replaceChildren(...parts, this.regionTools);
    this.updateRegions();
  }

  async findDifferences() {
    const { page, source, stage } = this;
    if (!page?.before || !page.after) return;
    const draw = stage.shown.mode === "difference";
    if (page.before.blob === page.after.blob) {
      this.differences = { regions: [], share: 0 };
      stage.setDifference(null);
    } else {
      const result = await compare({ before: source.preview(page.before), after: source.preview(page.after), threshold: this.threshold, draw });
      if (!result || page !== this.page) {
        result?.bitmap?.close();
        return;
      }
      this.differences = result;
      if (draw) stage.setDifference(result.bitmap);
    }
    this.updateRegions();
    this.drawRegions();
  }

  updateRegions() {
    const { differences } = this;
    const buttons = this.regionTools.querySelectorAll(".button-icon");
    let text = "Comparing…";
    if (differences) {
      const { regions, share } = differences;
      // On a page that was painted again, boxes around everything say nothing.
      text = !regions.length ? "No visible changes" : share > 0.5 ? "Most of the page changed" : plural(regions.length, "change");
      if (regions.length && this.region >= 0) text = `${this.region + 1} of ${regions.length}`;
    }
    this.regionText.textContent = text;
    this.regionButton.setAttribute("aria-pressed", String(this.showRegions));
    for (const button of buttons) /** @type {HTMLButtonElement} */ (button).disabled = !differences?.regions.length;
  }

  drawRegions() {
    const regions = this.showRegions || this.region >= 0 ? (this.differences?.regions ?? []) : [];
    for (const pane of this.stage.panes) {
      pane.regions.replaceChildren(
        ...regions.flatMap(([x0, y0, x1, y1], index) => {
          if (!this.showRegions && index !== this.region) return [];
          return [s("rect", { class: index === this.region ? "current" : "", x: x0, y: y0, width: x1 - x0, height: y1 - y0 })];
        }),
      );
    }
  }

  toggleRegions() {
    this.showRegions = !this.showRegions;
    settings.set("regions", this.showRegions);
    this.region = -1;
    this.updateRegions();
    this.drawRegions();
  }

  /** @param {number} direction */
  async goToRegion(direction) {
    if (!this.differences) await this.findDifferences();
    const regions = this.differences?.regions ?? [];
    if (!regions.length) return;
    this.region = this.region < 0 ? (direction > 0 ? 0 : regions.length - 1) : (this.region + direction + regions.length) % regions.length;
    this.stage.reveal(regions[this.region], true);
    this.updateRegions();
    this.drawRegions();
    announce(`Change ${this.region + 1} of ${regions.length}`);
  }

  /** Shows in the other pane where the pointer is. @param {import("./stage.js").Pane | null} pane @param {PointerEvent} event */
  moveGhost(pane, event) {
    const show = pane && this.stage.mode === "side" && event.pointerType === "mouse";
    this.stage.panes.forEach((each, index) => {
      const ghost = this.ghosts[index];
      const visible = Boolean(show) && each !== pane;
      if (ghost.hidden === visible) ghost.hidden = !visible;
      if (visible && pane) ghost.style.transform = `translate(${event.clientX - pane.rect.left}px, ${event.clientY - pane.rect.top}px)`;
    });
  }

  /** @param {Exclude<Fit, null>} fit */
  setFit(fit) {
    this.stage.setFit(fit);
  }

  /** @param {number} factor */
  zoomBy(factor) {
    this.stage.zoomTo(this.stage.view.scale * factor);
  }

  updateZoom() {
    // As on the screen of a drawing program: 100% is one pixel of the picture for one of the screen.
    const text = `${Math.round(this.stage.view.scale * devicePixelRatio * 100)}%`;
    if (this.zoomButton.textContent !== text) this.zoomButton.textContent = text;
  }

  /** Drawing a mark is commenting, so it leaves the caption editor. @param {Tool} tool */
  useTool(tool) {
    if (this.editing.open) {
      if (tool === "select") return;
      this.toggleEditor();
    }
    this.markup.setTool(tool);
  }

  // Lettering

  /** Opens the editor if necessary, and lets the next click on the page place a caption. */
  addLettering() {
    this.editing.add("caption");
    if (!this.editing.open) this.toggleEditor();
    else this.openDrawer("panel");
  }

  toggleEditor() {
    const { editing, markup, root } = this;
    if (editing.open) {
      editing.stop();
      editing.showEdits(this.page);
      this.closeDrawers();
    } else {
      markup.setTool("select");
      markup.select(null);
      if (this.stage.shown.mode === "single") this.showSide("after");
      this.openDrawer("panel");
      editing.start(this.page);
      this.store.tag = null;
    }
    markup.disabled = editing.open;
    root.classList.toggle("editing", editing.open);
    this.panel.element.hidden = editing.open;
    this.editButton.setAttribute("aria-pressed", String(editing.open));
    this.commentButton.setAttribute("aria-pressed", String(!editing.open));
    this.updateTools();
    this.updateHistory();
    announce(editing.open ? "Editing lettering." : "Commenting.");
  }

  // State in the bars

  updateTools() {
    for (const [tool, button] of this.toolButtons) {
      button.setAttribute("aria-pressed", String(!this.markup.disabled && tool === this.markup.tool));
    }
    this.colourButton.disabled = this.markup.disabled;
    this.colourButton.firstElementChild?.setAttribute("class", `swatch ${this.markup.colour}`);
    for (const [colour, button] of this.colourButtons) button.setAttribute("aria-checked", String(colour === this.markup.colour));
  }

  updateHistory() {
    const { editor } = this.editing;
    for (const { undo, redo } of this.historyButtons) {
      undo.disabled = editor ? !editor.canUndo : !this.store.undos.length;
      redo.disabled = editor ? !editor.canRedo : !this.store.redos.length;
    }
  }

  updateSaved() {
    const { state, reason } = this.store.saving;
    this.saved.dataset.state = state;
    if (state === "failed") {
      this.saved.title = reason ?? "";
      if (!this.saved.querySelector("button")) {
        this.saved.replaceChildren("Not saved. ", h("button", { type: "button", class: "link", onclick: async () => (await import("./share.js")).downloadReview(this.store) }, "Download review"));
        toast(`Could not save your review. ${reason}`);
      }
    } else {
      this.saved.title = "Saved locally in this browser. Use Share to post or export it.";
      this.saved.textContent = state === "waiting" ? "Saving…" : isEmpty(this.store.review) ? "" : "Saved";
    }
  }

  undo() {
    if (this.editing.editor) this.editing.editor.undo();
    else this.travelled(this.store.undo());
    this.updateHistory();
  }

  redo() {
    if (this.editing.editor) this.editing.editor.redo();
    else this.travelled(this.store.redo());
    this.updateHistory();
  }

  /** An undo that can't be seen is confusing, so it goes to the page it was on. @param {string | null | undefined} id */
  travelled(id) {
    if (!id) return;
    const index = this.pages.findIndex((page) => page.id === id);
    if (index >= 0) this.go(index);
  }

  // Keyboard

  focusStage() {
    this.closeDrawers();
    this.stage.panes[1].element.focus({ preventScroll: true });
  }

  /** @param {KeyboardEvent} event */
  keyDown(event) {
    const target = event.target instanceof HTMLElement ? event.target : document.body;
    if (document.querySelector("dialog[open]")) return;
    const writing = target.isContentEditable || target.matches("textarea, select, input:not([type=range]):not([type=checkbox])");
    if (this.editing.editor && this.editing.editor.handleKey(event)) {
      event.preventDefault();
      return;
    }
    if (writing) return;
    const { key } = event;
    if (event.ctrlKey || event.metaKey) {
      if (key.toLowerCase() === "z" || key.toLowerCase() === "y") {
        event.preventDefault();
        if (event.shiftKey || key.toLowerCase() === "y") this.redo();
        else this.undo();
      }
      return;
    }
    // Arrow keys and Enter belong to whatever control has the focus.
    const onStage = target === document.body || target.closest(".panes") !== null;
    if (onStage && this.stageKey(event)) {
      event.preventDefault();
      return;
    }
    if (key === "Escape") {
      this.escape();
      return;
    }
    if (settings.get("shortcuts", "on") === "off") return;
    if (event.altKey || this.press(key, event.shiftKey, event.repeat)) {
      if (!event.altKey) event.preventDefault();
    }
  }

  /** @param {KeyboardEvent} event */
  stageKey(event) {
    const { markup, stage } = this;
    const arrows = /** @type {Record<string, [number, number]>} */ ({ ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] })[event.key];
    if (arrows) {
      const [x, y] = arrows;
      const step = event.shiftKey ? 40 : 4;
      if (!markup.disabled && markup.nudge(x * step, y * step, event.altKey)) return true;
      const far = event.shiftKey ? 400 : 80;
      stage.pan(-x * far, -y * far);
      return true;
    }
    switch (event.key) {
      case " ":
        stage.spaceHeld = true;
        stage.element.classList.add("space");
        return true;
      case "Enter":
        if (markup.disabled) return false;
        if (markup.placeInMiddle() || markup.editSelectedText()) return true;
        if (markup.active) {
          this.focusComment(markup.active);
          return true;
        }
        return false;
      case "Delete":
      case "Backspace":
        return !markup.disabled && markup.removeSelected();
      default:
        return false;
    }
  }

  escape() {
    const { markup } = this;
    if (markup.pending || markup.draft) markup.forget();
    else if (markup.tool !== "select") markup.setTool("select");
    else if (this.region >= 0) {
      this.region = -1;
      this.updateRegions();
      this.drawRegions();
    } else if (this.list.selecting) this.list.setSelecting(false);
    else if (markup.active) this.selectComment(null);
    else if (this.editing.open) this.toggleEditor();
    else this.closeDrawers();
  }

  /** The keys that are just letters. @param {string} key @param {boolean} shift @param {boolean} repeat @returns {boolean} */
  press(key, shift, repeat) {
    const lower = key.toLowerCase();
    const tool = TOOLS.find(([, , letter]) => letter.toLowerCase() === lower);
    if (tool && !this.markup.disabled) {
      this.markup.setTool(tool[0]);
      return true;
    }
    if (key === "1") {
      if (repeat) return true;
      if (this.stage.shown.mode === "single" || this.stage.shown.mode === "side") {
        this.flip();
        // A short press stays flipped in the single view. Held down, or side by side, it is only a look.
        this.flippedAt = performance.now();
      } else this.setMode("single");
      return true;
    }
    const mode = MODES.find(([, , digit]) => digit === key);
    /** @type {Record<string, () => void>} */
    const actions = {
      j: () => this.step(1),
      k: () => this.step(-1),
      u: () => {
        const next = this.list.nextUnreviewed();
        if (next >= 0) this.go(next);
        else announce("All pages reviewed.");
      },
      g: () => (this.list.selected.size ? this.list.approveSelected() : this.setVerdict("approved", !shift)),
      x: () => this.setVerdict("changes", !shift),
      n: () => this.goToRegion(shift ? -1 : 1),
      r: () => this.toggleRegions(),
      m: () => {
        if (this.editing.open) return;
        this.openDrawer("panel");
        this.panel.addPageComment();
      },
      "]": () => this.stepComment(1),
      "[": () => this.stepComment(-1),
      h: () => {
        this.markup.hidden = !this.markup.hidden;
        this.markup.draw();
        toast(this.markup.hidden ? "Marks hidden. Press H to show them." : "Marks shown.");
      },
      e: () => this.toggleEditor(),
      p: () => this.toggleDrawer("list"),
      "\\": () => this.toggleDrawer("panel"),
      s: () => this.share(),
      "?": () => showShortcuts(),
      "+": () => this.zoomBy(1.25),
      "=": () => this.zoomBy(1.25),
      "-": () => this.zoomBy(1 / 1.25),
      0: () => this.setFit("page"),
      9: () => this.setFit("width"),
      8: () => this.setFit("actual"),
    };
    const action = mode ? () => this.setMode(mode[0]) : actions[lower];
    if (!action) return false;
    action();
    return true;
  }

  flippedAt = 0;

  /** @param {KeyboardEvent} event */
  keyUp(event) {
    if (event.key === " ") {
      this.stage.spaceHeld = false;
      this.stage.element.classList.remove("space");
    }
    if (event.key === "1") this.endFlip();
  }

  endFlip() {
    if (!this.flippedAt) return;
    const held = performance.now() - this.flippedAt > 300;
    this.flippedAt = 0;
    if (held || this.stage.shown.mode === "side") this.flip();
  }

  /** A key that is let go of in another window is never heard of here. */
  releaseKeys() {
    this.stage.spaceHeld = false;
    this.stage.element.classList.remove("space");
    this.endFlip();
  }
}

/** A, B … Z, AA @param {number} index @returns {string} */
function letters(index) {
  return (index >= 26 ? letters(Math.floor(index / 26) - 1) : "") + String.fromCharCode(65 + (index % 26));
}

/** @param {string} text */
function decodeURIComponentSafe(text) {
  try {
    return decodeURIComponent(text);
  } catch {
    return text;
  }
}

/** @param {string} theme */
function applyTheme(theme) {
  if (theme === "auto") delete document.documentElement.dataset.theme;
  else document.documentElement.dataset.theme = theme;
}

function showShortcuts() {
  openDialog(
    "Keyboard shortcuts",
    [
      h(
        "div",
        { class: "shortcuts" },
        ...SHORTCUTS.map(([title, keys]) => h("section", null, h("h3", null, title), h("dl", null, .../** @type {string[][]} */ (keys).map(([key, what]) => h("div", null, h("dt", null, h("kbd", null, key)), h("dd", null, what)))))),
      ),
      h("p", { class: "hint" }, "Single-key shortcuts can be turned off in the More menu."),
    ],
    { class: "dialog-wide" },
  );
}

/** @param {import("./data.js").Source} source @param {Store} store */
async function openVersionPicker(source, store) {
  if (source.data.local) (await import("./local.js")).openPicker(source, store);
  else (await import("./versions.js")).openVersions(source, store);
}

async function start() {
  settings.load();
  applyTheme(settings.get("theme", "auto"));
  const address = document.body.dataset.review ?? "review.json";
  const whole = await loadSource(address);
  const store = new Store(whole.data);
  const versions = whole.data.pull && /[?&](from|to)=/.test(location.search) ? await import("./versions.js") : null;
  /** @type {import("./data.js").Source} */
  let source;
  try {
    source = versions ? await versions.compareVersions(whole, store, location.search) : whole;
  } catch (error) {
    document.getElementById("loading")?.replaceChildren(`Couldn't compare these versions. ${error instanceof Error ? error.message : error}`);
    openVersionPicker(whole, store);
    return;
  }
  if (!source.data.pages.length) {
    document.getElementById("loading")?.replaceChildren("No pages changed between these versions.");
    if (source.data.local || versions) openVersionPicker(source, store);
    return;
  }
  const app = new App(source, store);
  await app.readAddress();
  const after = sessionStorage.getItem("unsong-review:after-reload");
  if (after) {
    sessionStorage.removeItem("unsong-review:after-reload");
    const { edit, messages } = JSON.parse(after);
    if (edit) app.toggleEditor();
    toast(["Layout saved.", ...messages].join(" "));
  }
  (window.requestIdleCallback ?? setTimeout)(() => app.countReviews());
}

start().catch((error) => {
  console.error(error);
  const loading = document.getElementById("loading") ?? document.body.appendChild(h("p", { class: "loading" }));
  loading.textContent = `Couldn't load the comparison. ${error instanceof Error ? error.message : error}`;
});
