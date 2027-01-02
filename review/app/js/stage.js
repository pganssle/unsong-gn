// @ts-check
// The stage shows the two versions of a page, and owns zooming and panning.
//
// Both panes always have the same size and the same view, so one transform serves both.
// While the view moves, that transform is the only thing that changes; everything that has
// to be drawn again (sharp edges, the full-size picture) waits until it stops.

/** @import {Point, Side, Box} from "./types.js" */

import { h, s } from "./dom.js";
import { PAGE_WIDTH, clamp } from "./geometry.js";
import { getImage, isReady, loadFull } from "./images.js";

const MARGIN = 12;
const MOST_ZOOM = 6;
const SETTLE = 140;

/**
 * @typedef {{pointerMove: (pane: Pane, event: PointerEvent) => void, end: (event: PointerEvent, moved: boolean) => void, cancel: () => void}} Drag
 * @typedef {"side" | "single" | "swipe" | "overlay" | "difference"} Mode
 * @typedef {"width" | "page" | "actual" | null} Fit
 * @typedef {{url: string, full: string, height: number}} Source
 */

/** One of the two views of the page. The editor and the markup tools get this to work on. */
export class Pane {
  /** @param {Stage} stage @param {string} label */
  constructor(stage, label) {
    this.stage = stage;
    this.before = h("div", { class: "picture" });
    this.after = h("div", { class: "picture" });
    this.canvas = h("canvas", { class: "difference", hidden: true });
    /** Edited lettering, shown under the marks while commenting. @type {SVGSVGElement} */
    this.lettering = s("svg", { class: "drawing" });
    this.marks = s("g", { class: "layer-marks" });
    this.regions = s("g", { class: "layer-regions" });
    /** The editor's own group. @type {SVGGElement} */
    this.svg = s("g", { class: "layer-editor" });
    this.root = s("svg", { class: "drawing" }, this.regions, this.marks, this.svg);
    this.world = h("div", { class: "world" }, this.before, this.after, this.lettering, this.canvas, this.root);
    this.badge = h("span", { class: "badge" });
    /** @type {HTMLElement} */
    this.element = h("div", { class: "pane", role: "group", tabindex: "0", "aria-label": label }, this.world);
    /** @type {Side[]} which versions this pane shows */
    this.sides = [];
    this.size = { width: PAGE_WIDTH, height: 3072 };
    this.rect = new DOMRect();
    this.drawnScale = 0;
  }

  get scale() {
    return this.stage.view.scale;
  }

  /** @param {{clientX: number, clientY: number}} event @returns {Point} */
  toPage(event) {
    const { x, y, scale } = this.stage.view;
    return [(event.clientX - this.rect.left - x) / scale, (event.clientY - this.rect.top - y) / scale];
  }

  /** @param {() => void} callback @returns {() => void} */
  onView(callback) {
    return this.stage.onView(callback);
  }

  /** @param {"finished" | "art" | null} what */
  setPicture(what) {
    this.stage.setAfterPicture(what);
  }

  /** @param {boolean} suspended */
  suspendPan(suspended) {
    this.stage.suspended = suspended;
  }
}

export class Stage {
  constructor() {
    this.view = { scale: 0.3, x: 0, y: 0 };
    /** @type {Fit} */
    this.fit = "page";
    /** The last fit that was asked for. @type {Exclude<Fit, null>} */
    this.preferred = "page";
    this.panes = [new Pane(this, "Before"), new Pane(this, "After")];
    this.divider = h(
      "div",
      { class: "divider", role: "slider", tabindex: "0", "aria-label": "Swipe divider", "aria-valuemin": 0, "aria-valuemax": 100, hidden: true },
      h("span", null),
    );
    this.panes[1].element.append(this.divider);
    this.element = h("div", { class: "panes" }, ...this.panes.map((pane) => pane.element));
    this.suspended = false;
    /** Gives a drag to the current tool, or null to pan. @type {(pane: Pane, event: PointerEvent) => Drag | null} */
    this.startDrag = () => null;
    /** @type {(pane: Pane | null, event: PointerEvent) => void} */
    this.hover = () => {};
    /** Whether something took a double click. @type {(pane: Pane, event: MouseEvent, target: Element | null) => boolean} */
    this.doubleClick = () => false;
    /** @type {"auto" | "zoom" | "pan"} */
    this.wheel = "auto";
    this.spaceHeld = false;

    /** @type {{before: Source | null, after: Source | null}} */
    this.sources = { before: null, after: null };
    /** What the editor wants under the lettering. @type {Source | null} */
    this.art = null;
    this.useArt = false;
    /** The picture under edited lettering, while that is shown for commenting. @type {Source | null} */
    this.edited = null;
    /** Older versions to show instead. @type {{before: Source | null, after: Source | null}} */
    this.replaced = { before: null, after: null };
    /** @type {{mode: Mode, side: Side, flipped: boolean, blend: number}} */
    this.shown = { mode: "side", side: "after", flipped: false, blend: 0.5 };
    this.swipe = PAGE_WIDTH / 2;
    /** @type {Set<() => void>} */
    this.viewListeners = new Set();
    /** @type {() => void} */
    this.onSettle = () => {};
    /** @type {(text: string) => void} */
    this.onError = () => {};
    this.page = 0;
    /** @type {Map<string, {cancel: () => void, image: HTMLImageElement | null}>} */
    this.fulls = new Map();
    /** @type {number | undefined} */
    this.timer = undefined;
    this.frame = 0;
    this.moving = false;

    new ResizeObserver(() => this.measure()).observe(this.element);
    this.listen();
  }

