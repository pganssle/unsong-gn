// @ts-check
// Dragging, clicking and drawing on the page, with a mouse, a finger or a pen.
//
// The editor's own shapes hear a press before the pane does. preventDefault() tells the viewer that the editor has taken
// it, so that it doesn't pan. Moves are only noted when they arrive and are worked out once for each frame.
/** @import {Box, Point, Snapshot} from "./types.js" */
/** @import {Region, Session} from "./session.js" */
/** @import {Handle, Modifiers, Subject} from "./handles.js" */
/** @import {Canvas} from "./canvas.js" */
/** @import {Guide, Lines} from "./snapping.js" */
import {addItem, addRegion, finishTrace, heldOnPage, placeRegion, unjoin} from "./actions.js";
import {h} from "./dom.js";
import {add, around, between, centre, minus, touches} from "./geometry.js";
import {LEAST_REGION, boxHandles, movedBy, reshaped} from "./handles.js";
import {linesFor, snapped} from "./snapping.js";

/** Kinds whose position is their top left corner. The position of the others is their centre. */
const CORNERED = new Set(["caption", "voiceover", "verse", "scripture"]);

/** @typedef {{each?(point: Point): void, move(point: Point, how: Modifiers): void, end?(moved: boolean): void, cancel?(): void}} Gesture */

