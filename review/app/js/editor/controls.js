// @ts-check
// One control for each field of a layout.
//
// Every field in the engine's schema gets one. SPECIAL has the fields that deserve better than plain numbers or text;
// all others get a control for their type, so a field that the engine learns later works without a change here.
/** @import {Field} from "./types.js" */
/** @import {Session} from "./session.js" */
import {addRegion, addTail, editShape, filled, removeShape, removeTail, setPlace, setSplit, straighten, toggleQuad, unjoin, valueOf} from "./actions.js";
import {button, h} from "./dom.js";
import {rounded, same} from "./geometry.js";
import {bodyBox, resizable, tailKind, tipsOf, widthRange} from "./handles.js";
import {scriptPlaces} from "./wording.js";

/**
 * @typedef {{node: HTMLElement, refresh: () => void}} Control
 * @typedef {{session: Session, field: Field, id: string | null, get: () => any, shown: () => any, set: (value: any, tag?: string | null) => void, attempt: (value: any) => void}} Context
 *   "get" is what the file says, "shown" is what is in effect, "set" makes an edit and "attempt" shows one during a drag.
 */

/** Numbers that are easier to read in another unit. @type {Record<string, {scale: number, unit: string}>} */
const UNITS = {tracking: {scale: 100, unit: "%"}, margin: {scale: 100, unit: "%"}, angle: {scale: 1, unit: "°"}, size: {scale: 1, unit: "px"}, lead: {scale: 1, unit: "px"}, tail_width: {scale: 1, unit: "px"}, radius: {scale: 1, unit: "px"}};
/** Numbers that are better found by eye than typed, and the part of their range that is any use. @type {Record<string, [number, number]>} */
const SLIDERS = {bend: [-1, 1], tail_width: [6, 400], swell: [-1, 2], tracking: [-0.1, 0.5], margin: [0.1, 2]};
/** Fields that an item can't be without. */
const REQUIRED = new Set(["voice", "at", "lines"]);
/** Shorter or plainer names than the schema's. @type {Record<string, string>} */
export const LABELS = {
  size: "Size", lead: "Line height", tracking: "Spacing", tail_width: "Width", bend: "Bend", tail_from: "Base direction", tail: "Tip", tails: "Tips",
  tail_behind: "Allow overlap with other balloons", at: "Position", bubble: "Balloon size", stands_for: "Replaces", from: "Script line", breaks: "Words per line",
  split: "Break long Names", shout: "Shout (all bold italic)", stress: "Emphasized words", join: "Joined group", centred: "Center lines", lowercase: "Lowercase", quad: "Four corners", fill: "Fill", behind: "Put behind something in the art",
};

/** @param {Session} session @param {Field} field @param {string | null} id  the item, or null for the page @returns {Context} */
export function contextFor(session, field, id) {
  const {name} = field, get = () => id === null ? session.current.page[name] : session.raw(id)[name];
  return {
    session, field, id, get,
    shown: () => get() ?? inEffect(session, field, id),
    set: (value, tag = name) => id === null ? session.editPage({[name]: value}, tag) : session.edit([id], {[name]: value}, tag),
    attempt: value => id === null ? session.tryPage({[name]: value}) : session.try(new Map([[id, {[name]: value}]])),
  };
}

/** What a field that isn't in the file comes to. @param {Session} session @param {Field} field @param {string | null} id */
function inEffect(session, {name, default: usual}, id) {
  const info = id !== null ? session.info.get(id) : null;
  if (!info) return usual ?? null;
  if (name === "size" || name === "lead" || name === "tracking" || name === "bend") return info[name];
  if (name === "tail_width") return info.tails[0] ? Math.round(info.tails[0].width) : null;
  if (name === "bubble" && id !== null) { const [x0, y0, x1, y1] = bodyBox(session.raw(id), info); return [Math.round(x1 - x0), Math.round(y1 - y0)]; }
  if (name === "lines") return info.lines;
  return session.voice(info.voice)?.[name] ?? usual ?? null;
}