  // Pictures

  /** The mode in use: a page without a counterpart is simply shown. */
  get mode() {
    return this.sources.before && this.sources.after ? this.shown.mode : "single";
  }

  /** The one version that is visible in a single view. @returns {Side} */
  get side() {
    if (!this.sources.before) return "after";
    if (!this.sources.after) return "before";
    const flipped = this.shown.flipped ? !(this.shown.side === "before") : this.shown.side === "before";
    return flipped ? "before" : "after";
  }

  get height() {
    return Math.max(this.sources.before?.height ?? 0, this.sources.after?.height ?? 0) || 3072;
  }

  /**
   * Goes to another page.
   * @param {{before: Source | null, after: Source | null}} sources
   */
  setPage(sources) {
    this.page += 1;
    this.sources = sources;
    this.art = null;
    this.useArt = false;
    this.edited = null;
    this.replaced = { before: null, after: null };
    this.dropFulls();
    // Zooming in is for one page; how a page fits is for all of them.
    this.fit = this.preferred;
    this.view.y = MARGIN;
    for (const pane of this.panes) {
      pane.size.height = this.height;
      for (const drawing of [pane.root, pane.lettering]) drawing.setAttribute("viewBox", `0 0 ${PAGE_WIDTH} ${this.height}`);
      pane.world.style.height = `${this.height}px`;
      pane.canvas.hidden = true;
    }
    this.setDivider(PAGE_WIDTH / 2);
    this.arrange();
    this.measure();
    // Shown even if the size of the stage and so the view stay as they were.
    this.settleSoon();
  }

  /** @param {Partial<Stage["shown"]>} change */
  show(change) {
    const before = this.mode;
    Object.assign(this.shown, change);
    this.arrange();
    // One pane or two is another width for each, which the observer of the whole stage doesn't see.
    if (this.mode !== before) this.measure();
  }

  /** @param {Source | null} art */
  setArt(art) {
    this.art = art;
    this.setAfterPicture(this.useArt ? "art" : "finished");
  }

  /** @param {"finished" | "art" | null} what */
  setAfterPicture(what) {
    this.useArt = what === "art" && this.art !== null;
    this.dropFulls();
    this.arrange();
    this.settleSoon();
  }

  /** Puts edited lettering over this picture, or shows the finished page again. @param {Source | null} source */
  setEdited(source) {
    if (source === this.edited) return;
    this.edited = source;
    this.dropFulls();
    this.arrange();
    this.settleSoon();
  }

  /** Whether the edited lettering is on view. The differences and older versions are about finished pages. */
  get showsEdits() {
    return this.edited !== null && !this.useArt && !this.replaced.after && this.mode !== "difference";
  }

  /** Shows another picture for one side for a while, or the usual one again. @param {Side} side @param {Source | null} source */
  replace(side, source) {
    this.replaced[side] = source;
    this.dropFulls();
    this.arrange();
    this.settleSoon();
  }

  /** What is shown for a side. @param {Side} side */
  pictureOf(side) {
    if (side === "after" && this.useArt) return this.art;
    if (side === "after" && this.showsEdits) return this.edited;
    return this.replaced[side] ?? this.sources[side];
  }

