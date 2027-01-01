// @ts-check
// Draws the marks on the pages, and lets the reviewer make, move and delete them.

/** @import {Mark, Point, Side, Colour, Comment, Page, Guest, Box} from "./types.js" */
/** @import {Pane, Stage, Drag} from "./stage.js" */
/** @import {Store} from "./store.js" */

import { h, s } from "./dom.js";
import { PAGE_WIDTH, bounds, boxOf, clamp, mapPoints, moveMark, onPage, resizeMark, simplify, strokePath } from "./geometry.js";
import { placedComments } from "./store.js";
import { LINE, PAD, layoutOf, placeText, reworded, sized } from "./textbox.js";

/** @typedef {"select" | Mark["type"]} Tool */
/** @typedef {{comment: string, index: number}} Selection */

/** @type {readonly Colour[]} */
export const COLOURS = ["red", "yellow", "green", "blue", "magenta", "white"];

/** Which corner or edge a handle moves: for each of x0, y0, x1, y1, whether it follows. */
const HANDLES = /** @type {const} */ ([
  [1, 1, 0, 0, "nwse"], [0, 1, 0, 0, "ns"], [0, 1, 1, 0, "nesw"], [0, 0, 1, 0, "ew"],
  [0, 0, 1, 1, "nwse"], [0, 0, 0, 1, "ns"], [1, 0, 0, 1, "nesw"], [1, 0, 0, 0, "ew"],
]);

export class Markup {
  /** @param {Stage} stage @param {Store} store */
  constructor(stage, store) {
    this.stage = stage;
    this.store = store;
    /** @type {Page | null} */
    this.page = null;
    /** @type {Tool} */
    this.tool = "select";
    /** @type {Colour} */
    this.colour = "red";
    /** @type {string | null} the comment that is highlighted */
    this.active = null;
    /** @type {Selection | null} */
    this.selection = null;
    /** The next mark goes to this comment instead of a new one. @type {string | null} */
    this.addTo = null;
    /** @type {readonly Guest[]} */
    this.guests = [];
    this.hidden = false;
    this.disabled = false;
    /** What is being drawn. @type {{side: Side, mark: Mark, comment?: string, index?: number} | null} */
    this.draft = null;
    /** A box or line that was begun with a click and ends with the next one. @type {{side: Side, start: Point, mark: Mark} | null} */
    this.pending = null;
    /** @type {HTMLTextAreaElement | null} */
    this.input = null;
    this.frame = 0;

    /** The outlines of a page's panels, as far as they are known. @type {(page: Page, side: Side) => Promise<readonly Box[]>} */
    this.getPanels = async () => [];
    /** @type {(id: string, isNew: boolean) => void} */
    this.onSelect = () => {};
    /** @type {() => void} */
    this.onTool = () => {};

    stage.startDrag = (pane, event) => this.startDrag(pane, event);
    stage.hover = (pane, event) => this.hover(pane, event);
    stage.doubleClick = (pane, _, target) => {
      if (this.disabled || this.tool !== "select") return !this.disabled;
      const shape = /** @type {SVGElement | null} */ (target?.closest(".own[data-comment]") ?? null);
      if (!shape) return false;
      this.select(shape.dataset.comment ?? null, Number(shape.dataset.index));
      return this.editSelectedText(pane);
    };
  }

  /** @param {Tool} tool */
  setTool(tool) {
    this.commitText();
    this.pending = null;
    this.draft = null;
    this.tool = tool;
    this.stage.element.dataset.tool = tool;
    this.onTool();
    this.draw();
  }

  /** @param {Colour} colour */
  setColour(colour) {
    this.colour = colour;
    const { selection } = this;
    // With a mark selected, the colour is meant for it.
    if (selection && this.page) this.editMark(selection, (mark) => ({ ...mark, colour }));
    this.onTool();
  }

  /** @param {Page} page */
  setPage(page) {
    this.commitText();
    this.page = page;
    this.selection = null;
    this.active = null;
    this.addTo = null;
    this.pending = null;
    this.draft = null;
    this.draw();
  }