/** @param {Context} context @returns {Control} */
export function makeControl(context) {
  const {field} = context, make = field.fixed ? fixed : SPECIAL[field.name] ?? TYPES[field.type] ?? TYPES.json;
  const control = make(context);
  control.node.dataset.field = field.name;
  return control;
}

// ---- Parts ----

/** @param {Field} field */
export const labelOf = field => LABELS[field.name] ?? field.label ?? field.name;

/** A label, some inputs and a button that takes the field out of the file again.
 * @param {Context} context @param {readonly Node[]} inputs @param {{wide?: boolean, label?: string, resets?: boolean}} [options] @returns {{node: HTMLElement, refresh: () => void}} */
function row({field, get, set}, inputs, {wide = false, label = labelOf(field), resets = !REQUIRED.has(field.name)} = {}) {
  const first = /** @type {HTMLElement | undefined} */ (inputs.find(input => input instanceof HTMLElement && input.matches("input, select, textarea")));
  if (first && !first.getAttribute("aria-label")) first.setAttribute("aria-label", label);
  const reset = !resets ? null : button({icon: "reset", title: `Reset ${label.toLowerCase()}`, class: "ed-reset", press: () => set(undefined, null)});
  const node = h("div", {class: `ed-row ${wide ? "ed-wide" : ""}`, title: field.help || null}, h("span", {class: "ed-label"}, label), h("div", {class: "ed-inputs"}, ...inputs), reset);
  // It keeps its place when there is nothing to reset, so that the inputs don't jump.
  return {node, refresh: () => { if (reset) reset.classList.toggle("ed-unused", get() === undefined); }};
}

/** Write a value into an input, unless the user is typing in it. @param {any} input @param {any} value */
const fill = (input, value) => { if (document.activeElement !== input || input.type === "range") { const text = value === null || value === undefined ? "" : String(value); if (input.value !== text) input.value = text; } };

/** @param {{label: string, min?: number, max?: number, step?: number, change: (value: number) => void, blur?: () => void}} options @returns {HTMLInputElement} */
const numberInput = ({label, min, max, step = 1, change, blur}) => h("input", {
  type: "number", "aria-label": label, min, max, step: step === 1 ? 1 : "any", class: "ed-number", inputmode: "decimal",
  oninput: (/** @type {any} */ {target}) => { if (target.value !== "" && target.validity.valid) change(target.valueAsNumber); },
  onblur: blur,
});

/** Several numbers that are one value, such as a position. @param {Context} context @param {readonly string[]} labels @param {(numbers: number[]) => any} write @param {(value: any) => number[] | null} read */
function severalNumbers(context, labels, write, read) {
  const {session, shown, set} = context;
  const inputs = labels.map((label, i) => numberInput({label: `${labelOf(context.field)}: ${label}`, change: value => {
    const now = read(shown()) ?? labels.map(() => 0);
    set(write(now.map((old, k) => k === i ? value : old)));
  }, blur: () => session.show(false)}));
  const cells = inputs.map((input, i) => h("label", {class: "ed-cell"}, h("span", {}, labels[i]), input));
  return {cells, refresh: () => { const now = read(shown()); inputs.forEach((input, i) => fill(input, now ? rounded(now[i], 1) : "")); }};
}

/** Buttons of which one is pressed. @param {string} label @param {readonly {value: any, label: string}[]} options @param {(value: any) => void} choose */
export function choices(label, options, choose) {
  const buttons = options.map(option => h("button", {type: "button", class: "ed-choice", "data-value": String(option.value ?? ""), onclick: () => choose(option.value)}, option.label));
  return {node: h("div", {class: "ed-choices", role: "group", "aria-label": label}, ...buttons), press: (/** @type {any} */ value) => buttons.forEach((node, i) => node.setAttribute("aria-pressed", String(same(options[i].value ?? null, value ?? null))))};
}

