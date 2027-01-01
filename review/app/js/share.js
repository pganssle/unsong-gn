// @ts-check
// Gets reviews out of this browser and into it: GitHub comments, files, links and pasted text.

/** @import {Review, Guest, ReviewData} from "./types.js" */
/** @import {Store} from "./store.js" */

import { announce, copyText, formatDate, h, icon, openDialog, plural, toast } from "./dom.js";
import * as format from "./format.js";
import { isEmpty, settings } from "./store.js";

/** What is in a review, in words. @param {Review} review */
export function describeReview(review) {
  const pages = Object.values(review.pages);
  const comments = pages.reduce((sum, page) => sum + page.comments.length, 0);
  const verdicts = pages.filter((page) => page.verdict).length;
  const edits = pages.filter((page) => page.layout).length;
  const parts = [comments && plural(comments, "comment"), verdicts && `${plural(verdicts, "page")} reviewed`, edits && `lettering edits on ${plural(edits, "page")}`].filter(Boolean);
  return parts.join(", ") || (review.summary ? "a summary" : "empty");
}

/** The address of this page without the part after #. */
/**
 * Where others can open this comparison. The local server's own address works on this computer only,
 * so a comparison without a pull request has none.
 * @param {ReviewData} data
 */
const address = ({ local, pull }) => local ? pull?.preview ?? null : location.href.split(/[?#]/)[0];

/** @param {string} name @param {string} text @param {string} type */
export function download(name, text, type) {
  const url = URL.createObjectURL(new Blob([text], { type }));
  h("a", { href: url, download: name }).click();
  // The download has to have begun before the address goes away.
  setTimeout(() => URL.revokeObjectURL(url), 10_000);
}

/** @param {Review} review */
function fileName(review) {
  return `review-${review.pull ?? "local"}-${review.updated.slice(0, 10)}.json`;
}

/** The author is only a name in the file. On GitHub it is the account that counts. @param {Review} review @returns {Review} */
function signed(review) {
  const author = String(settings.get("author", "")).trim();
  const { author: _, ...rest } = review;
  return author ? { ...rest, author } : rest;
}

/** @param {Store} store */
export function downloadReview(store) {
  const review = signed(store.review);
  download(fileName(review), `${JSON.stringify(review, null, 1)}\n`, "application/json");
}

/**
 * @param {Store} store
 * @param {import("./data.js").Source} source
 * @param {() => void} startNew puts the review away and starts an empty one
 */
export async function openShare(store, source, startNew) {
  const { data } = source;
  if (isEmpty(store.review)) {
    openDialog("Share review", [h("p", null, "Your review is empty. Comment on a page or approve one first.")]);
    return;
  }
  const body = h("div", { class: "share-parts" });
  // Comments name the panels they are about. That is nice to have, but not worth a long wait.
  /** @type {Record<string, import("./format.js").Panels>} */
  const panels = {};
  const loading = data.pages
    .filter((page) => store.review.pages[page.id]?.comments.some((comment) => comment.marks.length))
    .map(async (page) => {
      const details = await source.getDetails(page);
      if (details) panels[page.id] = { before: format.panelsIn(details.layoutBefore, details.scriptBefore), after: format.panelsIn(details.layoutAfter, details.script) };
    });
  await Promise.race([Promise.allSettled(loading), new Promise((resolve) => setTimeout(resolve, 3000))]);
  /** @type {string[]} */
  let parts = [];
  const write = () => {
    const link = address(data);
    parts = format.toMarkdown(signed(store.review), data, { link: link && /^https?:/.test(link) ? link : null, panels });
    const copied = new Set();
    // Only offered once every part is copied. Until then, part of the review is nowhere but in this browser.
    const next = h(
      "div",
      { class: "share-next", hidden: true },
      h("p", null, "Once you've posted it, you can start a new review, so that your next export leaves these comments out. To get this one back, choose “Restore discarded review” from the ⋯ menu."),
      h("button", { type: "button", class: "button", onclick: () => (dialog.close(), startNew()) }, "Start new review"),
    );
    const took = (/** @type {number} */ index) => {
      copied.add(index);
      next.hidden = copied.size < parts.length;
    };
    const buttons = parts.map((part, index) => {
      const label = parts.length === 1 ? "Copy for GitHub" : `Copy part ${index + 1} of ${parts.length}`;
      const button = h(
        "button",
        {
          type: "button",
          class: "button button-main",
          onclick: async () => {
            const done = await copyText(part);
            if (!done) {
              toast("Couldn't copy automatically. Copy the text below instead.");
              preview.parentElement?.setAttribute("open", "");
              preview.value = part;
              preview.select();
              took(index);
              return;
            }
            took(index);
            button.replaceChildren(icon("check"), h("span", null, parts.length === 1 ? "Copied" : `Part ${index + 1} copied`));
            announce("Copied.");
            preview.value = part;
          },
        },
        icon("copy"),
        h("span", null, label),
      );
      return button;
    });
    const preview = h("textarea", { class: "preview", readonly: true, rows: 10, "aria-label": "Comment text" });
    preview.value = parts[0];
    body.replaceChildren(
      h(
        "p",
        null,
        parts.length === 1
          ? "Paste this into a comment on the pull request. Anyone can then load your review from the Reviews menu."
          : `This review is too long for one GitHub comment. Post each of the ${parts.length} parts as a separate comment.`,
      ),
      h(
        "div",
        { class: "share-actions" },
        ...buttons,
        data.pull && h("a", { class: "button", href: `${data.pull.url}#new_comment_field`, target: "_blank", rel: "noopener" }, `Open pull request #${data.pull.number}`),
      ),
      h("details", null, h("summary", null, "Preview"), preview),
      next,
    );
  };
  try {
    write();
  } catch (error) {
    body.replaceChildren(h("p", { class: "notice" }, error instanceof Error ? error.message : String(error)));
  }

  const name = h("input", { type: "text", autocomplete: "name", maxlength: 80, value: settings.get("author", ""), onchange: () => (settings.set("author", name.value), write()) });
  const linkButton = h("button", { type: "button", class: "button" }, "Copy link");
  const linkNote = h("p", { class: "hint" }, "The link contains the whole review. It only works for short reviews.");
  linkButton.addEventListener("click", async () => {
    const link = await format.toLink(signed(store.review), address(data) ?? location.href.split(/[?#]/)[0]);
    if (!link) {
      linkNote.textContent = "This review is too long for a link. Post it on GitHub or download it.";
      announce(linkNote.textContent);
    } else if (await copyText(link)) {
      linkButton.textContent = "Link copied";
      announce("Link copied.");
    }
  });
  const dialog = openDialog("Share review", [
    h("p", { class: "hint" }, `${describeReview(store.review)}. Not posted yet.`),
    body,
    h("hr"),
    h(
      "div",
      { class: "share-others" },
      h("button", { type: "button", class: "button", onclick: () => downloadReview(store) }, "Download"),
      linkButton,
    ),
    linkNote,
    h("label", { class: "field" }, h("span", null, "Your name (for downloads and links)"), name),
  ]);
}

/**
 * The dialog with other people's reviews.
 * @param {{
 *   data: ReviewData,
 *   own: string,
 *   guests: () => readonly Guest[],
 *   refresh: () => Promise<void>,
 *   toggle: (guest: Guest, shown: boolean) => void,
 *   copy: (guest: Guest) => void,
 *   remove: (guest: Guest) => void,
 *   add: (texts: string[], from: string) => number
 * }} options
 */
export function openReviews({ data, own, guests, refresh, toggle, copy, remove, add }) {
  const list = h("div", { class: "review-list" });
  const state = h("p", { class: "hint", role: "status" });
  const draw = () => {
    list.replaceChildren(
      ...guests().map((guest) => {
        const box = h("input", { type: "checkbox", onchange: () => toggle(guest, box.checked) });
        box.checked = guest.shown;
        const missing = /** @type {any} */ (guest.review).missing?.length;
        return h(
          "div",
          { class: "review-row" },
          h("label", null, box, h("span", { class: "tag" }, guest.tag), h("span", null, h("strong", null, guest.author, guest.review.id === own ? " (posted from this browser)" : ""), h("small", null, `${formatDate(guest.date)}: ${describeReview(guest.review)}${missing ? `. ${plural(missing, "part")} missing` : ""}`))),
          guest.url && h("a", { class: "link", href: guest.url, target: "_blank", rel: "noopener" }, "Comment"),
          h("button", { type: "button", class: "link", onclick: () => copy(guest) }, "Copy to my review"),
          !guest.url && h("button", { type: "button", class: "link", onclick: () => (remove(guest), draw()) }, "Remove"),
        );
      }),
    );
  };
  const load = async () => {
    state.textContent = data.pull ? "Loading reviews…" : "";
    try {
      await refresh();
      state.textContent = !data.pull || guests().some((guest) => guest.url) ? "" : "No reviews posted yet.";
    } catch (error) {
      state.textContent = error instanceof Error ? error.message : String(error);
    }
    draw();
  };

  const accept = (/** @type {string[]} */ texts, /** @type {string} */ from) => {
    try {
      const count = add(texts, from);
      state.textContent = count ? "" : "No review found in that text.";
      if (count) paste.value = "";
    } catch (error) {
      state.textContent = error instanceof Error ? error.message : String(error);
    }
    draw();
  };
  const paste = h("textarea", { rows: 3, placeholder: "Paste a GitHub comment or review file", "aria-label": "Review to load" });
  const file = h("input", {
    type: "file",
    multiple: true,
    accept: ".json,.md,.txt,application/json,text/plain,text/markdown",
    class: "visually-hidden",
    onchange: async () => {
      const files = /** @type {File[]} */ ([...(file.files ?? [])]);
      accept(await Promise.all(files.map((each) => each.text())), files[0]?.name ?? "file");
      file.value = "";
    },
  });
  openDialog("Reviews", [
    h("p", { class: "hint" }, "Marks from other reviews are dashed and numbered A1, A2 and so on."),
    state,
    list,
    h("hr"),
    paste,
    h(
      "div",
      { class: "share-others" },
      h("button", { type: "button", class: "button", onclick: () => accept([paste.value], "pasted text") }, "Load"),
      h("label", { class: "button" }, file, "Open file…"),
    ),
  ]);
  draw();
  load();
}
