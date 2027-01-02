// @ts-check
// Draws the lettering, the rectangles and the handles into the pane.
//
// Everything is kept and changed in place. During a drag only the groups of the items that move are touched, and
// zooming only changes one custom property, which gives lines and handles the same size on the screen at any zoom.
/** @import {Box, Op, Point, Scene} from "./types.js" */
/** @import {Region, Session} from "./session.js" */
/** @import {Handle} from "./handles.js" */
/** @import {Guide} from "./snapping.js" */
import {icon, put, s} from "./dom.js";
import {around, same} from "./geometry.js";
import {bodyBox, boxHandles, handlesOf} from "./handles.js";

const APP = new URL("../../", import.meta.url);  // the pictures that the engine names are next to the app's own files
const BEYOND = 200;  // how far past the page a mask reaches
let gradients = 0, masks = 0;

/** @param {Box} box */
const rect = ([x0, y0, x1, y1]) => ({x: x0, y: y0, width: Math.max(x1 - x0, 0), height: Math.max(y1 - y0, 0)});
/** @param {Element} node @param {Record<string, any>} attributes */
const putAll = (node, attributes) => { for (const [name, value] of Object.entries(attributes)) put(node, name, value); };

/** The tag that draws each kind of thing the engine asks for. @type {Record<string, string>} */
const TAGS = {fill: "path", stroke: "path", gradient: "g", shadow: "path", image: "image"};

/** @param {Op} op */
function makeOp(op) {
  const node = s(TAGS[op.op] ?? "g", {"data-op": op.op});
  if (op.op === "gradient") {
    const id = `ed-gradient-${gradients++}`;
    node.append(s("linearGradient", {id, gradientUnits: "userSpaceOnUse"}), s("path", {fill: `url(#${id})`, stroke: `url(#${id})`, "stroke-linejoin": "round"}));
  }
  return node;
}

/** @param {any} node @param {Op} op */
function setOp(node, op) {
  if (op.op === "fill") putAll(node, {d: op.d, fill: op.colour, "fill-opacity": op.opacity ?? 1});
  if (op.op === "fill") node.style.mixBlendMode = op.blend ?? "";
  if (op.op === "shadow") {
    putAll(node, {d: op.d, fill: op.colour, "fill-opacity": op.opacity});
    node.style.filter = `blur(${op.blur}px)`;  // in page pixels, since the browser scales it with the page
  }
  if (op.op === "stroke") putAll(node, {d: op.d, fill: "none", stroke: op.colour, "stroke-width": op.width, "stroke-linejoin": "round", "stroke-linecap": "round", "stroke-dasharray": Array.isArray(op.dash) ? op.dash.join(" ") : op.dash ?? "none"});
  if (op.op === "image") putAll(node, {href: new URL(op.name, APP).href, ...rect(op.box), preserveAspectRatio: "none", opacity: op.opacity ?? 1});
  if (op.op === "gradient") {
    const [gradient, path] = node.children;
    putAll(gradient, {x1: op.from[0], y1: op.from[1], x2: op.to[0], y2: op.to[1]});
    const key = JSON.stringify(op.stops);
    if (gradient.dataset.stops !== key) {
      gradient.dataset.stops = key;
      gradient.replaceChildren(...op.stops.map((/** @type {[number, string]} */ [offset, colour]) => s("stop", {offset, "stop-color": colour})));
    }
    putAll(path, {d: op.d, "stroke-width": op.width ?? 0});
  }
}

export class Canvas {
  /** @param {Session} session */
  constructor(session) {
    this.session = session;
    this.items = s("g", {class: "ed-items"});
    this.masks = s("defs");
    /** The mask of each painted group that the art is in front of. @type {Map<any, any>} */ this.maskOf = new Map();
    this.regions = s("g", {class: "ed-regions"});
    this.hits = s("g", {class: "ed-hits"});
    this.overlay = s("g", {class: "ed-overlay"});
    this.handles = s("g", {class: "ed-handles"});
    this.root = s("g", {class: "ed-root"}, this.masks, this.items, this.regions, this.hits, this.overlay, this.handles);
    /** @type {Map<string, any>} the group for each set of items that is painted together */ this.painted = new Map();
    /** What each group shows already. @type {WeakMap<any, readonly Op[]>} */ this.done = new WeakMap();
    /** @type {Map<string, any>} */ this.hitPaths = new Map();
    /** @type {Map<string, any>} */ this.outlines = new Map();
    /** @type {Map<string, {node: any, look: string}>} */ this.handleNodes = new Map();
    /** @type {Map<string, any>} */ this.regionNodes = new Map();
    /** @type {readonly Handle[]} */ this.current = [];
    this.scale = 0;
    session.pane.svg.append(this.root);
    this.zoomed();
  }