  /** Puts the right pictures into the panes. */
  arrange() {
    const [left, right] = this.panes;
    const mode = this.mode;
    const before = this.pictureOf("before");
    const after = this.pictureOf("after");
    const side = this.side;
    const flip = this.shown.flipped;
    this.element.dataset.mode = mode;
    left.element.hidden = mode !== "side";
    left.sides = ["before"];
    right.sides = mode === "single" ? [side] : mode === "side" ? [flip ? "before" : "after"] : ["before", "after"];
    this.fill(left.before, mode === "side" ? before : null, "before");
    this.fill(right.before, before, "before", mode === "side");
    this.fill(right.after, after, "after");

    // Both stay in place and only the upper one's opacity changes, so that flipping is immediate.
    const top = right.after.style;
    const onlyBefore = right.sides.length === 1 && right.sides[0] === "before";
    top.opacity = onlyBefore ? "0" : mode === "overlay" ? String(this.shown.blend) : "1";
    top.clipPath = mode === "swipe" ? `inset(0 0 0 ${this.swipe}px)` : "none";
    right.lettering.style.display = this.showsEdits ? "" : "none";
    right.lettering.style.opacity = top.opacity;
    right.lettering.style.clipPath = top.clipPath;
    right.canvas.hidden = mode !== "difference" || !right.canvas.dataset.ready;
    this.divider.hidden = mode !== "swipe";
    right.svg.style.display = onlyBefore ? "none" : "";
    right.element.setAttribute("aria-label", { side: "After", single: side === "before" ? "Before" : "After" }[/** @type {string} */ (mode)] ?? "Before and after");
  }

  /**
   * @param {HTMLElement} slot @param {Source | null} source @param {Side} side
   * @param {boolean} [copy] whether the picture is on the page a second time
   */
  fill(slot, source, side, copy = false) {
    const url = source?.url ?? "";
    if (slot.dataset.url === url) return;
    slot.dataset.url = url;
    const page = this.page;
    // Another picture of the same page can stand in until the new one is there. Another page can't.
    if (!source || slot.dataset.page !== String(page)) slot.replaceChildren();
    slot.dataset.page = String(page);
    if (!source) return;
    slot.style.height = `${source.height}px`;
    const put = (/** @type {HTMLImageElement} */ image) => {
      if (page !== this.page || slot.dataset.url !== url) return;
      let element = image;
      if (copy || (image.parentElement && image.parentElement !== slot)) {
        element = /** @type {HTMLImageElement} */ (image.cloneNode());
      }
      slot.classList.remove("loading");
      slot.replaceChildren(element, ...slot.querySelectorAll(".full"));
    };
    slot.classList.toggle("loading", !isReady(url) && !slot.childElementCount);
    getImage(url).then(put, () => {
      if (page !== this.page || slot.dataset.url !== url) return;
      slot.classList.remove("loading");
      slot.replaceChildren(h("p", { class: "picture-error" }, `Couldn't load the ${side} image.`));
      // So that coming back to the page tries again.
      slot.dataset.url = "failed";
    });
  }

  /** Puts the highlighted differences over the page. @param {ImageBitmap | null} bitmap */
  setDifference(bitmap) {
    const { canvas } = this.panes[1];
    if (bitmap) {
      canvas.width = bitmap.width;
      canvas.height = bitmap.height;
      canvas.getContext("bitmaprenderer")?.transferFromImageBitmap(bitmap);
      canvas.dataset.ready = "true";
    } else {
      delete canvas.dataset.ready;
    }
    canvas.hidden = this.mode !== "difference" || !bitmap;
  }

  /** Loads the PNG once the preview has fewer pixels than the screen. */
  sharpen() {
    const pixels = this.view.scale * PAGE_WIDTH * devicePixelRatio;
    for (const pane of this.panes) {
      if (pane.element.hidden) continue;
      for (const side of /** @type {Side[]} */ (["before", "after"])) {
        const slot = pane[side];
        const source = this.pictureOf(side);
        const image = slot.querySelector("img");
        if (!source || source.full === source.url || !pane.sides.includes(side) || !image?.naturalWidth) continue;
        if (pixels < image.naturalWidth * 1.15) continue;
        const key = `${this.panes.indexOf(pane)}${side}`;
        if (this.fulls.has(key)) continue;
        const { ready, cancel } = loadFull(source.full);
        const entry = { cancel, image: /** @type {HTMLImageElement | null} */ (null) };
        this.fulls.set(key, entry);
        ready.then(
          (full) => {
            if (this.fulls.get(key) !== entry) return;
            entry.image = full;
            full.classList.add("full");
            // It is decoded already, so it covers the preview without a flash.
            slot.append(full);
          },
          () => {
            // Leaving the page also ends up here. A real failure isn't tried again until the next page.
            if (this.fulls.get(key) === entry) this.onError("Couldn't load the full-resolution image; showing the preview instead.");
          },
        );
      }
    }
  }

