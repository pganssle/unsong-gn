// @ts-check
// The controls next to the page. They follow the selection: one item, several, a rectangle, or the whole page.
//
// The panel is only built again when it has to show something else. Otherwise each control takes its new value in place, so
// the cursor stays where it is and a drag costs little.
/** @import {RawItem} from "./types.js" */
/** @import {Session} from "./session.js" */
/** @import {Control} from "./controls.js" */
/** @import {Checkpoint, Checkpoints} from "./checkpoints.js" */
import {align, distribute, finishTrace, join, joinTrouble, kinds, originalOf, remove, reorder, revert, setLines, setVoice, unjoin} from "./actions.js";
import {REGION_NAMES} from "./canvas.js";
import {copy, duplicate, hasCopy, paste, pasteStyle, split} from "./copying.js";
import {choices, contextFor, makeControl, tailButtons, tailUses} from "./controls.js";
import {button, h} from "./dom.js";
import {canReadInstalled, onFonts, standInsFor, useFontFiles, useInstalledFonts} from "./fonts.js";
import {same} from "./geometry.js";
import {settings} from "../store.js";
import {emphasise, markOf, wordFields} from "./wording.js";

/** Where each field goes. A field that isn't here, such as one that the engine learns later, goes under "Other".
 * @type {{name: string, title: string, fields: string[], open?: boolean}[]} */
const SECTIONS = [
  {name: "look", title: "Look", open: true, fields: ["thought", "burst", "radio", "sms", "style", "fill", "frame", "colour", "size", "lead", "tracking", "swell", "radius", "angle", "bubble", "margin", "quad", "centred", "lowercase"]},
  {name: "tail", title: "Tail", open: true, fields: ["bend", "tail_width", "tail_behind", "tail", "tails", "tail_from"]},
  {name: "masks", title: "Masks", open: true, fields: ["behind", "cover", "room"]},
  {name: "script", title: "Script and emphasis", fields: ["from", "stress", "shout", "split", "breaks", "stands_for"]},
  {name: "place", title: "Position and group", fields: ["at", "join"]},
];
/** These share one row of buttons, because a balloon can only have one shape. */
const SHAPES = [["thought", "Thought"], ["burst", "Burst"], ["radio", "Radio"], ["sms", "Text message"]];

/** Something to say at the top, and perhaps a button to do something about it. @typedef {{text: string, label: string, press: () => void}} Notice */

/** What the keys do. The viewer can show this in its own help. */
export const KEYS = [
  ["Arrows", "Move by 1 px (Shift: 10 px)"], ["Tab, Shift+Tab", "Next or previous item"], ["H", "Next handle (for arrow keys)"],
  ["Enter or double-click", "Edit text"], ["Esc", "Cancel or deselect"], ["Shift+click", "Add to selection"], ["Shift+drag", "Select an area"],
  ["Ctrl+A", "Select all"], ["Hold Ctrl", "Turn off snapping"], ["Hold Shift", "Constrain direction, proportions or angle"], ["Hold Alt", "Resize from center"],
  ["N", "Add a speech balloon"], ["X", "Split in two"], ["Ctrl+Enter", "Split at the cursor in the text"], ["D", "Duplicate"], ["Ctrl+C, Ctrl+X, Ctrl+V", "Copy, cut, paste (also to other pages)"], ["Ctrl+Shift+V", "Paste style only"], ["Delete", "Delete"], ["J, U", "Join, unjoin"], ["T", "Add a tail"], ["S", "Straight tail"], ["[, ]", "Send backward, bring forward"],
  [", .", "Rotate a sound effect"], ["R", "Show or hide areas"], ["C", "Add a checkpoint"], ["Hold F", "Show the current finished page"], ["Ctrl+B", "Emphasize selected words"], ["Ctrl+Z, Ctrl+Shift+Z", "Undo, redo"],
];

/** @param {string} text */
const bare = text => text.replace(/[*_{}\u2060]/g, "");

