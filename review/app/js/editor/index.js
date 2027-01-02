// @ts-check
// The caption editor. It draws the lettering over the clean art and lets the user change everything that a layout can say.
//
//   session.js    what is being edited, and what the engine says about it
//   model.js      snapshots, undo and the list of changes against the file
//   canvas.js     draws the lettering and the handles; handles.js says where they are and what they do
//   pointer.js, keys.js, actions.js    what the user can do
//   panel.js, controls.js              the controls next to the page
//   wording.js    how words are written in an item; fonts.js loads the comic's own fonts
/** @import {Engine, LayoutEdit, Pane, Scene, Snapshot} from "./types.js" */
import {kinds} from "./actions.js";
import {Canvas} from "./canvas.js";
import {Checkpoints, restored} from "./checkpoints.js";
import {h} from "./dom.js";
import {onFonts, restoreFonts} from "./fonts.js";
import {blobHash} from "./hash.js";
import {makeKeys} from "./keys.js";
import {applyChanges, changesBetween, finder, mentioned, snapshotOf} from "./model.js";
import {Panel} from "./panel.js";
import {listen} from "./pointer.js";
import {Session} from "./session.js";
import {settings} from "../store.js";

export {KEYS} from "./panel.js";
export {blobHash};

const STYLES = new URL("../../css/editor.css", import.meta.url).href;

/**
 * @typedef {{destroy(): void, undo(): void, redo(): void, add(voice: string): void, discard(): void, readonly canUndo: boolean, readonly canRedo: boolean, handleKey(event: KeyboardEvent): boolean}} Editor
 *
 * @param {{pane: Pane, panel: HTMLElement, engine: Engine, page: any, details: any, draft: LayoutEdit | null,
 *   onChange: (edit: LayoutEdit | null) => void, readOnly?: boolean, local?: {fonts: string} | null}} options
 *   With "local", the comic's own fonts come from the server on this computer.
 * @returns {Editor}
 */
export function mountEditor({pane, panel: element, engine, page, details, draft, onChange, readOnly = false, local = null}) {
  if (![...document.styleSheets].some(sheet => sheet.href === STYLES) && !document.querySelector(`link[href="${STYLES}"]`)) document.head.append(h("link", {rel: "stylesheet", href: STYLES}));
  const text = /** @type {string | null} */ (details?.layoutAfter ?? details?.layoutBefore ?? null);
  /** @type {Snapshot | null} */ let original = null;
  try { original = text === null ? null : snapshotOf(JSON.parse(text)); } catch { /* It is said below. */ }
  if (text === null || !original) return nothing(element, text === null ? "This page has no layout file, so its lettering can't be edited." : "The layout file isn't valid JSON, so its lettering can't be edited.");

  const base = blobHash(text, (page.after ?? page.before)?.blob?.length ?? 40), path = page.layout?.path ?? draft?.path ?? "";
  const script = details.script ?? null;
  const session = new Session({engine, pane, script, original, steps: [original], readOnly});
  const names = nameItems(session);
  const {steps, notices: found} = openDraft(original, draft, base, names);
  const discard = () => {
    session.select([]);
    const before = session.current;
    session.commit(/** @type {Snapshot} */ (original));
    // If none of the edits fit the file any more, nothing on the page changes. They are still gone.
    if (session.current === before) session.committed();
  };
  /** @type {(string | import("./panel.js").Notice)[]} */
  const notices = found.map((text, i) => i || readOnly ? text : {text, label: "Discard my edits", press: discard});
  session.history.steps = steps;
  session.history.place = steps.length - 1;
  session.snapping = settings.get("editor snapping", true);

  const canvas = new Canvas(session), checkpoints = new Checkpoints(path, base, original);
  const addCheckpoint = () => {
    if (!checkpoints.add(session.current)) notices.push("Couldn't save the checkpoint. It will be lost when you leave this page.");
    session.show(false);
  };
  const panel = new Panel({
    element, session, checkpoints, addCheckpoint, notices: [...notices, ...(details.artAfter ? [] : ["This page has no clean art, so the old lettering is still visible underneath."])],
    restore: checkpoint => session.commit(restored(checkpoint, original, session.current)),
  });

  session.paint = (/** @type {Scene} */ scene, ids, whole) => canvas.paint(scene, ids, whole);
  session.show = dragging => {
    canvas.show(session.guides, session.marquee);
    pane.element.classList.toggle("ed-drawing", Boolean(session.drawing));
    panel.show(dragging);
  };
  session.committed = () => {
    const changes = changesBetween(original, session.current);
    if (!changes.length) return onChange(null);
    const about = Object.fromEntries([...new Set(mentioned(changes))].filter(i => names[i] !== undefined).map(i => [i, names[i]]));
    onChange({path, base, names: about, changes});
  };

  /** Show the finished page for a moment, to compare. @param {boolean} on */
  const compare = on => {
    pane.setPicture(on || !details.artAfter ? "finished" : "art");
    canvas.root.style.display = on ? "none" : "";
  };
  const stops = [
    listen(session, canvas, {editWords: () => panel.editWords()}),
    // Which handles fit depends on the zoom, so they are placed again after it changes.
    pane.onView(() => { if (canvas.zoomed()) { canvas.showRegions(); canvas.showHandles(); } }),
    onFonts(() => { session.measure(); session.show(false); }),
  ];
  compare(false);
  session.measure();
  session.show(false);
  restoreFonts(engine, {url: local?.fonts});

  return {
    destroy() {
      for (const stop of stops) stop();
      pane.suspendPan(false);
      pane.element.classList.remove("ed-drawing");
      canvas.remove();
      panel.remove();
      pane.setPicture("finished");
    },
    discard,
    undo: () => { session.travel(-1); },
    redo: () => { session.travel(1); },
    add(voice) {
      const kind = kinds(session).find(other => other.voice === voice);
      if (kind && !readOnly) session.draw({kind});
    },
    get canUndo() { return session.history.canUndo; },
    get canRedo() { return session.history.canRedo; },
    handleKey: makeKeys({session, canvas, panel, addCheckpoint, compare}),
  };
}