  /** @param {string | null} id @param {number | null} [index] */
  select(id, index = null) {
    this.active = id;
    this.selection = id !== null && index !== null ? { comment: id, index } : null;
    this.draw();
  }

  get comments() {
    return this.page ? placedComments(this.store.page(this.page), this.page) : [];
  }

  /** @param {Selection} at @returns {{comment: Comment, mark: Mark} | null} */
  find(at) {
    const comment = this.comments.find((each) => each.id === at.comment);
    const mark = comment?.marks[at.index];
    return comment && mark ? { comment, mark } : null;
  }

  /** @param {Selection} at @param {(mark: Mark) => Mark} change @param {string | null} [tag] */
  editMark(at, change, tag = null) {
    if (!this.page) return;
    this.store.editComment(this.page, at.comment, (comment) => ({ ...comment, marks: comment.marks.map((mark, index) => (index === at.index ? change(mark) : mark)) }), tag);
  }

  // Drawing

  draw() {
    this.frame ||= requestAnimationFrame(() => {
      this.frame = 0;
      this.drawNow();
    });
  }

  drawNow() {
    for (const pane of this.stage.panes) {
      if (pane.element.hidden) continue;
      /** @type {SVGElement[]} */
      const marks = [];
      if (!this.hidden && this.page) {
        for (const guest of this.guests) {
          if (!guest.shown) continue;
          placedComments(guest.review.pages[this.page.id], this.page).forEach((comment, index) => {
            if (pane.sides.includes(comment.side)) marks.push(...this.drawComment(comment, `${guest.tag}${index + 1}`, true));
          });
        }
        this.comments.forEach((comment, index) => {
          if (pane.sides.includes(comment.side)) marks.push(...this.drawComment(comment, String(index + 1), false));
        });
      }
      const { draft } = this;
      if (draft && draft.comment === undefined && pane.sides.includes(draft.side)) marks.push(drawMark(draft.mark, "mark draft"));
      const selected = this.selection && this.find(this.selection);
      if (selected && !this.hidden && !this.disabled && pane.sides.includes(selected.comment.side)) marks.push(this.drawHandles(this.current(selected.comment, selected.mark)));
      pane.marks.replaceChildren(...marks);
    }
  }

  /** The mark as it is during a drag. @param {Comment} comment @param {Mark} mark */
  current(comment, mark) {
    const { draft } = this;
    const now = draft?.comment === comment.id && comment.marks[draft.index ?? -1] === mark ? draft.mark : mark;
    return now.type === "text" ? sized(now) : now;
  }

  /** @param {Comment} comment @param {string} number @param {boolean} guest @returns {SVGElement[]} */
  drawComment(comment, number, guest) {
    const classes = `mark ${guest ? "guest" : "own"} ${comment.id === this.active ? "active" : ""} ${comment.resolved ? "resolved" : ""}`;
    const elements = comment.marks.map((mark, index) => {
      const element = drawMark(this.current(comment, mark), classes);
      element.dataset.comment = comment.id;
      element.dataset.index = String(index);
      return element;
    });
    if (comment.marks.length) {
      const first = this.current(comment, comment.marks[0]);
      const label = s("g", { class: `number ${classes} ${first.colour}`, "data-comment": comment.id, "data-index": 0 });
      const width = 10 + 7 * number.length;
      const [x, y] = anchor(first);
      place(label, x, y);
      const [dx, dy] = first.type === "pin" ? [-width / 2, -29] : first.type === "text" ? [-width / 2, -15] : [-width / 2, -9];
      label.append(s("rect", { x: dx, y: dy, width, height: 18, rx: 9 }), s("text", { x: dx + width / 2, y: dy + 13 }));
      /** @type {Element} */ (label.lastChild).textContent = number;
      elements.push(label);
    }
    return elements;
  }