export class Panel {
  /** @param {{element: HTMLElement, session: Session, checkpoints: Checkpoints, restore: (checkpoint: Checkpoint) => void, addCheckpoint: () => void, notices: readonly (string | Notice)[]}} options */
  constructor({element, session, checkpoints, restore, addCheckpoint, notices}) {
    this.element = element;
    this.session = session;
    this.checkpoints = checkpoints;
    this.restore = restore;
    this.addCheckpoint = addCheckpoint;
    /** What the panel was built for. */ this.built = "";
    /** @type {{control: Control, inside: HTMLDetailsElement | null, slow?: boolean}[]} */ this.controls = [];
    /** What is in the text box while the item can't say it. @type {{id: string, raw: RawItem, text: string, mistake: string | null} | null} */ this.typed = null;
    /** @type {HTMLTextAreaElement | null} */ this.words = null;
    /** Whether an edit comes from the text box right now. */ this.typing = false;

    this.bar = this.makeBar();
    this.fonts = h("div", {class: "ed-fonts"});
    this.notices = h("div", {class: "ed-notices"}, ...notices.map(text => this.notice(text)));
    this.failure = h("p", {class: "ed-notice ed-error", role: "alert"});
    this.body = h("div", {class: "ed-body"});
    this.notes = h("div", {class: "ed-notes", role: "status"});
    this.notesKey = "";
    this.root = h("div", {class: "ed-panel"}, this.bar.node, this.notices, this.failure, this.fonts, this.body);
    element.append(this.root);
    /** The roles that the notice about fonts mentions. @type {string | null} */ this.fontsKey = null;
    this.stopFonts = onFonts(() => this.showFonts());
    for (const type of ["dragover", "drop"]) this.root.addEventListener(type, (/** @type {DragEvent} */ event) => {
      if (![...(event.dataTransfer?.types ?? [])].includes("Files")) return;
      event.preventDefault();
      if (type === "drop" && event.dataTransfer) this.takeFonts([...event.dataTransfer.files]);
    });
  }

  remove() {
    this.stopFonts();
    this.root.remove();
  }

  /** @param {string | Notice} notice */
  notice(notice) {
    const {text, label, press} = typeof notice === "string" ? {text: notice, label: "", press: () => {}} : notice;
    const node = h("div", {class: "ed-notice"}, h("span", {}, text), h("span", {class: "ed-group"}, label && button({text: label, press: () => { press(); node.remove(); }}), button({text: "Close", press: () => node.remove()})));
    return node;
  }

  // ---- The top ----

  makeBar() {
    const {session} = this;
    const regions = button({icon: "regions", text: "Areas", title: "Show panels, keep-clear areas and masks", keys: "R", press: () => { session.showRegions = !session.showRegions; if (!session.showRegions) session.region = null; session.show(false); }});
    const snap = button({text: "Snap", title: "Snap to panels and other items. Hold Ctrl to turn it off while dragging.", press: () => { session.snapping = !session.snapping; settings.set("editor snapping", session.snapping); session.show(false); }});
    const several = button({text: "Select several", title: "Click or tap items to select more than one, for example to join them", press: () => session.selectSeveral(!session.several)});
    const adding = kinds(session).map(kind => ({kind, node: h("button", {
      type: "button", class: "ed-kind", "data-voice": kind.voice, title: `Add ${kind.label.toLowerCase()}`,
      onclick: () => session.draw(chosen(kind) ? null : {kind}),
    }, h("i", {class: "ed-swatch", "data-voice": kind.voice, "data-frame": kind.fields.frame ?? ""}), h("span", {}, kind.label))}));
    const chosen = (/** @type {import("./session.js").Kind} */ {voice, fields}) => session.drawing?.kind?.voice === voice && same(session.drawing.kind.fields, fields);
    const palette = h("div", {class: "ed-palette"}, h("h2", {id: "ed-add"}, "Add"), h("div", {class: "ed-kinds", role: "group", "aria-labelledby": "ed-add"}, ...adding.map(({node}) => node)));
    const node = h("div", {class: "ed-bar"}, palette, h("span", {class: "ed-group"}, several, regions, snap));
    if (session.readOnly) node.hidden = true;
    return {node, refresh() {
      several.setAttribute("aria-pressed", String(session.several));
      regions.setAttribute("aria-pressed", String(session.showRegions));
      snap.setAttribute("aria-pressed", String(session.snapping));
      // A selected item needs the room for its own controls.
      palette.hidden = (session.selected.length > 0 || session.several) && !session.drawing?.kind;
      for (const {kind, node} of adding) node.setAttribute("aria-pressed", String(chosen(kind)));
    }};
  }