/** @param {any} option */
const optionLabel = option => { const text = String(option?.label ?? valueOf(option)); return text.charAt(0).toUpperCase() + text.slice(1); };

/** Read a list of whole numbers that someone typed. @param {string} text @returns {number[] | null} */
const readList = text => { const parts = text.split(/[\s,]+/).filter(Boolean); return parts.every(part => /^\d+$/.test(part)) ? parts.map(Number) : null; };

// ---- By type ----

/** @type {Record<string, (context: Context) => Control>} */
const TYPES = {
  number(context) {
    const {session, field, shown, set, attempt} = context, {scale, unit} = UNITS[field.name] ?? {scale: 1, unit: ""};
    const min = field.min === undefined ? undefined : field.min * scale, max = field.max === undefined ? undefined : field.max * scale;
    const input = numberInput({label: labelOf(field), min, max, step: field.step && Number.isInteger(field.step * scale) ? 1 : 0.01, change: value => set(rounded(value / scale, 4)), blur: () => session.show(false)});
    const reach = SLIDERS[field.name]?.map(end => end * scale);
    const slider = reach ? h("input", {
      type: "range", min: reach[0], max: reach[1], step: scale === 100 ? 0.5 : reach[1] - reach[0] > 20 ? 1 : 0.01, "aria-label": labelOf(field), tabindex: "-1",
      oninput: (/** @type {any} */ {target}) => attempt(rounded(target.valueAsNumber / scale, 4)),
      onchange: () => session.keep(field.name),
    }) : null;
    const line = row(context, [slider, input, unit && h("span", {class: "ed-unit"}, unit)].filter(Boolean));
    return {node: line.node, refresh() {
      const value = shown(), number = typeof value === "number" ? rounded(value * scale, 2) : null;
      line.refresh();
      fill(input, number);
      if (slider) fill(slider, number ?? 0);
    }};
  },
  degrees: context => TYPES.number(context),
  flag(context) {
    const {field, shown, set, get} = context;
    const input = h("input", {type: "checkbox", onchange: (/** @type {any} */ {target}) => set(target.checked === Boolean(field.default) ? undefined : target.checked, null)});
    const node = h("label", {class: "ed-check", title: field.help || null}, input, h("span", {}, labelOf(field)));
    return {node, refresh() { input.checked = Boolean(shown()); node.classList.toggle("ed-set", get() !== undefined); }};
  },
  choice(context) {
    const {field, shown, set} = context, usual = field.default ?? null;
    const options = [...(usual === null && !REQUIRED.has(field.name) ? [{value: null, label: "Plain"}] : []), ...(field.options ?? []).map(option => ({value: valueOf(option), label: optionLabel(option)}))];
    const choose = (/** @type {any} */ value) => set(same(value, usual) ? undefined : value, null);
    if (options.length <= 5) {
      const group = choices(labelOf(field), options, choose), line = row(context, [group.node], {wide: options.length > 3 || options.map(({label}) => label).join("").length > 12});
      return {node: line.node, refresh() { line.refresh(); group.press(shown()); }};
    }
    const select = h("select", {class: "ed-select", onchange: (/** @type {any} */ {target}) => choose(options[target.selectedIndex].value)}, ...options.map(({value, label}) => h("option", {value: String(value ?? "")}, label)));
    const line = row(context, [select]);
    return {node: line.node, refresh() { line.refresh(); select.selectedIndex = options.findIndex(({value}) => same(value, shown() ?? null)); }};
  },
  text(context) {
    const {session, get, set} = context;
    const input = h("input", {type: "text", class: "ed-text", spellcheck: "false", oninput: (/** @type {any} */ {target}) => set(target.value), onblur: () => session.show(false)});
    const line = row(context, [input], {wide: true});
    return {node: line.node, refresh() { line.refresh(); fill(input, get()); }};
  },
  lines(context) {
    const {session, get, set} = context;
    const input = h("textarea", {class: "ed-lines", rows: 3, onblur: () => session.show(false), oninput: (/** @type {any} */ {target}) => {
      const lines = target.value.split("\n").filter((/** @type {string} */ line) => line.trim());
      set(lines.length ? lines : undefined);
    }});
    const line = row(context, [input], {wide: true});
    return {node: line.node, refresh() { line.refresh(); fill(input, (get() ?? []).join("\n")); }};
  },
  point: context => pointLike(context, ["x", "y"], numbers => numbers, value => value),
  size: context => pointLike(context, ["W", "H"], numbers => numbers, value => value),
  box: context => boxControl(context),
  quad(context) {
    const corners = ["Top left", "Top right", "Bottom right", "Bottom left"];
    return pointLike(context, corners.flatMap(corner => [`${corner} x`, "y"]), numbers => corners.map((_, i) => [numbers[2 * i], numbers[2 * i + 1]]), value => value?.flat() ?? null);
  },
  points: context => listOf(context, ["x", "y"], "Add a point", value => value.length ? /** @type {number[]} */ ([value.at(-1)[0] + 80, value.at(-1)[1]]) : /** @type {number[]} */ ([200, 200])),
  boxes: context => boxesControl(context),
  shapes: context => shapesControl(context),
  breaks: context => numberList(context),
  indexes: context => numberList(context),
  "script-place": context => TYPES.json(context),
  // The last resort, for a type that this version of the editor has never heard of.
  json(context) {
    const {session, get, set} = context;
    const input = h("input", {type: "text", class: "ed-text ed-code", spellcheck: "false", placeholder: "JSON", onblur: () => session.show(false), oninput: (/** @type {any} */ {target}) => {
      try {
        set(target.value.trim() ? JSON.parse(target.value) : undefined);
        target.setCustomValidity("");
      } catch { target.setCustomValidity("Invalid JSON"); }
    }});
    const line = row(context, [input], {wide: true});
    return {node: line.node, refresh() { line.refresh(); fill(input, get() === undefined ? "" : JSON.stringify(get())); }};
  },
};