  /** @param {Mark} mark */
  drawHandles(mark) {
    const group = s("g", { class: "handles" });
    const add = (/** @type {Point} */ [x, y], /** @type {string} */ name, /** @type {string} */ cursor) => {
      const handle = s("g", { class: `handle ${cursor}`, "data-handle": name }, s("rect", { class: "reach", x: -12, y: -12, width: 24, height: 24 }), s("rect", { x: -5, y: -5, width: 10, height: 10, rx: 1.5 }), s("title", {}));
      /** @type {Element} */ (handle.lastChild).textContent = cursor === "move" ? "Drag to move this end" : "Drag to resize";
      place(handle, x, y);
      group.append(handle);
    };
    if (mark.type === "arrow" || mark.type === "line") {
      add(mark.from, "from", "move");
      add(mark.to, "to", "move");
    } else if (mark.type !== "pin") {
      const [x0, y0, x1, y1] = bounds(mark);
      group.append(s("rect", { class: "outline", x: x0, y: y0, width: x1 - x0, height: y1 - y0 }));
      HANDLES.forEach(([left, top, right, bottom, cursor], index) => {
        add([left ? x0 : right ? x1 : (x0 + x1) / 2, top ? y0 : bottom ? y1 : (y0 + y1) / 2], String(index), cursor);
      });
    }
    return group;
  }

  // Pointers

  /** @param {Pane | null} pane @param {PointerEvent} event */
  hover(pane, event) {
    if (this.pending && pane) {
      this.draft = { side: this.pending.side, mark: stretch(this.pending.mark, this.pending.start, onPage(pane.toPage(event), pane.size.height), event.shiftKey) };
      this.draw();
    }
    const target = event.target instanceof Element ? /** @type {SVGElement | null} */ (event.target.closest("[data-comment]")) : null;
    this.onHover(pane ? (target?.dataset.comment ?? null) : null);
  }

  /** @type {(id: string | null) => void} */
  onHover = () => {};

  /** @param {Pane} pane @param {PointerEvent} event @returns {Drag | null} */
  startDrag(pane, event) {
    this.commitText();
    if (this.disabled || !this.page) return null;
    // The handles of the selected mark work with every tool.
    if (event.target instanceof Element && event.target.closest("[data-handle]")) return this.startSelecting(pane, event);
    return this.tool === "select" ? this.startSelecting(pane, event) : this.startDrawing(pane, event, this.tool);
  }

  /** @param {Pane} pane @param {PointerEvent} event @returns {Drag | null} */
  startSelecting(pane, event) {
    const target = event.target instanceof Element ? event.target : null;
    const { height } = pane.size;
    const start = pane.toPage(event);
    const handle = /** @type {SVGElement | null} */ (target?.closest("[data-handle]") ?? null);
    const shape = /** @type {SVGElement | null} */ (target?.closest("[data-comment]") ?? null);

    if (!handle && !shape) {
      return {
        pointerMove: (_, move) => {
          this.stage.element.classList.add("panning");
          this.stage.pan(move.clientX - event.clientX, move.clientY - event.clientY);
          event = move;
        },
        // A click inside a box or circle selects it. Anywhere else it clears the selection.
        end: (_, moved) => {
          if (moved) return;
          const inside = this.around(pane, start);
          this.select(inside?.comment ?? null, inside?.index ?? null);
          this.onSelect(inside?.comment ?? "", false);
        },
        cancel: () => {},
      };
    }
    if (shape && !handle) {
      const id = shape.dataset.comment ?? "";
      const own = this.comments.some((comment) => comment.id === id);
      this.select(id, own ? Number(shape.dataset.index) : null);
      this.onSelect(id, false);
      if (!own) return { pointerMove: () => {}, end: () => {}, cancel: () => {} };
    }
    const { selection } = this;
    const found = selection && this.find(selection);
    if (!selection || !found) return null;
    const { comment } = found;
    const mark = this.current(comment, found.mark);
    const change = (/** @type {Point} */ at, /** @type {boolean} */ straight) => {
      if (!handle) return moveMark(mark, at[0] - start[0], at[1] - start[1], height);
      return dragHandle(mark, handle.dataset.handle ?? "", onPage(at, height), straight);
    };
    /** @type {Mark | null} */
    let result = null;
    let dragged = false;
    return {
      pointerMove: (_, move) => {
        dragged ||= Math.hypot(move.clientX - event.clientX, move.clientY - event.clientY) > 3;
        if (!dragged) return;
        result = change(pane.toPage(move), move.shiftKey);
        this.draft = { side: comment.side, mark: result, comment: comment.id, index: selection.index };
        this.draw();
      },
      end: () => {
        this.draft = null;
        if (result) this.editMark(selection, () => /** @type {Mark} */ (result));
        this.draw();
      },
      cancel: () => {
        this.draft = null;
        this.draw();
      },
    };
  }