  showFonts() {
    const {session} = this, {entries} = session.current;
    const missing = standInsFor(session.engine, entries.map(({raw}) => raw), [...session.info.values()].flatMap(({lines}) => lines)), key = missing.map(({role}) => role).join();
    if (key === this.fontsKey) return;
    this.fontsKey = key;
    this.fonts.hidden = !missing.length;
    if (!missing.length) return this.fonts.replaceChildren();
    const input = h("input", {type: "file", multiple: true, accept: ".ttf,.otf,font/ttf,font/otf", class: "visually-hidden", tabindex: "-1", "aria-label": "Font files", onchange: () => this.takeFonts([...input.files])});
    this.fontState = h("p", {class: "ed-hint", role: "status"});
    const labels = [...new Set(missing.map(({label}) => label))];
    this.fonts.replaceChildren(h("details", {class: "ed-stand-ins", open: true},
      h("summary", {}, "Some fonts are missing"),
      h("p", {}, `Using substitutes for ${labels.join(", ")}. Text widths may differ slightly from the finished page.`),
      h("div", {class: "ed-buttons"},
        canReadInstalled() && button({text: "Use my installed fonts", class: "button-main", title: "Your browser will ask for permission once", press: () => this.askFonts()}),
        button({text: "Choose font files…", title: "Or drop font files on this panel", press: () => input.click()}), input),
      h("p", {class: "ed-hint"}, "Fonts are kept in this browser and never uploaded."), this.fontState));
  }

  async askFonts() {
    try {
      const done = await useInstalledFonts(this.session.engine);
      this.tellFonts(done.length ? `Loaded ${done.join(", ")}.` : "No matching fonts found, or permission was denied.");
    } catch (error) {
      this.tellFonts(`Couldn't read your fonts: ${error instanceof Error ? error.message : error}`);
    }
  }

  /** @param {File[]} files */
  async takeFonts(files) {
    const {done, unknown} = await useFontFiles(this.session.engine, files);
    this.tellFonts([done.length && `Loaded ${done.join(", ")}.`, unknown.length && `Not recognized: ${unknown.join(", ")}.`].filter(Boolean).join(" "));
  }

  /** @param {string} text */
  tellFonts(text) {
    if (this.fontState?.isConnected && !this.fonts.hidden) this.fontState.textContent = text; else this.notices.append(this.notice(text));
  }

  // ---- Building ----

  /** @param {boolean} dragging */
  show(dragging) {
    const {session} = this, {only, region, selected} = session, raw = only && session.raw(only);
    const key = session.drawing ? `drawing ${session.drawing.field ?? session.drawing.kind?.label}` : session.several ? `choosing ${selected.join()}` : region && region.id === null ? "page" : region || only ? `item ${only} ${raw && raw.voice}` : selected.length ? `several ${selected.join()}` : "page";
    if (key !== this.built) {
      this.built = key;
      this.controls = [];
      this.words = null;
      const scroll = this.element.scrollTop, listed = this.body.querySelector(".ed-items-list")?.scrollTop ?? 0, focused = document.activeElement?.getAttribute("data-item"), focus = this.root.contains(document.activeElement);
      this.body.replaceChildren(...(session.drawing ? this.buildDrawing() : key === "page" ? this.buildPage() : only && !session.several ? this.buildItem(only) : this.buildSeveral()));
      if (session.several) {
        const list = this.body.querySelector(".ed-items-list");
        if (list) list.scrollTop = listed;
        if (focus && focused) /** @type {HTMLElement | null} */ (this.body.querySelector(`[data-item="${CSS.escape(focused)}"]`))?.focus({preventScroll: true});
      }
      if (focus && !this.root.contains(document.activeElement)) this.body.querySelector("h2")?.focus({preventScroll: true});
      this.element.scrollTop = key.startsWith("item") ? 0 : scroll;
    }
    this.failure.hidden = !session.failure;
    this.failure.textContent = session.failure ? `Layout error: ${session.failure}` : "";
    if (!dragging) { this.bar.refresh(); this.showFonts(); }
    for (const {control, inside, slow} of this.controls) if (!(dragging && slow) && (!inside || inside.open)) control.refresh();
    this.showNotes();
  }

  /** @param {Control} control @param {HTMLDetailsElement | null} [inside] @param {boolean} [slow]  whether it can wait until a drag is over @returns {HTMLElement} */
  use(control, inside = null, slow = false) {
    this.controls.push({control, inside, slow});
    return control.node;
  }

  /** @param {string} name @param {string} title @param {boolean} open @returns {HTMLDetailsElement} */
  section(name, title, open) {
    const node = h("details", {class: "ed-section", "data-section": name, open: settings.get(`editor open ${name}`, open)}, h("summary", {}, title));
    node.addEventListener("toggle", () => {
      settings.set(`editor open ${name}`, node.open);
      if (node.open) for (const {control, inside} of this.controls) if (inside === node) control.refresh();
    });
    return node;
  }

  /** @param {string} title @param {string} [kind] */
  heading(title, kind) { return h("header", {class: "ed-heading"}, h("h2", {tabindex: "-1"}, title), kind && h("span", {class: "ed-hint"}, kind)); }