  /** Keep the size of the handles after zooming. */
  zoomed() {
    const {scale} = this.session.pane;
    if (scale === this.scale) return false;
    this.scale = scale;
    this.root.style.setProperty("--ed-px", String(1 / scale));
    return true;
  }

  /** @param {Scene} scene @param {readonly string[]} ids @param {boolean} whole  whether the scene is the whole page */
  paint(scene, ids, whole) {
    const keys = scene.groups.map(({items}) => items.map(i => ids[i]).join());
    if (!whole && keys.some(key => !this.painted.has(key))) return this.session.measure();
    scene.groups.forEach(({ops}, i) => {
      let group = this.painted.get(keys[i]);
      if (!group) this.painted.set(keys[i], group = s("g"));
      this.setOps(group, ops);
    });
    if (whole) {
      const wanted = new Set(keys);
      for (const [key, group] of this.painted) if (!wanted.has(key)) { this.maskOf.get(group)?.remove(); this.maskOf.delete(group); group.remove(); this.painted.delete(key); }
      this.order(this.items, keys.map(key => this.painted.get(key)));
      for (const [id, path] of this.hitPaths) if (!ids.includes(id)) { path.remove(); this.hitPaths.delete(id); }
    }
    scene.items.forEach((info, i) => {
      const id = ids[i];
      let path = this.hitPaths.get(id);
      if (!path) this.hitPaths.set(id, path = s("path", {class: "ed-hit", "data-id": id}));
      put(path, "d", info.outline);
    });
    if (whole) this.order(this.hits, ids.map(id => this.hitPaths.get(id)));
  }

  /** Cut out the parts of a group that are behind something in the art. @param {any} group @param {Op | undefined} behind @param {boolean} blends  whether some of it mixes with the art */
  setMask(group, behind, blends) {
    let mask = this.maskOf.get(group);
    if (!behind) {
      if (!mask) return;
      mask.remove();
      this.maskOf.delete(group);
      for (const node of [group, ...group.children]) node.removeAttribute("mask");
      return;
    }
    if (!mask) {
      const area = {x: -BEYOND, y: -BEYOND, width: 2048 + 2 * BEYOND, height: this.session.height + 2 * BEYOND};
      mask = s("mask", {id: `ed-mask-${masks++}`, maskUnits: "userSpaceOnUse", ...area}, s("rect", {...area, fill: "#fff"}), s("path", {fill: "#000"}));
      this.maskOf.set(group, mask);
      this.masks.append(mask);
    }
    put(mask.lastElementChild, "d", behind.d);
    // A masked group is painted by itself first, and then nothing in it could mix with the art.
    const url = `url(#${mask.id})`;
    if (blends) group.removeAttribute("mask"); else put(group, "mask", url);
    for (const node of group.children) if (blends) put(node, "mask", url); else node.removeAttribute("mask");
  }

  /** @param {any} group @param {readonly Op[]} all */
  setOps(group, all) {
    // The engine gives back the same list for a group that didn't change.
    if (this.done.get(group) === all) return;
    this.done.set(group, all);
    const ops = all.filter(({op}) => op !== "behind");
    ops.forEach((op, i) => {
      let node = group.children[i];
      if (node?.dataset.op !== op.op) {
        const made = makeOp(op);
        if (node) node.replaceWith(made); else group.append(made);
        node = made;
      }
      setOp(node, op);
    });
    while (group.children.length > ops.length) group.lastElementChild.remove();
    this.setMask(group, all.find(({op}) => op === "behind"), ops.some(({blend}) => blend));
  }

  /** Put nodes in order, moving only those that are in the wrong place. @param {any} parent @param {readonly any[]} nodes */
  order(parent, nodes) {
    nodes.forEach((node, i) => { if (parent.children[i] !== node) parent.insertBefore(node, parent.children[i] ?? null); });
  }

  /** Show what is selected: outlines, rectangles and handles. @param {readonly Guide[]} [guides] @param {Box | null} [marquee] */
  show(guides = [], marquee = null) {
    const {session} = this;
    this.showOutlines(guides, marquee);
    // What is under an item has to be visible to trace it.
    const faded = session.tracing || session.shape !== null ? session.only : null;
    for (const [key, group] of this.painted) group.classList.toggle("ed-faded", faded !== null && key.split(",").includes(faded));
    this.showRegions();
    this.showHandles();
  }