  /** The smallest of one's own boxes and circles around a point. @param {Pane} pane @param {Point} point @returns {Selection | null} */
  around(pane, [x, y]) {
    if (this.hidden) return null;
    const found = this.comments.flatMap((comment) => (pane.sides.includes(comment.side) ? comment.marks.flatMap((mark, index) => {
      if (mark.type !== "box" && mark.type !== "ellipse") return [];
      const [x0, y0, x1, y1] = mark.box;
      return x0 <= x && x <= x1 && y0 <= y && y <= y1 ? [{ comment: comment.id, index, area: (x1 - x0) * (y1 - y0) }] : [];
    }) : []));
    return found.sort((a, b) => a.area - b.area)[0] ?? null;
  }

  /** @param {Pane} pane @param {PointerEvent} event @param {Exclude<Tool, "select">} tool @returns {Drag} */
  startDrawing(pane, event, tool) {
    event.preventDefault();
    const { height } = pane.size;
    const start = onPage(pane.toPage(event), height);
    const side = this.stage.sideAt(pane, start);
    const { colour, pending } = this;
    if (pending) {
      // The second click of a box made without dragging.
      this.pending = null;
      const mark = stretch(pending.mark, pending.start, start, event.shiftKey);
      return { pointerMove: () => {}, end: () => this.finish(pending.side, mark, event.shiftKey), cancel: () => this.forget() };
    }
    if (tool === "pin") return { pointerMove: () => {}, end: () => this.finish(side, { type: "pin", at: start, colour }, event.shiftKey), cancel: () => {} };
    if (tool === "text") return { pointerMove: () => {}, end: () => this.writeText(pane, side, start, null), cancel: () => {} };
    if (tool === "pen") {
      /** @type {Point[]} */
      const points = [start];
      this.draft = { side, mark: { type: "pen", points, colour } };
      this.draw();
      return {
        pointerMove: (_, move) => {
          // The browser hands over several positions at once; a quick stroke needs them all.
          const events = move.getCoalescedEvents?.() ?? [];
          for (const each of events.length ? events : [move]) points.push(onPage(pane.toPage(each), height));
          this.draw();
        },
        end: (up) => {
          // Half a pixel on the screen can't be seen, at whatever zoom it was drawn.
          this.finish(side, { type: "pen", points: simplify(points, Math.max(0.8 / pane.scale, 1)), colour }, up.shiftKey);
        },
        cancel: () => this.forget(),
      };
    }
    /** @type {Mark} */
    const mark = tool === "box" || tool === "ellipse" ? { type: tool, box: [...start, ...start], colour } : { type: tool, from: start, to: start, colour };
    this.draft = { side, mark };
    return {
      pointerMove: (_, move) => {
        this.draft = { side, mark: stretch(mark, start, onPage(pane.toPage(move), height), move.shiftKey) };
        this.draw();
      },
      end: (_, moved) => {
        if (moved && this.draft) this.finish(side, this.draft.mark, false);
        else this.pending = { side, start, mark };
      },
      cancel: () => this.forget(),
    };
  }

  forget() {
    this.draft = null;
    this.pending = null;
    this.draw();
  }

  /**
   * Adds a finished mark to a comment, usually a new one.
   * @param {Side} side @param {Mark} mark @param {boolean} join
   */
  finish(side, mark, join) {
    this.draft = null;
    const { page } = this;
    if (!page) return;
    // Back to selecting, so the new mark can be moved and resized. The pen goes on, for the next stroke.
    if (mark.type !== "pen" && this.tool !== "select") this.setTool("select");
    const active = this.comments.find((comment) => comment.id === (this.addTo ?? this.active));
    // Writing by hand takes several strokes, and they are one remark.
    const scribbling = mark.type === "pen" && active && !active.text && active.marks.length > 0 && active.marks.every((each) => each.type === "pen");
    if (active && active.side === side && (this.addTo || join || scribbling)) {
      this.addTo = null;
      this.store.editComment(page, active.id, (comment) => ({ ...comment, marks: [...comment.marks, mark] }));
      this.select(active.id, active.marks.length);
      this.onSelect(active.id, !scribbling);
      return;
    }
    this.addTo = null;
    const id = this.store.addComment(page, { side, marks: [mark] });
    this.select(id, 0);
    // With the pen, another stroke may follow, so the keyboard isn't taken over yet.
    this.onSelect(id, mark.type !== "pen" && mark.type !== "text");
  }

