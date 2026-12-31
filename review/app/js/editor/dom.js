// @ts-check
// Helpers and icons for the editor's own elements, on top of the viewer's.
import {h, s} from "../dom.js";

export {h, s};

/** Set an attribute only if it differs, which spares the browser from parsing a long path again.
 * @param {Element} node @param {string} name @param {any} value */
export function put(node, name, value) {
  const text = String(value);
  if (node.getAttribute(name) !== text) node.setAttribute(name, text);
}

// Icons are single paths on a 16 by 16 grid, drawn as lines in the colour of the text.
const ICONS = {
  add: "M8 3v10M3 8h10",
  undo: "M6 3 3 6l3 3M3 6h6.5a3.5 3.5 0 0 1 0 7H6",
  redo: "m10 3 3 3-3 3M13 6H6.5a3.5 3.5 0 0 0 0 7H10",
  duplicate: "M6 6h7v7H6zM10 6V3H3v7h3",
  remove: "M3 4.5h10M6.5 4V2.5h3V4M4.5 4.5l.5 9h6l.5-9M7 7v4M9 7v4",
  forward: "M8 13V4M4.5 7 8 3.5 11.5 7M3 1.5h10",
  back: "M8 3v9M4.5 9 8 12.5 11.5 9M3 14.5h10",
  join: "M6.5 9.5 9.5 6.5M7 5l1.5-1.5a2.5 2.5 0 0 1 4 4L11 9M9 11l-1.5 1.5a2.5 2.5 0 0 1-4-4L5 7",
  unjoin: "M7 5l1.5-1.5a2.5 2.5 0 0 1 4 4L11 9M9 11l-1.5 1.5a2.5 2.5 0 0 1-4-4L5 7M3 3l2 2M13 13l-2-2",
  regions: "M2.5 2.5h11v11h-11zM2.5 8l5.5-5.5M2.5 13.5l11-11M8 13.5 13.5 8",
  reset: "M4 6a4.5 4.5 0 1 1-.5 3.5M3.5 2.5V6H7",
  alignLeft: "M2.5 2v12M5 4.5h8v2.5H5zM5 9.5h5V12H5z",
  alignCentre: "M8 2v12M3.5 4.5h9v2.5h-9zM5.5 9.5h5V12h-5z",
  alignRight: "M13.5 2v12M3 4.5h8v2.5H3zM6 9.5h5V12H6z",
  alignTop: "M2 2.5h12M4.5 5v8H7V5zM9.5 5v5H12V5z",
  alignMiddle: "M2 8h12M4.5 3.5v9H7v-9zM9.5 5.5v5H12v-5z",
  alignBottom: "M2 13.5h12M4.5 3v8H7V3zM9.5 6v5H12V6z",
  spreadAcross: "M2.5 2v12M13.5 2v12M6.5 4.5h3v7h-3z",
  spreadDown: "M2 2.5h12M2 13.5h12M4.5 6.5v3h7v-3z",
  draw: "M2.5 5V2.5H5M11 2.5h2.5V5M13.5 11v2.5H11M5 13.5H2.5V11M8 5.5v5M5.5 8h5",
};

/** @param {keyof typeof ICONS} name */
export const icon = name => s("svg", {viewBox: "0 0 16 16", class: "icon ed-icon", "aria-hidden": "true"}, s("path", {d: ICONS[name]}));

/**
 * A button with an icon, text or both. "title" becomes its tooltip and, if it has no text, its name.
 * @param {{icon?: keyof typeof ICONS, text?: string, title?: string, keys?: string, class?: string, press: (event: MouseEvent) => void, data?: string}} options
 */
export function button({icon: name, text, title, keys, class: extra = "", press, data}) {
  const tip = [title ?? "", keys ? `(${keys})` : ""].filter(Boolean).join(" ");
  return h("button", {
    type: "button", class: `button ed-button ${text ? "" : "button-icon"} ${extra}`.trim(), title: tip || null,
    "aria-label": text ? null : title, "data-action": data, onclick: press,
  }, name && icon(name), text && h("span", {}, text));
}
