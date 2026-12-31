// @ts-check
// Small helpers for building the page. There is deliberately no way to pass HTML.

import { ICONS } from "./icons.js";

const SVG = "http://www.w3.org/2000/svg";

/**
 * Creates an element. `on…` props are listeners, `class` and `dataset` do what they say,
 * `true` and `false` set or leave out an attribute, and strings become text nodes.
 * @param {string} tag
 * @param {Record<string, any> | null} [props]
 * @param {...any} children
 * @returns {any}
 */
export function h(tag, props, ...children) {
  const element = document.createElement(tag);
  for (const [name, value] of Object.entries(props ?? {})) {
    if (value == null || value === false) continue;
    if (name.startsWith("on")) element.addEventListener(name.slice(2), value);
    else if (name === "dataset") Object.assign(element.dataset, value);
    else if (name === "value") /** @type {any} */ (element).value = value;
    else element.setAttribute(name, value === true ? "" : String(value));
  }
  element.append(...children.flat().filter((child) => child != null && child !== false));
  return element;
}

/**
 * @param {string} tag
 * @param {Record<string, any>} [attributes]
 * @param {...Element} children
 * @returns {any}
 */
export function s(tag, attributes = {}, ...children) {
  const element = document.createElementNS(SVG, tag);
  for (const [name, value] of Object.entries(attributes)) {
    if (value != null) element.setAttribute(name, String(value));
  }
  element.append(...children);
  return element;
}

/** @param {keyof typeof ICONS} name */
export function icon(name) {
  return s("svg", { viewBox: "0 0 16 16", class: "icon", "aria-hidden": "true" }, ...ICONS[name].map((d) => s("path", { d })));
}

/**
 * A button with an icon. The label is always there for screen readers and as a tooltip.
 * @param {keyof typeof ICONS} name
 * @param {string} label
 * @param {() => void} action
 * @param {{key?: string, text?: boolean, class?: string}} [options]
 */
export function iconButton(name, label, action, options = {}) {
  return h(
    "button",
    {
      type: "button",
      class: `button ${options.text ? "" : "button-icon"} ${options.class ?? ""}`,
      title: options.key ? `${label} (${options.key})` : label,
      "aria-label": label,
      onclick: action,
    },
    icon(name),
    options.text ? h("span", null, label) : null,
  );
}

/** Tells screen readers something that sighted people see happen. @param {string} text */
export function announce(text) {
  const live = document.getElementById("live");
  if (live) live.textContent = text;
}

/** @type {number | undefined} */
let toastTimer;

/**
 * Shows a short message at the bottom, with at most one action.
 * @param {string} text
 * @param {{label: string, action: () => void} | null} [action]
 */
export function toast(text, action = null) {
  document.querySelector(".toast")?.remove();
  clearTimeout(toastTimer);
  const box = h(
    "div",
    { class: "toast" },
    h("span", null, text),
    action && h("button", { type: "button", class: "button", onclick: () => (box.remove(), action.action()) }, action.label),
    iconButton("close", "Dismiss", () => box.remove()),
  );
  document.body.append(box);
  announce(text);
  // An action needs time to be noticed and reached.
  toastTimer = window.setTimeout(() => box.remove(), action ? 15000 : 5000);
}

/**
 * Opens a modal dialog. The browser's own <dialog> keeps the focus inside, and gives it back.
 * @param {string} title
 * @param {any[]} content
 * @param {{class?: string}} [options]
 * @returns {HTMLDialogElement}
 */
export function openDialog(title, content, options = {}) {
  const dialog = h(
    "dialog",
    { class: `dialog ${options.class ?? ""}`, "aria-label": title },
    h("header", null, h("h2", { tabindex: -1, autofocus: true }, title), iconButton("close", "Close", () => dialog.close())),
    h("div", { class: "dialog-body" }, ...content),
  );
  dialog.addEventListener("close", () => dialog.remove());
  // A click on the backdrop lands on the dialog itself.
  dialog.addEventListener("pointerdown", (/** @type {PointerEvent} */ event) => {
    const box = dialog.getBoundingClientRect();
    const inside = event.clientX >= box.left && event.clientX <= box.right && event.clientY >= box.top && event.clientY <= box.bottom;
    if (event.target === dialog && !inside) dialog.close();
  });
  document.body.append(dialog);
  dialog.showModal();
  return dialog;
}

/**
 * Asks before something that can't simply be done again.
 * @param {string} title
 * @param {string} text
 * @param {string} yes
 * @param {string} [no]
 * @returns {Promise<boolean>}
 */
export function confirmDialog(title, text, yes, no = "Keep") {
  return new Promise((resolve) => {
    let answer = false;
    const dialog = openDialog(title, [
      h("p", null, text),
      h(
        "div",
        { class: "dialog-actions" },
        h("button", { type: "button", class: "button", onclick: () => dialog.close() }, no),
        h("button", { type: "button", class: "button button-danger", onclick: () => ((answer = true), dialog.close()) }, yes),
      ),
    ]);
    dialog.addEventListener("close", () => resolve(answer));
  });
}

/**
 * @param {string} text
 * @returns {Promise<boolean>} whether it is on the clipboard
 */
export async function copyText(text) {
  try {
    await navigator.clipboard.writeText(text);
    return true;
  } catch {
    // Without a secure context or permission there is still the old way.
    const area = h("textarea", { class: "visually-hidden", readonly: true });
    area.value = text;
    (document.querySelector("dialog[open]") ?? document.body).append(area);
    area.select();
    const copied = document.execCommand("copy");
    area.remove();
    return copied;
  }
}

/** @param {string} iso */
export function formatDate(iso) {
  const date = new Date(iso);
  if (Number.isNaN(date.getTime())) return "";
  return date.toLocaleString(undefined, { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" });
}

/** @param {number} count @param {string} one @param {string} [many] */
export function plural(count, one, many = `${one}s`) {
  return `${count} ${count === 1 ? one : many}`;
}