  buildDrawing() {
    const {session} = this, kind = session.drawing?.kind;
    if (kind) return [this.heading(kind.label), h("p", {}, "Click on the page to place it."), button({text: "Cancel", keys: "Esc", press: () => session.draw(null)})];
    const field = session.drawing?.field && session.fields.get(session.drawing.field);
    if (session.tracing) {
      const finish = button({text: "Finish", keys: "Enter", class: "button-main", press: () => finishTrace(session)});
      return [this.heading("Trace what's in front"),
        h("p", {}, "Drag around the part of the art that should be in front, or click to add one point at a time. Only the edge that crosses the lettering has to be exact."),
        h("div", {class: "ed-buttons"}, this.use({node: finish, refresh: () => { finish.disabled = session.trace.length < 3; }}), button({text: "Cancel", keys: "Esc", press: () => session.draw(null)}))];
    }
    return [this.heading(`Draw: ${(field && (REGION_NAMES[field.name] ?? field.label)) ?? ""}`), h("p", {}, "Drag on the page to draw a rectangle."), button({text: "Cancel", keys: "Esc", press: () => session.draw(null)})];
  }

  /** @param {string} id */
  buildItem(id) {
    const {session} = this, raw = session.raw(id), info = session.info.get(id);
    const voices = h("select", {class: "ed-select", "aria-label": "Kind", onchange: () => setVoice(session, id, voices.value)}, ...session.schema.voices.map(({name, label}) => h("option", {value: name}, label)));
    const kind = {node: h("div", {class: "ed-row", "data-field": "voice"}, h("span", {class: "ed-label"}, "Kind"), h("div", {class: "ed-inputs"}, voices)), refresh: () => { voices.value = session.raw(id).voice; }};
    const parts = [
      h("div", {class: "ed-top"}, button({text: "‹ All items", title: "Back to all items", keys: "Esc", press: () => session.select([])}), this.itemActions()),
      this.use(this.reverting()), this.use(this.copying()), this.use(kind), ...this.buildWords(id),
    ];
    if (info?.unsupported.length) parts.push(h("p", {class: "ed-hint"}, `Not shown in this preview: ${info.unsupported.join(", ")}.`));

    const applying = session.schema.fields.filter(field => field.scope === "item" && session.applies(field.name, raw.voice) && !["voice", "lines"].includes(field.name));
    const placed = new Set(SECTIONS.flatMap(({fields}) => fields));
    for (const {name, title, fields, open = false} of [...SECTIONS, {name: "other", title: "Other", fields: applying.map(field => field.name).filter(field => !placed.has(field))}]) {
      const here = fields.flatMap(wanted => applying.filter(field => field.name === wanted));
      if (!here.length) continue;
      const node = this.section(name, title, open);
      const shapes = SHAPES.filter(([field]) => here.some(other => other.name === field));
      if (shapes.length) node.append(this.use(this.shapes(id, shapes), node));
      if (name === "tail") node.append(this.use(tailButtons(session, id), node));
      const numbers = h("details", {class: "ed-more"}, h("summary", {}, "Exact positions"));
      for (const field of here.filter(other => !shapes.some(([shape]) => shape === other.name))) {
        const control = makeControl(contextFor(session, field, id));
        const place = name === "tail" && ["tail", "tails", "tail_from"].includes(field.name) ? numbers : node;
        place.append(this.use(name !== "tail" ? control : {node: control.node, refresh() { control.refresh(); if (field.name !== "tail" && field.name !== "tails") control.node.hidden = !tailUses(session, id); }}, node));
      }
      // A box only has a tail as a radio, and telepathy only with a frame around it.
      if (name === "tail") this.use({node, refresh: () => { const now = session.raw(id), shape = session.info.get(id)?.shape; node.hidden = !now.tail && ((shape === "box" && !now.radio) || shape === "none"); }});
      if (numbers.children.length > 1) node.append(this.use({node: numbers, refresh: () => { numbers.hidden = !tailUses(session, id); }}, node));
      parts.push(node);
    }
    if (session.readOnly) for (const node of parts) for (const input of node.querySelectorAll("input, select, textarea, button")) if (!input.closest(".ed-top")) input.disabled = true;
    // At the end, where they can come and go without moving the controls.
    parts.push(this.notes);
    return parts;
  }

  /** The buttons that work on whatever is selected. */
  itemActions() {
    const {session} = this;
    if (session.readOnly) return h("span");
    return h("div", {class: "ed-actions"},
      button({icon: "duplicate", title: "Duplicate", keys: "D", press: () => duplicate(session)}),
      button({icon: "back", title: "Send backward", keys: "[", press: () => reorder(session, -1)}),
      button({icon: "forward", title: "Bring forward", keys: "]", press: () => reorder(session, 1)}),
      button({icon: "remove", title: "Delete", keys: "Delete", class: "ed-danger", press: () => remove(session)}));
  }