  dropFulls() {
    for (const { cancel, image } of this.fulls.values()) {
      cancel();
      image?.remove();
    }
    this.fulls.clear();
  }

  // The view

  measure() {
    for (const pane of this.panes) {
      if (!pane.element.hidden) pane.rect = pane.element.getBoundingClientRect();
    }
    if (this.fit) this.setFit(this.fit);
    else this.setView(this.view);
  }

  /** The size of a pane. */
  get room() {
    return this.panes[1].rect;
  }

  /** @param {Fit} fit */
  scaleOf(fit) {
    const { width, height } = this.room;
    if (fit === "actual") return 1 / devicePixelRatio;
    const byWidth = Math.max(width - 2 * MARGIN, 40) / PAGE_WIDTH;
    return fit === "width" ? byWidth : Math.min(byWidth, Math.max(height - 2 * MARGIN, 40) / this.height);
  }

  /** @param {Fit} fit */
  setFit(fit) {
    const scale = this.scaleOf(fit);
    if (fit === "actual") this.zoomTo(scale);
    else this.setView({ scale, x: 0, y: this.fit === fit && fit === "width" ? this.view.y : MARGIN });
    this.fit = fit;
    if (fit) this.preferred = fit;
  }

  /**
   * Zooms so that the point under the pointer stays there.
   * @param {number} scale
   * @param {number} [px] in the pane
   * @param {number} [py]
   */
  zoomTo(scale, px = this.room.width / 2, py = this.room.height / 2) {
    const { view } = this;
    const next = clamp(scale, this.scaleOf("page") / 2, MOST_ZOOM);
    this.setView({ scale: next, x: px - ((px - view.x) * next) / view.scale, y: py - ((py - view.y) * next) / view.scale });
    this.fit = null;
  }

  /** @param {number} dx @param {number} dy */
  pan(dx, dy) {
    const { x, y } = this.view;
    this.setView({ ...this.view, x: x + dx, y: y + dy });
    // A page that fits doesn't move, and should go on fitting when the window changes.
    if (this.fit === "page" && (this.view.x !== x || this.view.y !== y)) this.fit = null;
  }

  /** Brings a part of the page into view, zooming only as far as needed. @param {Box} box @param {boolean} [closer] */
  reveal(box, closer = false) {
    const { width, height } = this.room;
    const boxWidth = Math.max(box[2] - box[0], 1);
    const boxHeight = Math.max(box[3] - box[1], 1);
    const most = Math.min((width * 0.6) / boxWidth, (height * 0.6) / boxHeight);
    let { scale } = this.view;
    if (closer) scale = clamp(most, this.scaleOf("page"), Math.max(this.scaleOf("page") * 2.5, this.view.scale));
    const { x, y } = this.view;
    const inside = box[0] * scale + x > 0 && box[1] * scale + y > 0 && box[2] * scale + x < width && box[3] * scale + y < height;
    if (inside && scale === this.view.scale) return;
    this.setView({ scale, x: width / 2 - ((box[0] + box[2]) / 2) * scale, y: height / 2 - ((box[1] + box[3]) / 2) * scale });
    this.fit = null;
  }

  /** @param {{scale: number, x: number, y: number}} view */
  setView({ scale, x, y }) {
    const { width, height } = this.room;
    // A page that fits is centred, and one that doesn't can't be pushed out of sight.
    const place = (/** @type {number} */ at, /** @type {number} */ size, /** @type {number} */ room) =>
      size + 2 * MARGIN <= room ? (room - size) / 2 : clamp(at, room - size - MARGIN, MARGIN);
    this.view = { scale, x: place(x, PAGE_WIDTH * scale, width), y: place(y, this.height * scale, height) };
    if (!this.moving) {
      this.moving = true;
      this.element.classList.add("moving");
    }
    this.frame ||= requestAnimationFrame(() => this.draw());
    this.settleSoon();
  }