/** Traced shapes: a button to trace one, and a row for each. @param {Context} context @returns {Control} */
function shapesControl({session, field, id, get}) {
  const adding = button({text: labelOf(field), title: field.help, press: () => session.draw({field: field.name, id})}), words = /** @type {Element} */ (adding.lastElementChild);
  const list = h("ul", {class: "ed-shapes"}), hint = h("p", {class: "ed-hint"});
  return {node: h("div", {class: "ed-stack ed-tracing"}, adding, list, hint), refresh() {
    const shapes = /** @type {any[]} */ (get() ?? []);
    words.textContent = shapes.length ? "Trace another area" : labelOf(field);
    while (list.children.length > shapes.length) list.lastElementChild?.remove();
    while (list.children.length < shapes.length) {
      const i = list.children.length;
      list.append(h("li", {class: "ed-buttons"}, h("span", {}, `Area ${i + 1}`),
        button({text: "Edit points", press: () => editShape(session, session.shape === i ? null : i)}),
        button({icon: "remove", title: `Remove area ${i + 1}`, press: () => { if (id !== null) removeShape(session, id, i); }})));
    }
    [...list.children].forEach((row, i) => row.querySelector("button")?.setAttribute("aria-pressed", String(session.shape === i)));
    hint.textContent = session.shape !== null ? "Drag a point to move it, or the middle of an edge to add one. Press Esc when you're done." : "";
    hint.hidden = !hint.textContent;
  }};
}

/** What page a layout is for can be seen, but not changed. @param {Context} context @returns {Control} */
function fixed({field, get}) {
  const text = h("span", {class: "ed-fixed-value"}), node = h("div", {class: "ed-row ed-wide", title: field.help || null}, h("span", {class: "ed-label"}, labelOf(field)), h("div", {class: "ed-inputs"}, text));
  return {node, refresh() { const value = get(); node.hidden = value === undefined; text.textContent = Array.isArray(value) ? value.join(", page ") : String(value ?? ""); }};
}