  /** Discarding one's changes to the selection. @returns {Control} */
  reverting() {
    const {session} = this;
    const discard = button({text: session.selected.length > 1 ? "Discard changes to these" : "Discard changes to this", title: "Go back to the lettering in the file", press: () => revert(session, session.selected)});
    // It is there before the first change too. Otherwise it would push the other controls away from the pointer.
    return {node: h("div", {class: "ed-buttons"}, discard), refresh() {
      discard.parentElement.hidden = session.readOnly;
      discard.disabled = !session.selected.some(id => originalOf(session, id));
    }};
  }

  /** Copying and pasting, for those who don't know the keys. @returns {Control} */
  copying() {
    const {session} = this;
    const pasting = button({text: "Paste", title: "Paste the copied lettering", keys: "Ctrl+V", press: () => paste(session)});
    const styling = button({text: "Paste style", title: "Match the size, border, type and width of the copied item", keys: "Ctrl+Shift+V", press: () => pasteStyle(session)});
    const copying = button({text: "Copy", title: "Copy, to paste here or on another page", keys: "Ctrl+C", press: () => copy(session)});
    const node = h("div", {class: "ed-buttons ed-copying"}, copying, pasting, styling);
    return {node, refresh() {
      copying.hidden = styling.hidden = !session.selected.length;
      pasting.disabled = styling.disabled = !hasCopy() || session.readOnly;
      node.hidden = session.readOnly || (copying.hidden && !hasCopy());
    }};
  }

  /** @param {string} id @param {string[][]} shapes @returns {Control} */
  shapes(id, shapes) {
    const {session} = this;
    const group = choices("Shape", [{value: null, label: "Plain"}, ...shapes.map(([value, label]) => ({value, label}))], value => session.edit([id], Object.fromEntries(shapes.map(([name]) => [name, name === value || undefined]))));
    // Each button is the control of one field.
    for (const node of group.node.children) if (node.dataset.value) node.dataset.field = node.dataset.value;
    return {node: h("div", {class: "ed-row ed-wide"}, h("span", {class: "ed-label"}, "Shape"), h("div", {class: "ed-inputs"}, group.node)), refresh: () => group.press(shapes.find(([name]) => session.raw(id)[name])?.[0] ?? null)};
  }

  // ---- Words ----

  /** @param {string} id @returns {HTMLElement[]} */
  buildWords(id) {
    const {session} = this;
    const box = h("textarea", {class: "ed-words-box", rows: 3, spellcheck: "true", "data-field": "lines", "aria-label": "Text", placeholder: "Text", oninput: () => this.type(id, box.value), onblur: () => { if (!this.typed?.mistake) this.typed = null; session.show(false); }});
    this.words = box;
    const mistake = h("p", {class: "ed-mistake", role: "status"}), error = h("p", {class: "ed-mistake"}), said = h("p", {class: "ed-hint"});
    const bold = button({text: "Emphasize", title: "Emphasize selected words", keys: "Ctrl+B", press: () => this.emphasise()});
    // The selection in the text box has to survive the click.
    bold.addEventListener("mousedown", (/** @type {Event} */ event) => event.preventDefault());
    const splitting = button({text: "Split", title: "Split into two matching items, at the cursor or in the middle", keys: "X", press: () => this.split()});
    const red = button({text: "Red", title: "Make selected letters red", press: () => this.wrap("{", "}")});
    red.addEventListener("mousedown", (/** @type {Event} */ event) => event.preventDefault());
    const fewer = button({text: "−", title: "Fewer lines", press: () => setLines(session, id, (session.info.get(id)?.lines.length ?? 1) - 1)});
    const more = button({text: "+", title: "More lines", press: () => setLines(session, id, (session.info.get(id)?.lines.length ?? 1) + 1)});
    const count = h("output"), even = button({text: "Balance", title: "Balance line lengths", press: () => setLines(session, id, session.info.get(id)?.lines.length ?? 1)});
    const fix = button({text: "Fix line breaks", class: "button-main", press: () => session.edit([id], {breaks: session.info.get(id)?.suggestedBreaks})});
    const refresh = () => {
      const info = session.info.get(id), raw = session.raw(id);
      if (!info) return;
      const own = this.typed?.id === id && (this.typing || this.typed.mistake || this.typed.raw === raw) ? this.typed : null;
      if (!own) this.typed = null;
      const text = own?.text ?? info.lines.join("\n");
      if (box.value !== text) box.value = text;
      box.rows = Math.min(Math.max(2, text.split("\n").length), 12);
      mistake.textContent = own?.mistake ?? "";
      error.textContent = info.error ? `Can't render: ${info.error}` : "";
      fix.hidden = !info.suggestedBreaks || !info.error;
      said.textContent = raw.stands_for ? `Script: “${bare(raw.stands_for)}”` : raw.stands_for === "" ? "Not in the script" : "";
      bold.hidden = !markOf(raw.voice);
      red.hidden = raw.voice !== "scripture";
      splitting.disabled = info.lines.join(" ").split(/\s+/).length < 2;
      count.textContent = `${info.lines.length} ${info.lines.length === 1 ? "line" : "lines"}`;
      fewer.disabled = info.lines.length < 2;
      even.disabled = info.lines.length < 2;
      more.disabled = info.lines.length >= (raw.from ? info.scriptWords.length : info.lines.join(" ").split(/\s+/).length);
    };
    return [this.use({node: h("div", {class: "ed-wording"}, box, mistake, error, fix, h("div", {class: "ed-buttons"}, bold, red, h("span", {class: "ed-stepper"}, fewer, count, more), even, splitting), said), refresh}, null, true)];
  }