/** @param {Session} session @param {Canvas} canvas @param {{editWords: () => void}} options @returns {() => void} a function that stops listening */
export function listen(session, canvas, {editWords}) {
  const {pane} = session, {element, svg} = pane;
  /** @type {(Gesture & {id: number, start: Point, from: Point, moved: boolean, coarse: boolean}) | null} */ let gesture = null;
  /** @type {PointerEvent | null} */ let latest = null;
  let frame = 0, spaceHeld = false;
  // Follows the pointer while the next click will place something.
  const carried = h("div", {class: "ed-carried", hidden: true});
  element.append(carried);
  const carry = (/** @type {PointerEvent} */ event) => {
    if (session.tracing && session.trace.length && !gesture) {
      session.hover = event.type === "pointerleave" || event.pointerType === "touch" ? null : pane.toPage(event);
      canvas.showOutlines([], null);
    }
    const kind = session.drawing?.kind, box = kind && element.getBoundingClientRect();
    carried.hidden = !kind || event.type === "pointerleave" || event.pointerType === "touch";
    if (!kind || !box) return;
    carried.textContent = kind.label;
    carried.style.transform = `translate(${event.clientX - box.left}px, ${event.clientY - box.top}px)${CORNERED.has(kind.voice) ? "" : " translate(-50%, -50%)"}`;
  };

  const work = () => {
    frame = 0;
    const event = latest;
    latest = null;
    if (!gesture || !event) return;
    gesture.move(pane.toPage(event), {free: event.ctrlKey || event.metaKey || !session.snapping, steady: event.shiftKey, centred: event.altKey});
  };

  /** @param {boolean} keep */
  const finish = keep => {
    if (!gesture) return;
    if (frame) { cancelAnimationFrame(frame); if (keep) work(); frame = 0; }
    const {moved, end, cancel} = gesture;
    gesture = null;
    latest = null;
    if (keep) end?.(moved);
    else { cancel?.(); session.drop(); session.show(false); }
  };

  /** @param {PointerEvent} event @param {Gesture} start */
  const begin = (event, start) => {
    event.preventDefault();
    // The text box would otherwise keep the arrow keys. The pane can have the focus itself.
    if (document.activeElement !== element) element.focus({preventScroll: true});
    element.setPointerCapture(event.pointerId);
    gesture = {...start, id: event.pointerId, start: pane.toPage(event), from: [event.clientX, event.clientY], moved: false, coarse: event.pointerType === "touch"};
  };

  /** Move the selected items together. @param {PointerEvent} event @param {string} pressed @returns {Gesture} */
  const moveItems = (event, pressed) => {
    const start = pane.toPage(event), before = session.history.current, ids = session.selected;
    const box = around(session.boxes(ids));
    /** @type {Lines | null} */ let lines = null;
    return {
      move(point, {free, steady}) {
        let by = minus(point, start);
        if (steady) by = Math.abs(by[0]) > Math.abs(by[1]) ? [by[0], 0] : [0, by[1]];
        /** @type {readonly Guide[]} */ let guides = [];
        if (!free) {
          lines ??= linesFor(session, ids);
          const [x0, y0, x1, y1] = [box[0] + by[0], box[1] + by[1], box[2] + by[0], box[3] + by[1]], now = /** @type {Box} */ ([x0, y0, x1, y1]);
          const result = snapped(lines, steady && !by[0] ? [] : [x0, centre(now)[0], x1], steady && !by[1] ? [] : [y0, centre(now)[1], y1], now, pane.scale);
          by = add(by, result.by);
          ({guides} = result);
        }
        by = heldOnPage(session, box, by);
        session.guides = guides;
        session.try(new Map(before.entries.filter(({id}) => ids.includes(id)).map(({id, raw}) => [id, movedBy(raw, by)])));
      },
      end(moved) {
        session.guides = [];
        if (moved) return session.keep();
        // A click on one of several selected items selects only that one.
        if (ids.length > 1) session.select([pressed]); else session.show(false);
      },
      cancel() { session.guides = []; },
    };
  };

  /** @param {Handle} handle @param {PointerEvent} event @returns {Gesture | null} */
  const moveHandle = (handle, event) => {
    const id = session.only, info = id && session.info.get(id), start = pane.toPage(event);
    if (!id || !info) return null;
    /** @type {Subject} */ const subject = {id, raw: session.raw(id), info};
    return {
      move(point, how) {
        const fields = handle.drag(subject, point, start, how);
        // A tail whose tip is on its base has no direction, and can't be drawn.
        if (fields && Object.values(fields).flat(2).every(value => typeof value !== "number" || Number.isFinite(value))) session.try(new Map([[id, fields]]));
      },
      end() { session.keep(); session.show(false); },
    };
  };

  /** @param {Region} region @param {string | null} name  of the handle, or null for the whole rectangle @param {PointerEvent} event @returns {Gesture | null} */
  const moveRegion = (region, name, event) => {
    const box = session.regionBox(region), start = pane.toPage(event);
    if (!box) return null;
    const way = name ? boxHandles(box, Infinity).find(handle => handle.name === name)?.way ?? null : null;
    return {
      move(point) {
        const fields = session.regionFields(region, reshaped(session, box, way, minus(point, start)));
        if (region.id !== null) session.try(new Map([[region.id, fields]])); else session.tryPage(fields);
      },
      end() { session.keep(); session.show(false); },
    };
  };

  /** Drag out a rectangle. @param {PointerEvent} event @param {(box: Box | null, at: Point) => void} done @param {(box: Box) => void} [during] @returns {Gesture} */
  const drawBox = (event, done, during) => {
    const start = pane.toPage(event);
    /** @type {Box | null} */ let box = null;
    return {
      move(point) {
        box = /** @type {Box} */ (between(start, point).map(Math.round));
        session.marquee = box;
        during?.(box);
        session.show(true);
      },
      end() {
        session.marquee = null;
        done(box && box[2] - box[0] >= LEAST_REGION && box[3] - box[1] >= LEAST_REGION ? box : null, start);
      },
      cancel() { session.marquee = null; },
    };
  };

  /** Trace a shape: a drag draws its outline, and each click adds a point. @param {PointerEvent} event @returns {Gesture} */
  const traceShape = event => {
    const start = pane.toPage(event), before = session.trace, near = (event.pointerType === "touch" ? 22 : 10) / pane.scale;
    const far = (/** @type {Point} */ a, /** @type {Point} */ b) => Math.hypot(...minus(a, b));
    const closes = before.length > 2 && far(start, before[0]) < near;
    session.hover = null;
    if (!closes) session.trace = [...before, start];
    session.show(true);
    return {
      // Every move counts here, and not only the last one in each frame.
      each(point) { if (!closes && far(point, session.trace[session.trace.length - 1]) * pane.scale > 2) session.trace = [...session.trace, point]; },
      move() { session.show(true); },
      end(moved) {
        // A drag from the start is a whole outline. Something shorter was meant as a click.
        const reach = Math.max(...session.trace.map(point => far(point, start)));
        const outlined = moved && !before.length && reach > 2 * near;
        if (!before.length && !outlined) session.trace = [start];
        if (!((closes || outlined) && finishTrace(session))) session.show(false);
      },
      cancel() { session.trace = before; },
    };
  };

  const onPress = (/** @type {PointerEvent} */ event) => {
    if (gesture) {
      // A second finger means that the user wants to zoom, not to drag.
      if (event.pointerId !== gesture.id) finish(false);
      return;
    }
    if (event.button !== 0 || spaceHeld || session.readOnly && !event.target) return;
    const target = /** @type {Element} */ (event.target), many = event.shiftKey || event.ctrlKey || event.metaKey;
    if (session.drawing) {
      const {field, id, kind} = session.drawing;
      if (session.tracing) return begin(event, traceShape(event));
      if (kind) {
        const at = pane.toPage(event);
        begin(event, {move() {}, end() {
          carried.hidden = true;
          session.draw(null);
          addItem(session, kind.voice, kind.fields, at);
          editWords();
        }});
        return;
      }
      begin(event, drawBox(event, (box, at) => box ? placeRegion(session, field, id, box) : addRegion(session, field, id, at)));
      return;
    }
    if (target.closest?.(".ed-link")) {
      event.preventDefault();
      unjoin(session);
      return;
    }
    const name = target.closest?.("[data-handle]")?.getAttribute("data-handle");
    if (name && svg.contains(target)) {
      session.handle = name;
      const handle = canvas.current.find(other => other.name === name);
      const start = session.region ? moveRegion(session.region, name, event) : handle && moveHandle(handle, event);
      if (start) { begin(event, start); session.show(false); }
      return;
    }
    const id = target.closest?.("[data-id]")?.getAttribute("data-id");
    if (id && svg.contains(target)) {
      if (many) {
        event.preventDefault();
        element.focus({preventScroll: true});
        return session.toggle(id);
      }
      if (session.several) {
        // Only on release, because the first finger of a pinch may land on an item.
        begin(event, {move() {}, end(moved) { if (!moved) session.toggle(id); }});
        return;
      }
      // While its points are being moved, a slip shouldn't move the item.
      if (session.shape !== null && session.only === id) return event.preventDefault();
      if (!session.selected.includes(id) || session.region) session.select([id]); else session.handle = "body";
      if (!session.readOnly) begin(event, moveItems(event, id)); else event.preventDefault();
      return;
    }
    const region = !session.several && target.closest?.("[data-region]")?.getAttribute("data-region");
    if (region && svg.contains(target)) {
      const chosen = /** @type {Region} */ (JSON.parse(region));
      session.selectRegion(chosen);
      const start = !session.readOnly && moveRegion(chosen, null, event);
      if (start) begin(event, start); else event.preventDefault();
      return;
    }
    if (many) {
      // Select everything that the rectangle touches, on top of what is selected already.
      const before = session.selected;
      begin(event, drawBox(event, () => session.show(false), box => {
        session.region = null;
        session.selected = [...new Set([...before, ...session.current.entries.filter(entry => { const info = session.info.get(entry.id); return info && touches(info.box, box); }).map(entry => entry.id)])];
      }));
      return;
    }
    pressed = [event.clientX, event.clientY];
  };

  /** Where the page itself was pressed. If the pointer doesn't move, that lets go of the selection. @type {Point | null} */
  let pressed = null;

  const onMove = (/** @type {PointerEvent} */ event) => {
    if (!gesture || event.pointerId !== gesture.id) return;
    const far = Math.hypot(event.clientX - gesture.from[0], event.clientY - gesture.from[1]);
    if (!gesture.moved && far < (gesture.coarse ? 8 : 3)) return;
    gesture.moved = true;
    if (gesture.each) for (const part of event.getCoalescedEvents?.() ?? [event]) gesture.each(pane.toPage(part));
    latest = event;
    frame ||= requestAnimationFrame(work);
  };

  const onRelease = (/** @type {PointerEvent} */ event) => {
    if (gesture && event.pointerId === gesture.id) return finish(true);
    if (pressed && Math.hypot(event.clientX - pressed[0], event.clientY - pressed[1]) < 4 && !session.several && (session.selected.length || session.region)) session.select([]);
    pressed = null;
  };

  const onCancel = (/** @type {PointerEvent} */ event) => { if (gesture?.id === event.pointerId) finish(false); pressed = null; };
  const onLost = (/** @type {PointerEvent} */ event) => { if (gesture?.id === event.pointerId) finish(true); };
  const onDouble = (/** @type {MouseEvent} */ event) => {
    if (session.tracing) {
      event.preventDefault();
      finishTrace(session);
      return;
    }
    if (!/** @type {Element} */ (event.target).closest?.("[data-id], [data-handle], [data-region]")) return;
    event.preventDefault();  // the viewer would zoom
    if (session.only && !session.region) editWords();
  };
  const onSpace = (/** @type {KeyboardEvent} */ event) => { if (event.key === " ") spaceHeld = event.type === "keydown"; };

  // The capture phase comes before the viewer's own listener, on the pane as well as on the shapes in it.
  const listeners = /** @type {[EventTarget, string, any, boolean][]} */ ([
    [element, "pointerdown", onPress, true], [element, "pointermove", onMove, false], [element, "pointerup", onRelease, false],
    [element, "pointermove", carry, false], [element, "pointerleave", carry, false], [element, "pointercancel", onCancel, false], [element, "lostpointercapture", onLost, false], [element, "dblclick", onDouble, true],
    [window, "keydown", onSpace, true], [window, "keyup", onSpace, true],
  ]);
  for (const [target, type, listener, capture] of listeners) target.addEventListener(type, listener, capture);
  session.cancel = () => { const busy = Boolean(gesture); finish(false); return busy; };
  return () => {
    finish(false);
    carried.remove();
    for (const [target, type, listener, capture] of listeners) target.removeEventListener(type, listener, capture);
  };
}