/** @param {Context} context @param {readonly string[]} labels @param {(numbers: number[]) => any} write @param {(value: any) => number[] | null} read @returns {Control} */
function pointLike(context, labels, write, read) {
  const {cells, refresh} = severalNumbers(context, labels, write, read), line = row(context, cells, {wide: labels.length > 2});
  return {node: line.node, refresh() { line.refresh(); refresh(); }};
}

/** @param {Context} context @returns {Control} */
function numberList(context) {
  const {session, shown, set} = context;
  const input = h("input", {type: "text", class: "ed-text", inputmode: "numeric", spellcheck: "false", onblur: () => session.show(false), oninput: (/** @type {any} */ {target}) => {
    const list = readList(target.value);
    target.setCustomValidity(list ? "" : "Enter whole numbers separated by spaces");
    if (list) set(list.length ? list : undefined);
  }});
  const line = row(context, [input]);
  return {node: line.node, refresh() { line.refresh(); fill(input, (shown() ?? []).join(" ")); }};
}

/** A list of points, each with a button to remove it. @param {Context} context @param {readonly string[]} labels @param {string} more @param {(value: any[]) => number[]} next @returns {Control} */
function listOf(context, labels, more, next) {
  const {get, set, session} = context, holder = h("div", {class: "ed-list"});
  const line = row(context, [holder, button({icon: "add", text: more, press: () => set([...(get() ?? []), next(get() ?? [])], null)})], {wide: true});
  let count = -1;
  /** @type {HTMLInputElement[][]} */ let inputs = [];
  return {node: line.node, refresh() {
    const value = /** @type {number[][]} */ (get() ?? []);
    line.refresh();
    if (value.length !== count) {
      count = value.length;
      inputs = value.map((_, i) => labels.map((label, k) => numberInput({label: `${i + 1}, ${label}`, blur: () => session.show(false), change: number => set(get().map((/** @type {number[]} */ old, /** @type {number} */ j) => j === i ? old.map((v, n) => n === k ? number : v) : old))})));
      holder.replaceChildren(...inputs.map((cells, i) => h("div", {class: "ed-listed"}, h("span", {class: "ed-unit"}, String(i + 1)), ...cells,
        button({icon: "remove", title: `Remove number ${i + 1}`, press: () => { const left = get().filter((/** @type {any} */ _, /** @type {number} */ j) => j !== i); set(left.length ? left : undefined, null); }}))));
    }
    inputs.forEach((cells, i) => cells.forEach((input, k) => fill(input, rounded(value[i][k], 1))));
  }};
}

/** One rectangle of an item. @param {Context} context @returns {Control} */
function boxControl(context) {
  const {session, field, id, get, set} = context, {cells, refresh} = severalNumbers(context, ["Left", "Top", "Right", "Bottom"], numbers => numbers, value => value);
  const make = [
    button({icon: "draw", text: "Draw", title: `Draw ${labelOf(field).toLowerCase()} on the page`, press: () => session.draw({field: field.name, id})}),
    button({icon: "add", text: "Add around item", title: "Add a rectangle around the item", press: () => addRegion(session, field.name, id)}),
  ];
  const change = [
    button({text: "Select", title: "Select the rectangle on the page", press: () => session.selectRegion({field: field.name, index: null, id})}),
    button({icon: "remove", text: "Remove", press: () => set(undefined, null)}),
  ];
  const numbers = h("div", {class: "ed-cells"}, ...cells), line = row(context, [...make, ...change, numbers], {wide: true});
  return {node: line.node, refresh() {
    const has = get() !== undefined;
    line.refresh();
    for (const node of make) node.hidden = has;
    for (const node of [...change, numbers]) node.hidden = !has;
    refresh();
  }};
}