  /** @param {readonly Guide[]} guides @param {Box | null} marquee */
  showOutlines(guides, marquee) {
    const {session} = this, wanted = new Map();
    const outline = (/** @type {string} */ key, /** @type {string} */ tag, /** @type {Record<string, any>} */ attributes) => wanted.set(key, {tag, attributes});
    const troubled = new Set(session.problems.flatMap(({ids}) => ids));
    for (const {id} of session.current.entries) {
      const info = session.info.get(id);
      if (!info) continue;
      if (info.error || troubled.has(id)) outline(`trouble ${id}`, "rect", {class: "ed-trouble", ...rect(info.box), rx: 6});
    }
    for (const id of session.selected) {
      const info = session.info.get(id), raw = session.raw(id);
      if (!info) continue;
      outline(`chosen ${id}`, "path", {class: "ed-chosen", d: info.outline});
      if (raw.quad) outline(`quad ${id}`, "polygon", {class: "ed-frame", points: raw.quad.join(" ")});
      else if (session.selected.length === 1) outline(`frame ${id}`, "rect", {class: "ed-frame", ...rect(bodyBox(raw, info))});
      for (const [i, tail] of (session.only === id ? info.tails : []).entries()) {
        if (info.bend === 0 && session.handle === `bend-${i}` && session.draft) outline(`straight ${i}`, "line", {class: "ed-guide", x1: tail.root[0], y1: tail.root[1], x2: tail.tip[0], y2: tail.tip[1]});
      }
    }
    const {only, trace} = session;
    if (only) (session.raw(only).behind ?? []).forEach((/** @type {Point[]} */ shape, /** @type {number} */ i) => outline(`behind ${i}`, "polygon", {class: `ed-shape ${session.shape === i ? "chosen" : ""}`, points: shape.join(" ")}));
    if (trace.length) {
      outline("trace", "polyline", {class: "ed-shape chosen", points: [...trace, ...(session.hover ? [session.hover] : [])].join(" ")});
      outline("trace start", "circle", {class: "ed-trace-start", cx: trace[0][0], cy: trace[0][1]});
    }
    if (session.selected.length > 1) outline("all", "rect", {class: "ed-frame", ...rect(around(session.boxes(session.selected)))});
    guides.forEach(({axis, value, from, to}, i) => outline(`guide ${i}`, "line", {class: "ed-guide", ...(axis === "x" ? {x1: value, x2: value, y1: from, y2: to} : {y1: value, y2: value, x1: from, x2: to})}));
    if (marquee) outline("marquee", "rect", {class: "ed-marquee", ...rect(marquee)});
    this.keepNodes(this.overlay, this.outlines, wanted);
  }

  /** @param {any} parent @param {Map<string, any>} nodes @param {Map<string, {tag: string, attributes: Record<string, any>}>} wanted */
  keepNodes(parent, nodes, wanted) {
    for (const [key, node] of nodes) if (!wanted.has(key)) { node.remove(); nodes.delete(key); }
    for (const [key, {tag, attributes}] of wanted) {
      let node = nodes.get(key);
      if (!node) { nodes.set(key, node = s(tag)); parent.append(node); }
      putAll(node, attributes);
    }
  }

  showRegions() {
    const {session} = this, wanted = new Set();
    for (const {region, box} of session.regions()) {
      const key = `${region.field} ${region.id ?? ""} ${region.index ?? ""}`, chosen = same(region, session.region);
      wanted.add(key);
      let node = this.regionNodes.get(key);
      if (!node) {
        const label = s("text", {class: "ed-region-label"});
        label.append(REGION_NAMES[region.field] ?? session.fields.get(region.field)?.label ?? region.field);
        node = s("g", {class: "ed-region", "data-region": JSON.stringify(region), "data-field": region.field}, s("rect", {class: "ed-region-fill"}), s("rect", {class: "ed-region-edge"}), s("g", {}, s("g", {class: "ed-fixed"}, label)));
        this.regionNodes.set(key, node);
        this.regions.append(node);
      }
      const [fill, edge, label] = node.children;
      putAll(fill, rect(box));
      putAll(edge, rect(box));
      put(label, "transform", `translate(${box[0]} ${box[1]})`);
      node.classList.toggle("chosen", chosen);
      node.classList.toggle("small", (box[2] - box[0]) * session.pane.scale < 90);
    }
    for (const [key, node] of this.regionNodes) if (!wanted.has(key)) { node.remove(); this.regionNodes.delete(key); }
  }

