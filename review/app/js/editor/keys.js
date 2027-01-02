// @ts-check
// The keys of the editor. The viewer asks here first while the editor is open, so anything that isn't ours has to be let through.
/** @import {Point} from "./types.js" */
/** @import {Session} from "./session.js" */
/** @import {Canvas} from "./canvas.js" */
/** @import {Panel} from "./panel.js" */
import {settings as viewer} from "../store.js";
import {addItem, addTail, editShape, finishTrace, join, nudge, remove, reorder, step, straighten, turn, unjoin} from "./actions.js";
import {copy, duplicate, paste, pasteStyle} from "./copying.js";

const ARROWS = /** @type {Record<string, Point>} */ ({ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1]});

/** @param {{session: Session, canvas: Canvas, panel: Panel, addCheckpoint: () => void, compare: (on: boolean) => void}} parts @returns {(event: KeyboardEvent) => boolean} whether the key was used */
export function makeKeys({session, canvas, panel, addCheckpoint, compare}) {
  const chosen = () => session.selected.length > 0 || Boolean(session.region);

  /** Stop what is going on, one step at a time. */
  const escape = () => {
    if (session.cancel()) return true;
    if (session.drawing) { session.draw(null); return true; }
    if (session.several) { session.selectSeveral(false); return true; }
    if (session.shape !== null) { editShape(session, null); return true; }
    if (!chosen()) return false;
    session.select([]);
    return true;
  };

  /** Give the arrow keys to the next handle, so that everything that can be dragged can also be done with keys. */
  const nextHandle = () => {
    const names = ["body", ...canvas.current.map(({name}) => name)];
    if (names.length < 2) return false;
    session.handle = names[(names.indexOf(session.handle) + 1) % names.length];
    session.show(false);
    return true;
  };

  /** Delete what is selected, or the last point of a shape that is being traced. */
  const erase = () => {
    if (session.tracing) { session.trace = session.trace.slice(0, -1); session.show(false); return true; }
    return chosen() && (remove(session), true);
  };

  /** @type {Record<string, () => boolean | void>} */
  const plain = {
    Escape: escape, Delete: erase, Backspace: erase, Enter: () => {
      if (session.tracing) { finishTrace(session); return true; }
      const kind = session.drawing?.kind;
      if (!kind) return panel.editWords();
      session.draw(null);
      addItem(session, kind.voice, kind.fields);
      return panel.editWords();
    },
    n: () => { addItem(session, "speech"); panel.editWords(); return true; },
    d: () => session.selected.length > 0 && (duplicate(session), true),
    x: () => panel.split(),
    j: () => session.selected.length > 1 && (join(session), true), u: () => unjoin(session), s: () => straighten(session), h: nextHandle,
    t: () => Boolean(session.only && session.applies("tail", session.raw(session.only).voice)) && (addTail(session, /** @type {string} */ (session.only)), true),
    "[": () => session.selected.length > 0 && (reorder(session, -1), true), "]": () => session.selected.length > 0 && (reorder(session, 1), true),
    "{": () => session.selected.length > 0 && (reorder(session, -1, true), true), "}": () => session.selected.length > 0 && (reorder(session, 1, true), true),
    ",": () => turn(session, 1), ".": () => turn(session, -1), "<": () => turn(session, 15), ">": () => turn(session, -15),
    r: () => { session.showRegions = !session.showRegions; if (!session.showRegions) session.region = null; session.show(false); return true; },
    c: () => { addCheckpoint(); return true; },
  };

  return event => {
    const target = event.target instanceof Element ? event.target : null, key = event.key.length === 1 ? event.key.toLowerCase() : event.key;
    if (event.type !== "keydown" || event.defaultPrevented) return false;
    const writing = Boolean(target?.matches("textarea, select, input:not([type=checkbox], [type=range], [type=file])")), inPanel = panel.root.contains(target);
    const used = (() => {
      if (event.ctrlKey || event.metaKey) {
        if (session.readOnly) return false;
        // Typing makes edits here too, so undoing is always ours and never the text box's own.
        if (key === "z") return (inPanel || !writing) && (session.travel(event.shiftKey ? 1 : -1), true);
        if (key === "y") return (inPanel || !writing) && (session.travel(1), true);
        if (key === "b") return panel.emphasise();
        if (key === "Enter") return (inPanel || !writing) && panel.split();
        if (!writing && getSelection()?.isCollapsed !== false) {
          if (key === "c") return copy(session);
          if (key === "x") return copy(session) && (remove(session), true);
          if (key === "v") return event.shiftKey ? pasteStyle(session) : paste(session);
        }
        if (key === "a" && !writing) { session.select(session.current.entries.map(({id}) => id)); return true; }
        return false;
      }
      if (writing) {
        if (key !== "Escape" || !inPanel) return false;
        /** @type {HTMLElement} */ (target).blur();
        session.pane.element.focus({preventScroll: true});
        return true;
      }
      if (event.altKey) return false;
      // Keys that a focused control needs for itself.
      if (inPanel && (key === "Enter" || key === " " || key === "Tab" || (ARROWS[key] && target?.matches("input")))) return false;
      if (key === "Tab") return session.pane.element.contains(target) && step(session, event.shiftKey ? -1 : 1);
      if (session.readOnly) return key === "Escape" && escape();
      // Some people switch single keys off, because speech input or a slip of the hand sets them off.
      if (key.length === 1 && viewer.get("shortcuts", "on") === "off") return false;
      if (key === "f") {
        if (!event.repeat) {
          compare(true);
          window.addEventListener("keyup", () => compare(false), {once: true});
        }
        return true;
      }
      if (ARROWS[key]) return nudge(session, /** @type {Point} */ (ARROWS[key].map(v => v * (event.shiftKey ? 10 : 1))));
      return Boolean(plain[event.shiftKey && key.length === 1 ? event.key : key]?.());
    })();
    if (used) event.preventDefault();
    return Boolean(used);
  };
}