/** The rectangles of the page. @param {Context} context @returns {Control} */
function boxesControl(context) {
  const {session, field, get} = context, holder = h("div", {class: "ed-chips"});
  const line = row(context, [
    holder,
    button({icon: "draw", text: "Draw", title: "Draw a rectangle on the page", press: () => { session.showRegions = true; session.draw({field: field.name, id: null}); }}),
    button({icon: "add", text: "Add", title: "Add a rectangle", press: () => { session.showRegions = true; addRegion(session, field.name, null); }}),
  ], {wide: true, resets: false});  // that would take all of them away
  let shown = "";
  return {node: line.node, refresh() {
    const boxes = get() ?? [], key = `${boxes.length} ${session.region?.field === field.name ? session.region.index : ""}`;
    line.refresh();
    if (key === shown) return;
    shown = key;
    holder.replaceChildren(...boxes.map((/** @type {any} */ _, /** @type {number} */ index) => h("button", {
      type: "button", class: "ed-chip", "aria-pressed": String(session.region?.field === field.name && session.region.index === index), "aria-label": `${labelOf(field)} ${index + 1}`,
      onclick: () => { session.showRegions = true; session.selectRegion({field: field.name, index, id: null}); },
    }, String(index + 1))));
  }};
}

// ---- By name ----

