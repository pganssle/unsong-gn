// @ts-check
// Chooses what to compare, when the page comes from the server on this computer.

/** @import {Source} from "./data.js" */
/** @import {Store} from "./store.js" */

import { fetchJson } from "./data.js";
import { h, openDialog } from "./dom.js";
import { versionChoices } from "./versions.js";

/** @typedef {{ref: string, label: string, detail?: string, pull?: number}} Option */
/** @typedef {{current: {base: string, head: string, direct: boolean, pull: number | null}, groups: {label: string, options: Option[]}[]}} Refs */

/** @param {Record<string, string>} query */
function open(query) {
  const url = new URL(location.href);
  url.search = new URLSearchParams(query).toString();
  url.hash = "";
  location.assign(url);
}

/** @param {Source} source @param {Store} store */
export async function openPicker(source, store) {
  const { local } = source.data;
  if (!local) return;
  const body = h("div", null, h("p", { class: "hint" }, "Loading branches…"));
  openDialog("Compare versions", [source.data.pull && versionChoices(source, store), source.data.pull && h("hr"), body]);
  /** @type {Refs} */
  let refs;
  try {
    refs = await fetchJson(source.resolve(local.refs));
  } catch (error) {
    body.replaceChildren(h("p", { class: "notice" }, `Couldn't list branches: ${error instanceof Error ? error.message : error}`));
    return;
  }
  const { current, groups } = refs;
  const pulls = groups.flatMap((group) => group.options.filter((option) => option.pull));
  // A list to choose from that also takes anything else git understands, such as HEAD~3.
  const choices = h(
    "datalist",
    { id: "refs" },
    ...groups.flatMap((group) => group.options.filter((option) => !option.pull).map((option) => h("option", { value: option.ref }, [option.label, option.detail].filter(Boolean).join(" · ")))),
  );
  const field = (/** @type {string} */ label, /** @type {string} */ value) => {
    const input = h("input", { type: "text", list: "refs", value, autocomplete: "off", autocapitalize: "off", spellcheck: "false", required: true });
    // With a value in it, the browser would only offer what matches that.
    input.addEventListener("focus", () => input.select());
    return { input, element: h("label", { class: "field" }, h("span", null, label), input) };
  };
  const base = field("Before", current.base);
  const head = field("After", current.head);
  const direct = h("input", { type: "checkbox" });
  direct.checked = current.direct;
  const form = h(
    "form",
    {
      class: "picker",
      onsubmit: (/** @type {Event} */ event) => {
        event.preventDefault();
        open({ base: base.input.value.trim(), head: head.input.value.trim(), ...(direct.checked ? { direct: "1" } : {}) });
      },
    },
    base.element,
    head.element,
    h("p", { class: "hint" }, "Branch, tag or commit. WORKTREE means your uncommitted files."),
    h("label", { class: "check" }, direct, h("span", null, "Compare directly instead of from the merge base")),
    h("button", { type: "submit", class: "button button-main" }, "Compare"),
  );
  body.replaceChildren(
    choices,
    source.data.pull ? h("details", null, h("summary", null, "Compare other branches or files on this computer"), form) : form,
    ...(pulls.length
      ? [
          h("h3", null, "Open pull requests"),
          h("div", { class: "pull-list" }, ...pulls.map((option) => h("button", { type: "button", class: "link", "aria-current": option.pull === current.pull ? "true" : null, onclick: () => open({ pull: String(option.pull) }) }, option.label, option.detail && h("small", null, option.detail)))),
        ]
      : []),
  );
}