  // Text on the page

  /** @param {Pane} pane @param {Side} side @param {Point} at @param {Selection | null} existing */
  writeText(pane, side, at, existing) {
    this.commitText();
    const old = existing && this.find(existing);
    const before = old?.mark.type === "text" ? sized(old.mark) : null;
    const { colour } = before ?? this;
    const input = h("textarea", { class: `page-text ${colour}`, rows: 1, "aria-label": "Text on the page", placeholder: "Text" });
    input.value = before?.text ?? "";
    // New text is as large as the rest of the tool on the screen, whatever the zoom is.
    const font = clamp(15 / this.stage.view.scale, 24, 110);
    /** @type {Box} */
    let room = [0, 0, PAGE_WIDTH, pane.size.height];
    const marked = (/** @type {string} */ text) => before ? reworded(before, text, room)
      : /** @type {import("./textbox.js").SizedText} */ ({ type: "text", text, colour, ...placeText(text, [at[0], at[1] - 0.6 * font], room, font) });
    const coarse = matchMedia("(pointer: coarse)").matches;
    const follow = () => {
      const { scale, x, y } = this.stage.view;
      const mark = marked(input.value.trim() ? input.value.trimEnd() : "Text");
      input.style.transform = `translate(${mark.at[0] * scale + x}px, ${mark.at[1] * scale + y}px)`;
      // Phones zoom in on fields with small text, so there it only takes its real size afterwards.
      if (coarse) return;
      const size = layoutOf(mark).font * scale;
      // A new line that is still empty needs room too.
      const empty = /\n*$/.exec(input.value)?.[0].length ?? 0;
      Object.assign(input.style, {
        fontSize: `${size}px`, padding: `${PAD[1] * size}px ${PAD[0] * size}px`,
        width: `${mark.size[0] * scale + 4}px`, height: `${(mark.size[1] * scale) + 3 + empty * LINE * size}px`,
      });
    };
    follow();
    const stop = this.stage.onView(follow);
    input.addEventListener("input", follow);
    if (this.page) {
      this.getPanels(this.page, side).then((panels) => {
        room = panels.filter(([x0, y0, x1, y1]) => x0 <= at[0] && at[0] <= x1 && y0 <= at[1] && at[1] <= y1)
          .sort((a, b) => (a[2] - a[0]) * (a[3] - a[1]) - (b[2] - b[0]) * (b[3] - b[1]))[0] ?? room;
        if (this.input === input) follow();
      }, () => {});
    }
    this.input = input;
    const commit = (/** @type {boolean} */ keep) => {
      if (this.input !== input) return;
      this.input = null;
      stop();
      const text = input.value.trim();
      input.remove();
      if (!keep || !this.page) return;
      if (existing) {
        if (text) this.editMark(existing, () => marked(text));
        else this.removeSelected();
      } else if (text) this.finish(side, marked(text), false);
    };
    this.finishText = () => commit(true);
    input.addEventListener("keydown", (/** @type {KeyboardEvent} */ event) => {
      event.stopPropagation();
      if (event.key === "Enter" && !event.shiftKey) {
        event.preventDefault();
        commit(true);
        pane.element.focus();
      } else if (event.key === "Escape") {
        commit(false);
        pane.element.focus();
      }
    });
    input.addEventListener("pointerdown", (/** @type {PointerEvent} */ event) => event.stopPropagation());
    input.addEventListener("blur", () => commit(true));
    pane.element.append(input);
    input.focus({ preventScroll: true });
  }