/** @type {Record<string, (context: Context) => Control>} */
const SPECIAL = {
  angle(context) {
    const {session, id, set} = context, plainNumber = TYPES.number(context);
    const level = button({text: "Level", title: "Set the angle to 0", keys: "Shift+drag for steps of 15°", press: () => set(0, null)});
    plainNumber.node.querySelector(".ed-inputs")?.append(level);
    return {node: plainNumber.node, refresh() { plainNumber.refresh(); level.disabled = id !== null && session.raw(id).angle === 0; }};
  },

  tail_width(context) {
    const control = TYPES.number(context), {session, id} = context;
    return {node: control.node, refresh() {
      const info = id !== null ? session.info.get(id) : null, slider = control.node.querySelector("input[type=range]");
      if (info && id !== null) widthRange(session.raw(id), info).forEach((limit, i) => slider?.setAttribute(["min", "max"][i], String(limit)));
      control.refresh();
    }};
  },

  bend(context) {
    const control = TYPES.number(context), {session} = context;
    const straight = button({text: "Straight", title: "Make the tail straight", keys: "S", press: () => straighten(session)});
    control.node.querySelector(".ed-inputs")?.append(straight);
    return {node: control.node, refresh() { control.refresh(); straight.disabled = context.shown() === 0; }};
  },

  tail(context) {
    const {session, id} = context, control = pointLike(context, ["x", "y"], numbers => numbers, value => value);
    return {node: control.node, refresh() { control.node.hidden = id !== null && tipsOf(session.raw(id)).length !== 1; control.refresh(); }};
  },

  tails(context) {
    const {session, id} = context, control = listOf(context, ["x", "y"], "Add a tail", () => [0, 0]);
    if (id === null) return control;
    const adder = control.node.querySelector(".ed-inputs > button");
    adder?.remove();
    return {node: control.node, refresh() { control.node.hidden = tipsOf(session.raw(id)).length < 2; control.refresh(); }};
  },

  bubble(context) {
    const {session, id, set, get} = context, control = pointLike(context, ["W", "H"], numbers => numbers, value => value);
    const fit = button({text: "Fit to text", title: "Fit balloon to text", press: () => set(undefined, null)});
    const keep = button({text: "Lock size", title: "Keep this size when the text or margin changes", press: () => set(inEffect(session, context.field, id), null)});
    const enlarge = button({text: "Fit text to balloon", title: "Make the text as large as the margin allows", press: () => { if (id !== null) session.edit([id], filled(session, id, {})); }});
    control.node.querySelector(".ed-inputs")?.append(keep, fit, enlarge);
    return {node: control.node, refresh() {
      const info = id !== null ? session.info.get(id) : null;
      control.node.hidden = Boolean(info && id !== null && !resizable(session, session.raw(id), info));
      keep.hidden = get() !== undefined;
      fit.hidden = enlarge.hidden = get() === undefined;
      control.refresh();
    }};
  },

  margin(context) {
    const {session, id} = context;
    // A balloon with a fixed size can only have another margin if its text changes size.
    const edits = (/** @type {number | undefined} */ value) => {
      const margin = value === 1 ? undefined : value;
      return id !== null && session.raw(id).bubble ? filled(session, id, {margin}) : {margin};
    };
    const control = TYPES.number({...context,
      set: (value, tag = "margin") => { if (id !== null) session.edit([id], edits(value), tag); },
      attempt: value => { if (id !== null) session.try(new Map([[id, edits(value)]])); }});
    return {node: control.node, refresh() {
      const info = id !== null ? session.info.get(id) : null;
      control.node.hidden = Boolean(info && id !== null && !resizable(session, session.raw(id), info));
      control.refresh();
    }};
  },

  quad(context) {
    const {session, id, get} = context, numbers = TYPES.quad(context);
    const cells = h("details", {class: "ed-more"}, h("summary", {}, "Numbers"), numbers.node);
    const toggle = button({text: "", press: () => id !== null && toggleQuad(session, id)}), words = h("span");
    toggle.classList.remove("button-icon");
    toggle.append(words);
    return {node: h("div", {class: "ed-stack"}, toggle, cells), refresh() {
      words.textContent = get() ? "Remove perspective" : "Add perspective";
      toggle.title = get() ? "Remove the four corners" : "Drag four corners to fit the text to a surface, such as an open book";
      cells.hidden = !get();
      numbers.refresh();
    }};
  },

  from(context) {
    const {session, id, get} = context, places = scriptPlaces(session.script);
    const select = h("select", {class: "ed-select", onchange: (/** @type {any} */ {target}) => { if (id !== null) setPlace(session, id, target.value ? JSON.parse(target.value) : null); }},
      h("option", {value: ""}, "None"),
      ...places.map(({place, text}) => h("option", {value: JSON.stringify(place)}, `Panel ${place[0]}: ${text.length > 60 ? `${text.slice(0, 60)}…` : text}`)));
    const missing = h("option", {disabled: true}, "(not in the script)");
    const node = h("div", {class: "ed-row ed-wide", title: context.field.help || null}, h("span", {class: "ed-label"}, labelOf(context.field)), h("div", {class: "ed-inputs"}, select));
    select.setAttribute("aria-label", labelOf(context.field));
    return {node, refresh() {
      const now = get();
      missing.value = JSON.stringify(now ?? "");
      const known = !now || places.some(({place}) => same(place, now));
      if (known) missing.remove(); else if (!missing.isConnected) select.append(missing);
      select.value = now ? JSON.stringify(now) : "";
    }};
  },

  breaks(context) {
    const control = numberList(context), {session, id} = context;
    return {node: control.node, refresh() { control.node.hidden = id !== null && !session.raw(id).from; control.refresh(); control.node.querySelector(".ed-reset")?.remove(); }};
  },

  split(context) {
    const {session, id, field} = context, input = h("input", {type: "checkbox", onchange: (/** @type {any} */ {target}) => { if (id !== null) setSplit(session, id, target.checked); }});
    const node = h("label", {class: "ed-check", title: field.help || null}, input, h("span", {}, labelOf(field)));
    return {node, refresh() { node.hidden = id !== null && !session.raw(id).from; input.checked = Boolean(context.get()); }};
  },

  shout(context) {
    const control = TYPES.flag(context), {session, id} = context;
    return {node: control.node, refresh() { control.node.hidden = id !== null && !session.raw(id).from; control.refresh(); }};
  },

  /** The words of the script line as buttons. A pressed one is stressed. */
  stress(context) {
    const {session, id, get, set} = context, holder = h("div", {class: "ed-words", role: "group", "aria-label": "Click a word to emphasize it"});
    const node = h("div", {class: "ed-row ed-wide", title: context.field.help || null}, h("span", {class: "ed-label"}, "Emphasis (click words)"), h("div", {class: "ed-inputs"}, holder));
    let shown = "";
    return {node, refresh() {
      const raw = id !== null ? session.raw(id) : {}, words = id !== null ? wholeWords(session.info.get(id)?.scriptWords ?? []) : [], stress = /** @type {number[]} */ (get() ?? []);
      node.hidden = !raw.from || Boolean(raw.shout) || !words.length;
      const key = words.join(" ");
      if (key !== shown) {
        shown = key;
        holder.replaceChildren(...words.map((word, i) => h("button", {type: "button", class: "ed-word", onclick: () => {
          const now = /** @type {number[]} */ (get() ?? []), next = now.includes(i) ? now.filter(n => n !== i) : [...now, i].sort((a, b) => a - b);
          set(next.length ? next : undefined, null);
        }}, word)));
      }
      [...holder.children].forEach((child, i) => child.setAttribute("aria-pressed", String(stress.includes(i))));
    }};
  },

  stands_for(context) {
    const control = TYPES.text(context), {session, get} = context, hint = h("p", {class: "ed-hint"});
    control.node.append(hint);
    return {node: control.node, refresh() {
      control.node.hidden = !session.scriptLines;
      hint.textContent = get() === undefined ? "Must match the script." : get() ? "Changed from this script line." : "Not in the script.";
      control.refresh();
    }};
  },

  join(context) {
    const control = TYPES.text(context), {session, id} = context, state = h("p", {class: "ed-hint"});
    const part = button({icon: "unjoin", text: "Unjoin", title: "Remove this balloon from the group", keys: "U", press: () => unjoin(session)});
    control.node.querySelector(".ed-inputs")?.append(part);
    control.node.append(state);
    return {node: control.node, refresh() {
      const others = id !== null ? session.joinedWith(id).length - 1 : 0, set = context.get() !== undefined;
      part.hidden = !set;
      state.textContent = !set ? "Select two balloons and click Join." : others ? `Joined with ${others} other${others > 1 ? "s" : ""}.` : "Nothing else has this name, so it isn't joined to anything.";
      control.refresh();
    }};
  },
};