  /** @param {string} id @param {string} text */
  type(id, text) {
    const {session} = this, raw = session.raw(id), info = session.info.get(id);
    if (!info) return;
    const result = wordFields(raw, info, text, session.scriptLines);
    if (result.fields === undefined) {
      this.typed = {id, raw, text, mistake: result.mistake};
      return session.show(false);
    }
    // The text box keeps what was typed, such as a space at the end, for as long as the item says the same.
    this.typing = true;
    this.typed = {id, raw, text, mistake: null};
    session.edit([id], result.fields, "words");
    this.typing = false;
    this.typed = {id, raw: session.raw(id), text, mistake: null};
  }

  emphasise() {
    const {session, words} = this, {only} = session;
    if (!only || !words || !markOf(session.raw(only).voice)) return false;
    const {text, start, end} = emphasise(words.value, words.selectionStart, words.selectionEnd, session.raw(only).voice);
    this.type(only, text);
    words.focus();
    words.setSelectionRange(start, end);
    return true;
  }

  /** Split the selected item where the cursor is in its words. */
  split() {
    const {session, words} = this, {only} = session;
    if (!only || !words || session.readOnly || this.typed?.mistake) return false;
    const why = split(session, only, words.value, words.selectionStart);
    if (why) this.notices.append(this.notice(why));
    return true;
  }

  /** @param {string} before @param {string} after */
  wrap(before, after) {
    const {session, words} = this, {only} = session;
    if (!only || !words) return;
    const {selectionStart: start, selectionEnd: end, value} = words;
    if (start === end) return;
    this.type(only, value.slice(0, start) + before + value.slice(start, end) + after + value.slice(end));
    words.focus();
    words.setSelectionRange(start, end + 2);
  }

  /** Put the cursor in the words of the selected item. */
  editWords() {
    if (!this.words || this.session.readOnly) return false;
    this.words.focus();
    this.words.select();
    return true;
  }

  // ---- Several items ----

  buildSeveral() {
    const {session} = this, count = session.selected.length;
    const why = h("p", {class: "ed-hint"});
    const joining = button({icon: "join", text: "Join", title: "Merge balloons into one shape", keys: "J", class: "button-main", press: () => { if (join(session)) session.selectSeveral(false); }});
    const parting = button({icon: "unjoin", text: "Unjoin", title: "Separate joined balloons", keys: "U", press: () => unjoin(session)});
    const refresh = () => {
      why.textContent = joinTrouble(session) ?? "";
      joining.disabled = Boolean(joinTrouble(session));
      parting.disabled = !session.selected.some(id => session.raw(id).join);
    };
    const row = (/** @type {any[]} */ entries) => h("div", {class: "ed-buttons"}, ...entries.map(([name, title, press]) => button({icon: name, title, press})));
    const spread = row([["spreadAcross", "Distribute horizontally", () => distribute(session, 0)], ["spreadDown", "Distribute vertically", () => distribute(session, 1)]]);
    if (count < 3) for (const node of /** @type {Iterable<any>} */ (spread.children)) { node.disabled = true; node.title += " (needs three or more)"; }
    if (session.several && count < 2) return [this.heading("Select several"), h("p", {}, "Select items on the page or in this list."), this.notes, this.use(this.items(), null, true)];
    const parts = [
      this.heading(`${count} items`), h("div", {class: "ed-top"}, button({text: "‹ All items", title: "Back to all items", keys: "Esc", press: () => session.select([])}), this.itemActions()), this.use(this.reverting()), this.use(this.copying()),
      h("h3", {}, "Join"), this.use({node: h("div", {class: "ed-buttons"}, joining, parting), refresh}), why,
      ...(session.several ? [this.use(this.items(), null, true)] : []), h("h3", {}, "Align"),
      row([["alignLeft", "Align left", () => align(session, "left")], ["alignCentre", "Align center", () => align(session, "centre")], ["alignRight", "Align right", () => align(session, "right")],
        ["alignTop", "Align top", () => align(session, "top")], ["alignMiddle", "Align middle", () => align(session, "middle")], ["alignBottom", "Align bottom", () => align(session, "bottom")]]),
      spread, h("h3", {}, "Type"), ...["size", "lead", "tracking"].flatMap(name => this.sharedNumber(name)), this.notes,
    ];
    if (session.readOnly) for (const node of parts) for (const input of /** @type {NodeListOf<any>} */ (node.querySelectorAll("input, button"))) input.disabled = !input.closest(".ed-top");
    return parts;
  }