  /** Goes back to writing the selected text. @param {Pane} [pane] */
  editSelectedText(pane) {
    const { selection } = this;
    const found = selection && this.find(selection);
    if (!found || found.mark.type !== "text") return false;
    const { side } = found.comment;
    const at = pane ?? this.stage.panes.find((each) => !each.element.hidden && each.sides.includes(side));
    if (at) this.writeText(at, side, found.mark.at, selection);
    return true;
  }

  finishText = () => {};

  commitText() {
    if (this.input) this.finishText();
  }

  // Keyboard

  removeSelected() {
    const { selection, page } = this;
    if (!selection || !page) return false;
    const found = this.find(selection);
    if (!found) return false;
    // A comment that was only this mark goes with it.
    if (found.comment.marks.length === 1 && !found.comment.text.trim()) this.store.removeComment(page, selection.comment);
    else this.store.editComment(page, selection.comment, (comment) => ({ ...comment, marks: comment.marks.filter((_, index) => index !== selection.index) }));
    this.select(null);
    return true;
  }

  /** Moves the selected mark, or its far corner. @param {number} dx @param {number} dy @param {boolean} resize */
  nudge(dx, dy, resize) {
    const { selection } = this;
    const found = selection && this.find(selection);
    if (!selection || !found) return false;
    const { height } = this.stage;
    this.editMark(
      selection,
      (old) => {
        const mark = old.type === "text" ? sized(old) : old;
        if (!resize || mark.type === "pin") return moveMark(mark, dx, dy, height);
        if (mark.type === "arrow" || mark.type === "line") return { ...mark, to: onPage([mark.to[0] + dx, mark.to[1] + dy], height) };
        const [x0, y0, x1, y1] = bounds(mark);
        const [x, y] = onPage([Math.max(x1 + dx, x0 + 8), Math.max(y1 + dy, y0 + 8)], height);
        return resizeMark(mark, [x0, y0, x, y]);
      },
      `nudge:${selection.comment}:${selection.index}`,
    );
    return true;
  }

  /** Puts a mark in the middle of what is visible, for people who don't use a pointer. */
  placeInMiddle() {
    const { tool, colour, stage } = this;
    if (tool === "select" || !this.page) return false;
    const focused = stage.panes.find((each) => !each.element.hidden && each.element === document.activeElement);
    const pane = focused ?? stage.panes[1];
    const { width, height, left, top } = pane.rect;
    const at = onPage(pane.toPage({ clientX: left + width / 2, clientY: top + height / 2 }), pane.size.height);
    const side = stage.sideAt(pane, at);
    const [x, y] = at;
    if (tool === "text") this.writeText(pane, side, at, null);
    else if (tool === "pin" || tool === "pen") this.finish(side, { type: "pin", at, colour }, false);
    else if (tool === "box" || tool === "ellipse") this.finish(side, { type: tool, box: [x - 200, y - 150, x + 200, y + 150], colour }, false);
    else this.finish(side, { type: tool, from: [x - 200, y + 150], to: at, colour }, false);
    return true;
  }
}

/** Where the number of a comment goes. @param {Mark} mark @returns {Point} */
function anchor(mark) {
  switch (mark.type) {
    case "pin":
    case "text":
      return mark.at;
    case "arrow":
    case "line":
      return mark.from;
    case "pen":
      return mark.points[0];
    case "ellipse":
      return [(mark.box[0] + mark.box[2]) / 2, mark.box[1]];
    default:
      return [mark.box[0], mark.box[1]];
  }
}

/** Puts something on the page that keeps its size on the screen. @param {SVGElement} element @param {number} x @param {number} y */
function place(element, x, y, turn = 0) {
  element.style.transform = `translate(${x}px, ${y}px) scale(var(--px)) rotate(${turn}rad)`;
}