/**
 * Draws edited lettering, without the means to change it.
 * @param {{layer: SVGElement, height: number, engine: Engine, page: any, details: any, draft: LayoutEdit, local?: {fonts: string} | null}} options
 * @returns {() => void} stops following the fonts
 */
export function drawLettering({layer, height, engine, page, details, draft, local = null}) {
  const text = /** @type {string} */ (details.layoutAfter), original = snapshotOf(JSON.parse(text));
  const pane = /** @type {any} */ ({svg: layer, scale: 1, size: {height}, suspendPan() {}});
  const session = new Session({engine, pane, script: details.script ?? null, original, steps: [original], readOnly: true});
  const {steps} = openDraft(original, draft, blobHash(text, page.after?.blob?.length ?? 40), nameItems(session));
  session.history.steps = steps;
  session.history.place = steps.length - 1;
  const canvas = new Canvas(session);
  // Only the lettering itself: everything else is there to be clicked.
  canvas.root.replaceChildren(canvas.masks, canvas.items);
  session.paint = (/** @type {Scene} */ scene, ids, whole) => canvas.paint(scene, ids, whole);
  const stop = onFonts(() => session.measure());
  session.measure();
  restoreFonts(engine, {url: local?.fonts});
  return stop;
}

/** What each item of the file is, for people who read the changes and to find it again in a newer version. @param {Session} session @returns {string[]} */
function nameItems(session) {
  try {
    return session.ask(session.current.entries.map(({id}) => id)).items.map(({name}) => name);
  } catch { return []; }
}

/**
 * Take up edits that were made earlier. They may have been made on an older version of the file.
 * @param {Snapshot} original @param {LayoutEdit | null} draft @param {string} base @param {readonly string[]} names
 * @returns {{steps: Snapshot[], notices: string[]}}
 */
function openDraft(original, draft, base, names) {
  if (!draft?.changes?.length) return {steps: [original], notices: []};
  const old = draft.base !== base;
  const {snapshot, skipped} = applyChanges(original, draft.changes, old ? finder(draft.names ?? {}, names) : undefined, index => draft.names?.[index] ?? `item ${index + 1}`);
  const notices = !old ? [] : [`The lettering in the file changed since these edits were made. ${skipped.length ? `These could not be applied and were left out: ${skipped.join("; ")}.` : "They were reapplied to the new version."}`];
  if (!old && skipped.length) notices.push(`Some edits could not be applied and were left out: ${skipped.join("; ")}.`);
  return {steps: [original, snapshot], notices};
}

/** An editor for a page that can't be edited. @param {HTMLElement} element @param {string} why @returns {Editor} */
function nothing(element, why) {
  const note = h("p", {class: "ed-notice"}, why);
  element.append(note);
  return {destroy: () => note.remove(), undo() {}, redo() {}, add() {}, discard() {}, canUndo: false, canRedo: false, handleKey: () => false};
}