  /** A number for all of the selected items. @param {string} name @returns {HTMLElement[]} */
  sharedNumber(name) {
    const {session} = this, field = session.fields.get(name), ids = session.selected.filter(id => session.applies(name, session.raw(id).voice));
    if (!field || !ids.length) return [];
    const context = contextFor(session, field, ids[0]), value = (/** @type {string} */ id) => contextFor(session, field, id).shown();
    const mixed = () => ids.some(id => !same(value(id), value(ids[0])));
    const control = makeControl({
      ...context, shown: () => mixed() ? null : context.shown(), get: () => ids.map(id => session.raw(id)[name]).find(own => own !== undefined),
      set: (next, tag = name) => session.edit(ids, {[name]: next}, tag), attempt: next => session.try(new Map(ids.map(id => [id, {[name]: next}]))),
    });
    return [this.use({node: control.node, refresh() { control.refresh(); for (const input of control.node.querySelectorAll("input[type=number]")) input.setAttribute("placeholder", mixed() ? "Mixed" : ""); }})];
  }

  // ---- The page ----

  /** The list of everything on the page. @returns {Control} */
  items() {
    const {session} = this;
    const items = h("ol", {class: "ed-items-list"});
    const deletedWords = (/** @type {string} */ id) => {
      try { return bare(session.ask([id], session.original).items[0].lines.join(" ")); } catch { return ""; }
    };
    let key = "";
    const list = {node: items, refresh: () => {
      const kept = new Set(session.original.entries.map(({id}) => id));
      const troubled = new Set([...session.problems.flatMap(({ids}) => ids), ...[...session.info].flatMap(([id, info]) => info.error ? [id] : [])]);
      const entries = session.current.entries.map(({id, raw}) => ({id, voice: raw.voice, frame: raw.frame ?? "", words: bare((session.info.get(id)?.lines ?? raw.lines ?? []).join(" ")), trouble: troubled.has(id), edited: !kept.has(id) || Boolean(originalOf(session, id))}));
      const here = new Set(session.current.entries.map(({id}) => id)), deleted = session.readOnly ? [] : session.original.entries.filter(({id}) => !here.has(id));
      const now = JSON.stringify([entries, deleted]);
      if (now === key) return;
      key = now;
      items.replaceChildren(...entries.map(({id, voice, frame, words, trouble, edited}) => h("li", {}, h("button", {type: "button", class: "ed-item", "data-item": id, title: `${session.voice(voice)?.label ?? voice}: ${words}`, "aria-pressed": session.several ? String(session.selected.includes(id)) : null, onclick: () => session.several ? session.toggle(id) : session.select([id])},
        h("i", {class: "ed-swatch", "data-voice": voice, "data-frame": frame}), h("span", {}, words || "(no words)"), edited && h("small", {class: "ed-edited"}, "Edited"), trouble && h("b", {class: "ed-badge", title: "Has an error"}, "!")))),
        ...deleted.map(({id, raw}) => h("li", {class: "ed-deleted"}, h("span", {}, deletedWords(id) || raw.voice), h("small", {}, "Deleted"), button({text: "Restore", press: () => revert(session, [id])}))));
    }};
    return list;
  }