/** @param {Mark} mark @param {string} classes @returns {SVGElement} */
export function drawMark(mark, classes) {
  const group = s("g", { class: `${classes} ${mark.colour} ${mark.type}` });
  // Each line is there three times: dark and wide so that it stands out from any picture, then
  // in its colour, and once more unseen and wide enough to hit with a finger.
  const line = (/** @type {string} */ tag, /** @type {Record<string, any>} */ attributes) => {
    for (const layer of ["halo", "ink", "reach"]) group.append(s(tag, { ...attributes, class: layer }));
  };
  switch (mark.type) {
    case "pin": {
      const pin = s("path", { class: "pin-shape", d: "M0 0l-5-10a13 13 0 1 1 10 0z" });
      const holder = s("g", {}, pin);
      place(holder, ...mark.at);
      group.append(holder);
      break;
    }
    case "box": {
      const [x0, y0, x1, y1] = mark.box;
      line("rect", { x: x0, y: y0, width: x1 - x0, height: y1 - y0 });
      break;
    }
    case "ellipse": {
      const [x0, y0, x1, y1] = mark.box;
      line("ellipse", { cx: (x0 + x1) / 2, cy: (y0 + y1) / 2, rx: (x1 - x0) / 2, ry: (y1 - y0) / 2 });
      break;
    }
    case "arrow":
    case "line": {
      line("path", { d: `M${mark.from}L${mark.to}` });
      if (mark.type === "arrow") {
        const head = s("path", { class: "head", d: "M0 0L-15 -6.5L-15 6.5z" });
        const holder = s("g", {}, head);
        place(holder, ...mark.to, Math.atan2(mark.to[1] - mark.from[1], mark.to[0] - mark.from[0]));
        group.append(holder);
      }
      break;
    }
    case "pen":
      line("path", { d: strokePath(mark.points) });
      break;
    case "text": {
      const box = sized(mark);
      const { font, lines } = layoutOf(box);
      const [x, y] = box.at;
      const [width, height] = box.size;
      const text = s("text", { class: "words" });
      text.style.fontSize = `${font}px`;
      lines.forEach((words, index) => {
        const span = s("tspan", { x: x + PAD[0] * font, y: y + (PAD[1] + index * LINE + 0.95) * font });
        span.textContent = words;
        text.append(span);
      });
      group.append(s("rect", { class: "plate", x, y, width, height, rx: 0.2 * font }), text);
      break;
    }
  }
  return group;
}

/** @param {Mark} mark @param {Point} start @param {Point} to @param {boolean} straight @returns {Mark} */
function stretch(mark, start, to, straight) {
  if (mark.type === "box" || mark.type === "ellipse") {
    if (straight) {
      const size = Math.max(Math.abs(to[0] - start[0]), Math.abs(to[1] - start[1]));
      return { ...mark, box: boxOf(start, [start[0] + Math.sign(to[0] - start[0]) * size, start[1] + Math.sign(to[1] - start[1]) * size]) };
    }
    return { ...mark, box: boxOf(start, to) };
  }
  if (mark.type === "arrow" || mark.type === "line") return { ...mark, from: start, to: straight ? snap(start, to) : to };
  return mark;
}

/** Turns a line to the nearest multiple of 15°. @param {Point} from @param {Point} to @returns {Point} */
function snap(from, to) {
  const step = Math.PI / 12;
  const angle = Math.round(Math.atan2(to[1] - from[1], to[0] - from[0]) / step) * step;
  const length = Math.hypot(to[0] - from[0], to[1] - from[1]);
  return [Math.round(from[0] + Math.cos(angle) * length), Math.round(from[1] + Math.sin(angle) * length)];
}

/** @param {Mark} mark @param {string} name @param {Point} at @param {boolean} straight @returns {Mark} */
function dragHandle(mark, name, at, straight) {
  if (mark.type === "arrow" || mark.type === "line") {
    if (name === "from") return { ...mark, from: straight ? snap(mark.to, at) : at };
    return { ...mark, to: straight ? snap(mark.from, at) : at };
  }
  const [left, top, right, bottom] = HANDLES[Number(name)];
  const [x0, y0, x1, y1] = bounds(mark);
  /** @type {Box} */
  const to = [left ? at[0] : x0, top ? at[1] : y0, right ? at[0] : x1, bottom ? at[1] : y1];
  const resized = resizeMark(mark, to);
  // A box dragged past its other side turns over, which its corners then have to follow.
  return resized.type === "box" || resized.type === "ellipse" ? mapPoints(resized, (point) => point) : resized;
}