/** Put the parts of split Names together again, because "stress" counts whole words. @param {readonly string[]} parts */
const wholeWords = parts => parts.join(" ").replace(/\u2060 ?/g, "").split(" ").filter(Boolean);

/** The buttons above the fields of a tail. @param {Session} session @param {string} id @returns {Control} */
export function tailButtons(session, id) {
  const more = button({icon: "add", text: "Add a tail", keys: "T", title: "Add a tail", press: () => addTail(session, id)});
  const less = button({icon: "remove", text: "Remove", title: "Remove the last tail used", press: () => {
    const which = /^tip-(\d+)$/.exec(session.handle);
    removeTail(session, id, which ? Math.min(Number(which[1]), tipsOf(session.raw(id)).length - 1) : undefined);
  }});
  const length = h("span", {class: "ed-hint"});
  return {node: h("div", {class: "ed-buttons"}, more, less, length), refresh() {
    const raw = session.raw(id), info = session.info.get(id), tips = tipsOf(raw), kind = info && tailKind(raw, info);
    more.lastElementChild.textContent = tips.length ? "Another tail" : "Add a tail";
    more.hidden = tips.length > 0 && !session.applies("tails", raw.voice);
    less.hidden = !tips.length;
    length.textContent = kind && info ? `${info.tails.map(tail => `${Math.round(tail.length)} px`).join(", ")} long` : "";
  }};
}

/** Whether the fields of a tail mean anything for an item now. @param {Session} session @param {string} id */
export function tailUses(session, id) {
  const info = session.info.get(id);
  return Boolean(info && tailKind(session.raw(id), info));
}