  draw() {
    this.frame = 0;
    const { scale, x, y } = this.view;
    const transform = `translate(${x}px, ${y}px) scale(${scale})`;
    for (const pane of this.panes) {
      pane.world.style.transform = transform;
      // Lines, handles and numbers keep their size on the screen by way of this.
      if (pane.drawnScale !== scale) {
        pane.root.style.setProperty("--px", String(1 / scale));
        pane.drawnScale = scale;
      }
    }
    if (this.mode === "swipe") this.divider.style.transform = `translateX(${this.swipe * scale + x}px)`;
    for (const listener of this.viewListeners) listener();
  }

  settleSoon() {
    clearTimeout(this.timer);
    this.timer = window.setTimeout(() => this.settle(), SETTLE);
  }

  settle() {
    this.moving = false;
    // Letting go of the layers makes the browser draw them again at the new size, and sharply.
    this.element.classList.remove("moving");
    if (this.mode === "swipe") {
      // The divider moves with the page, but it has to stay within reach.
      const { scale, x } = this.view;
      const visible = clamp(this.swipe, Math.max(0, -x / scale), Math.min(PAGE_WIDTH, (this.room.width - x) / scale));
      if (visible !== this.swipe) this.setDivider(visible);
    }
    this.sharpen();
    this.onSettle();
  }

  /** @param {() => void} callback */
  onView(callback) {
    this.viewListeners.add(callback);
    return () => void this.viewListeners.delete(callback);
  }

  /** @param {number} at in page pixels */
  setDivider(at) {
    this.swipe = clamp(at, 0, PAGE_WIDTH);
    if (this.mode !== "swipe") return;
    const { after, lettering } = this.panes[1];
    after.style.clipPath = lettering.style.clipPath = `inset(0 0 0 ${this.swipe}px)`;
    this.divider.style.transform = `translateX(${this.swipe * this.view.scale + this.view.x}px)`;
    this.divider.setAttribute("aria-valuenow", String(Math.round((this.swipe / PAGE_WIDTH) * 100)));
  }

  /** The version at a point of a pane. @param {Pane} pane @param {Point} point @returns {Side} */
  sideAt(pane, point) {
    if (pane.sides.length === 1) return pane.sides[0];
    return this.mode === "swipe" && point[0] < this.swipe ? "before" : "after";
  }

  // Pointers