  buildPage() {
    const {session} = this;
    const parts = [this.heading("Lettering", ""), this.use(this.copying()), this.notes, this.use(this.items(), null, true)];

    const areas = this.section("areas", "Areas and script", session.showRegions);
    for (const field of session.schema.fields.filter(({scope}) => scope === "layout")) areas.append(this.use(makeControl(contextFor(session, field, null)), areas));
    const region = session.region && session.region.id === null;
    if (region) areas.open = true;
    const removing = button({icon: "remove", text: "Remove area", keys: "Delete", press: () => remove(session)});
    areas.append(this.use({node: removing, refresh: () => { removing.hidden = !session.region; }}, areas));
    parts.push(areas);
    if (session.readOnly) { for (const input of /** @type {NodeListOf<any>} */ (areas.querySelectorAll("input, textarea, button"))) input.disabled = true; return parts; }
    parts.push(this.buildCheckpoints());
    const keys = this.section("keys", "Keyboard shortcuts", false);
    keys.append(h("dl", {class: "ed-keys"}, ...KEYS.flatMap(([name, what]) => [h("dt", {}, name), h("dd", {}, what)])));
    parts.push(keys);
    return parts;
  }

  buildCheckpoints() {
    const {session, checkpoints} = this, node = this.section("checkpoints", "Checkpoints", false), list = h("ul", {class: "ed-checkpoints"});
    const clock = (/** @type {number} */ time) => new Date(time).toLocaleString([], {month: "short", day: "numeric", hour: "2-digit", minute: "2-digit"});
    node.append(h("div", {class: "ed-buttons"}, button({icon: "add", text: "Add checkpoint", title: "Save the current lettering", keys: "C", press: this.addCheckpoint})), this.use({node: list, refresh: () => {
      const {current} = session, now = {...current.page, items: current.entries.map(entry => entry.raw)};
      list.replaceChildren(...checkpoints.list.map((checkpoint, i) => h("li", {},
        h("button", {type: "button", class: "ed-item", title: "Restore this version", "aria-current": same(checkpoint.layout, now) ? "true" : null, onclick: () => this.restore(checkpoint)}, h("span", {}, checkpoint.name), h("small", {}, same(checkpoint.layout, now) ? "current" : i ? clock(checkpoint.time) : "from file")),
        i > 0 && button({icon: "remove", title: `Delete ${checkpoint.name}`, press: () => { checkpoints.remove(checkpoint); session.show(false); }}))));
    }}, node, true));
    return node;
  }

  // ---- What the engine says ----

  showNotes() {
    const {session} = this, mine = (/** @type {{ids: string[]}} */ {ids}) => !session.selected.length || ids.some(id => session.selected.includes(id));
    const once = (/** @type {{text: string, ids: string[]}[]} */ notes) => [...new Map(notes.filter(mine).map(note => [plainly(note.text) + note.ids, note])).values()];
    const problems = once(session.problems), advisories = once(session.advisories);
    const others = session.problems.filter(note => !mine(note)).length, key = JSON.stringify([problems, advisories, others, session.selected.length]);
    if (key === this.notesKey) return;
    this.notesKey = key;
    const line = (/** @type {{text: string, ids: string[]}} */ {text, ids}, /** @type {string} */ kind) => h("li", {class: kind}, ids.length && !ids.every(id => session.selected.includes(id)) ? h("button", {type: "button", title: "Select", onclick: () => session.select(ids)}, plainly(text)) : h("span", {}, plainly(text)));
    const parts = [];
    if (problems.length) parts.push(h("p", {class: "ed-verdict bad"}, `${problems.length} ${problems.length === 1 ? "error" : "errors"} (this page won't render)`), h("ul", {}, ...problems.map(note => line(note, "bad"))));
    else if (!session.selected.length && !session.failure) parts.push(h("p", {class: "ed-verdict good"}, "No errors"));
    if (advisories.length) {
      const open = Boolean(session.selected.length) || settings.get("editor open notes", false);
      parts.push(h("details", {open, ontoggle: (/** @type {any} */ {target}) => { if (!session.selected.length) settings.set("editor open notes", target.open); }}, h("summary", {}, `${advisories.length} ${advisories.length === 1 ? "warning" : "warnings"}`), h("ul", {}, ...advisories.map(note => line(note, "note")))));
    }
    if (others > 0) parts.push(h("button", {type: "button", class: "ed-others", onclick: () => session.select([])}, `${others} more ${others === 1 ? "error" : "errors"} on this page`));
    this.notes.replaceChildren(...parts);
  }
}

/** Say what the engine found the way a person would. It names items as letter_page.py does: speech 'HELLO'. @param {string} text */
function plainly(text) {
  const tidy = text.replace(/covers \([-\d., ]+\), which must stay clear/, "covers a keep-clear area").replace(/\b(speech|caption|voiceover|telepathy|uriel|sfx|verse|scripture|ring) (['"])(.*?)\2(?=[ :,]|$)/g, (_, _voice, _quote, words) => `“${bare(words)}”`);
  return tidy.charAt(0).toUpperCase() + tidy.slice(1);
}