  showHandles() {
    const {session} = this, {only, region} = session, wanted = new Set();
    // While selecting several, handles would only cover the other items.
    this.current = only && !region && !session.several && !session.readOnly && !session.drawing ? handlesOf(session, only) : [];
    const box = region && !session.readOnly && session.regionBox(region);
    const shown = box ? boxHandles(box, session.pane.scale).map(handle => ({...handle, title: "Drag to resize", away: undefined})) : this.current;
    for (const handle of shown) {
      wanted.add(handle.name);
      const kept = this.handleNodes.get(handle.name);
      let node = kept?.node;
      if (!kept || kept.look !== handle.look) {
        node?.remove();
        node = makeHandle(handle.look);
        this.handleNodes.set(handle.name, {node, look: handle.look});
      }
      put(node, "data-handle", handle.name);
      put(node, "transform", `translate(${handle.at[0]} ${handle.at[1]})`);
      const [dx, dy] = handle.away ?? [0, 0];
      put(node.firstElementChild.firstElementChild, "transform", `translate(${dx} ${dy})`);
      if (handle.cursor) node.style.cursor = handle.cursor;
      node.classList.toggle("active", session.handle === handle.name);
      if (node.querySelector("title").textContent !== handle.title) node.querySelector("title").textContent = handle.title;
    }
    for (const [name, {node}] of this.handleNodes) if (!wanted.has(name)) { node.remove(); this.handleNodes.delete(name); }
    this.order(this.handles, shown.map(({name}) => this.handleNodes.get(name)?.node));
    this.showLinks();
  }

  /** A button between two joined balloons, to part them. */
  showLinks() {
    const {session} = this, {only} = session;
    const mates = only && !session.several && !session.readOnly && !session.draft ? session.joinedWith(only) : [];
    for (const node of [...this.handles.querySelectorAll(".ed-link")]) node.remove();
    for (let i = 1; i < mates.length; i++) {
      const [a, b] = [mates[i - 1], mates[i]].map(id => session.info.get(id));
      if (!a || !b) continue;
      // At the end of the seam, so that it doesn't cover the words.
      const x = Math.min(a.box[2], b.box[2]), y = (a.centre[1] + b.centre[1]) / 2;
      const mark = icon("unjoin");
      putAll(mark, {x: -9, y: -9, width: 18, height: 18});
      const tip = s("title");
      tip.append("Unjoin these balloons (U)");
      this.handles.append(s("g", {class: "ed-link", transform: `translate(${x} ${y})`}, s("g", {class: "ed-fixed"}, tip, s("circle", {r: 14}), mark)));
    }
  }

  remove() { this.root.remove(); }
}

/** Short names for the rectangles, on the page itself. @type {Record<string, string>} */
export const REGION_NAMES = {keep_clear: "Keep clear", panels: "Panel", cover: "Covers the old box", room: "Painted frame"};

/** @param {string} look */
function makeHandle(look) {
  // The outer group keeps its place on the page, the next one its size, and the last its distance from the item.
  const shapes = {
    tip: () => [s("circle", {class: "ed-halo", r: 9}), s("circle", {class: "ed-mark", r: 9})],
    base: () => [s("rect", {class: "ed-halo", x: -6, y: -6, width: 12, height: 12}), s("rect", {class: "ed-mark", x: -6, y: -6, width: 12, height: 12})],
    bend: () => [s("path", {class: "ed-halo", d: "M0-8 8 0 0 8-8 0z"}), s("path", {class: "ed-mark", d: "M0-8 8 0 0 8-8 0z"})],
    width: () => [s("circle", {class: "ed-halo", r: 4.5}), s("circle", {class: "ed-mark", r: 4.5})],
    corner: () => [s("rect", {class: "ed-mark", x: -5, y: -5, width: 10, height: 10, rx: 2})],
    point: () => [s("circle", {class: "ed-halo", r: 4.5}), s("circle", {class: "ed-mark", r: 4.5})],
    between: () => [s("circle", {class: "ed-mark", r: 3})],
    side: () => [s("circle", {class: "ed-mark", r: 4})],
    quad: () => [s("circle", {class: "ed-halo", r: 8}), s("circle", {class: "ed-mark", r: 8}), s("circle", {class: "ed-dot", r: 2})],
    radius: () => [s("circle", {class: "ed-mark", r: 6})],
    turn: () => [s("line", {class: "ed-stem", x1: 0, y1: 7, x2: 0, y2: 30}), s("circle", {class: "ed-mark", r: 7}), s("path", {class: "ed-dot", d: "M-3 1.2A3.2 3.2 0 1 1 1.5 2.9", fill: "none"})],
  };
  const make = shapes[/** @type {keyof typeof shapes} */ (look)];
  return s("g", {class: "ed-handle", "data-look": look}, s("g", {class: "ed-fixed"}, s("g", {}, s("title"), s("circle", {class: "ed-reach"}), ...make())));
}