  listen() {
    /** @type {Map<number, PointerEvent>} */
    const pointers = new Map();
    /** @type {{drag: Drag | null, pane: Pane, x: number, y: number, startX: number, startY: number, moved: boolean} | null} */
    let gesture = null;
    /** @type {{distance: number, x: number, y: number} | null} */
    let pinch = null;

    const fingers = () => {
      const [a, b] = [...pointers.values()];
      return { distance: Math.hypot(a.clientX - b.clientX, a.clientY - b.clientY), x: (a.clientX + b.clientX) / 2, y: (a.clientY + b.clientY) / 2 };
    };

    const finish = (/** @type {PointerEvent} */ event, /** @type {boolean} */ cancelled) => {
      if (!pointers.delete(event.pointerId)) return;
      if (pinch) {
        pinch = null;
        // The finger that is left goes on panning, and never draws.
        const [rest] = pointers.values();
        gesture = rest && gesture ? { ...gesture, drag: null, x: rest.clientX, y: rest.clientY } : null;
        return;
      }
      if (gesture?.drag) {
        if (cancelled) gesture.drag.cancel();
        else gesture.drag.end(event, gesture.moved);
      }
      gesture = null;
      this.element.classList.remove("panning");
    };

    for (const pane of this.panes) {
      const { element } = pane;
      element.addEventListener("pointerdown", (event) => {
        // The editor takes what it wants first, and says so.
        if (event.defaultPrevented || this.suspended || event.button > 1) return;
        pane.rect = element.getBoundingClientRect();
        pointers.set(event.pointerId, event);
        element.setPointerCapture(event.pointerId);
        if (pointers.size === 2) {
          gesture?.drag?.cancel();
          if (gesture) gesture.drag = null;
          pinch = fingers();
          return;
        }
        if (pointers.size > 2) return;
        const pan = event.button === 1 || this.spaceHeld;
        if (pan) event.preventDefault();
        const drag = pan ? null : this.startDrag(pane, event);
        gesture = { drag, pane, x: event.clientX, y: event.clientY, startX: event.clientX, startY: event.clientY, moved: false };
        if (!drag) this.element.classList.add("panning");
      });
      element.addEventListener("pointermove", (event) => {
        if (!pointers.has(event.pointerId)) {
          this.hover(pane, event);
          return;
        }
        pointers.set(event.pointerId, event);
        if (pinch) {
          const now = fingers();
          const { rect } = gesture?.pane ?? pane;
          this.pan(now.x - pinch.x, now.y - pinch.y);
          this.zoomTo((this.view.scale * now.distance) / Math.max(pinch.distance, 1), now.x - rect.left, now.y - rect.top);
          pinch = now;
          return;
        }
        if (!gesture || this.suspended) return;
        // A shaky click isn't a drag.
        if (Math.hypot(event.clientX - gesture.startX, event.clientY - gesture.startY) > (event.pointerType === "mouse" ? 3 : 8)) gesture.moved = true;
        if (gesture.drag) gesture.drag.pointerMove(pane, event);
        else if (gesture.moved) this.pan(event.clientX - gesture.x, event.clientY - gesture.y);
        gesture.x = event.clientX;
        gesture.y = event.clientY;
      });
      element.addEventListener("pointerup", (event) => finish(event, false));
      element.addEventListener("pointercancel", (event) => finish(event, true));
      element.addEventListener("pointerleave", (event) => {
        if (!pointers.size) this.hover(null, event);
      });
      element.addEventListener("dblclick", (event) => {
        // The pointer is captured, so the event itself doesn't know what is under it.
        if (event.defaultPrevented || this.doubleClick(pane, event, document.elementFromPoint(event.clientX, event.clientY))) return;
        const at = [event.clientX - pane.rect.left, event.clientY - pane.rect.top];
        if (this.fit === "page") this.zoomTo(Math.max(this.scaleOf("width"), this.view.scale * 2), at[0], at[1]);
        else this.setFit("page");
      });
      element.addEventListener("wheel", (event) => this.wheeled(pane, event), { passive: false });
    }

    // The divider is a slider of its own, on top of the pane.
    this.divider.addEventListener("pointerdown", (/** @type {PointerEvent} */ event) => {
      event.stopPropagation();
      this.divider.setPointerCapture(event.pointerId);
    });
    this.divider.addEventListener("pointermove", (/** @type {PointerEvent} */ event) => {
      if (this.divider.hasPointerCapture(event.pointerId)) this.setDivider(this.panes[1].toPage(event)[0]);
    });
    this.divider.addEventListener("keydown", (/** @type {KeyboardEvent} */ event) => {
      const step = { ArrowLeft: -40, ArrowRight: 40, Home: -PAGE_WIDTH, End: PAGE_WIDTH }[event.key];
      if (!step) return;
      event.preventDefault();
      event.stopPropagation();
      this.setDivider(this.swipe + step * (event.shiftKey ? 5 : 1));
    });
  }

  /** @param {Pane} pane @param {WheelEvent} event */
  wheeled(pane, event) {
    event.preventDefault();
    const unit = event.deltaMode === 1 ? 32 : event.deltaMode === 2 ? this.room.height : 1;
    const dx = event.deltaX * unit;
    const dy = event.deltaY * unit;
    // A pinch on a trackpad arrives as a wheel with Ctrl. A mouse wheel moves in big steps straight
    // down, and has nothing to pan sideways with, so there zooming is what helps; two fingers pan.
    const mouse = event.deltaMode !== 0 || (event.deltaX === 0 && Math.abs(event.deltaY) >= 50 && Math.abs(/** @type {any} */ (event).wheelDeltaY ?? 120) % 120 === 0);
    const zoom = event.ctrlKey || event.metaKey || this.wheel === "zoom" || (this.wheel === "auto" && mouse && !event.shiftKey);
    if (zoom) {
      const speed = event.ctrlKey && !mouse ? 0.01 : 0.0018;
      this.zoomTo(this.view.scale * Math.exp(-clamp(dy, -240, 240) * speed), event.clientX - pane.rect.left, event.clientY - pane.rect.top);
    } else if (event.shiftKey && !dx) this.pan(-dy, 0);
    else this.pan(-dx, -dy);
  }
}
