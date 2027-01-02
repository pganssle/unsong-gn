// @ts-check
// Compares a pull request with an earlier version of itself, such as the one that a review was about.
//
// review.json only has the pull request as a whole. What an earlier commit contained comes from GitHub, which
// keeps commits that were reviewed even after the branch was pushed again without them. The address says what
// is compared: changes.html?from=COMMIT&to=COMMIT, where a missing one is the base or the newest version.

/** @import {Page, Picture, Details, Review} from "./types.js" */
/** @import {Store} from "./store.js" */

import { Source } from "./data.js";
import { formatDate, h, openDialog } from "./dom.js";
import { listCommits, listReviewed, listReviews, readTree } from "./github.js";
import { isEmpty } from "./store.js";

const COMMIT = /^(?:[0-9a-f]{40}|[0-9a-f]{64})$/;

/** @typedef {{commit: string, files: ReadonlyMap<string, string>, paths: ReadonlyMap<string, string>}} Version  paths: by blob */

/** What the address asks for, or null for the whole pull request. @param {string} search */
function versionsIn(search) {
  const query = new URLSearchParams(search);
  const [from, to] = [query.get("from"), query.get("to")];
  return from || to ? { from, to } : null;
}

/** The address of a comparison. It keeps the page that is open. @param {{from?: string | null, to?: string | null}} versions */
export function addressOf({ from, to }) {
  const url = new URL(location.href);
  for (const [name, value] of Object.entries({ from, to })) {
    if (value) url.searchParams.set(name, value);
    else url.searchParams.delete(name);
  }
  url.hash = url.hash.split("?")[0];
  return url.href;
}

/** @param {string} repository @param {string} commit @returns {Promise<Version>} */
async function readVersion(repository, commit) {
  const files = await readTree(repository, commit);
  return { commit, files, paths: new Map([...files].map(([path, blob]) => [blob, path])) };
}

class VersionSource extends Source {
  /** @param {import("./types.js").ReviewData} data @param {Source} whole @param {Version | null} from @param {Version | null} to */
  constructor(data, whole, from, to) {
    super(data, whole.url);
    this.whole = whole;
    this.versions = { from, to };
  }

  /** @param {Page} page @returns {Promise<Details | null>} */
  async getDetails(page) {
    const details = await this.whole.getDetails(page);
    const path = page.layout?.path;
    if (!details || !path) return details;
    const { from, to } = this.versions;
    const [layoutBefore, layoutAfter] = await Promise.all([from ? this.readText(from, path) : details.layoutBefore, to ? this.readText(to, path) : details.layoutAfter]);
    return { ...details, layoutBefore, layoutAfter, ...(from && { scriptBefore: null, artBefore: null }), ...(to && { script: null, artAfter: null }) };
  }

  /** @param {Version} version @param {string} path @returns {Promise<string | null>} */
  async readText({ commit }, path) {
    // Only the outlines of the panels come from this, so the page does without if it can't be had.
    const response = await fetch(this.raw(commit, path)).catch(() => null);
    return response?.ok ? response.text() : null;
  }
}

/** The versions that were reviewed, and the reviews of one of them. @param {import("./types.js").ReviewData} data @param {string | null} commit */
export async function reviewsOf(data, commit) {
  const reviewed = await listReviewed(data);
  const reviews = (await listReviews(data)).filter(({ review, author }) => reviewed.some((each) => each.commit === commit && each.id === review.id && each.author === author));
  return { reviewed, reviews };
}

/**
 * @param {Source} whole the pull request as a whole
 * @param {Store} store
 * @param {string} search of the address
 * @returns {Promise<Source>}
 */
export async function compareVersions(whole, store, search) {
  const { from, to } = versionsIn(search) ?? { from: null, to: null };
  const { data } = whole;
  for (const commit of [from, to]) if (commit && !COMMIT.test(commit)) throw new Error("Invalid commit hash in URL.");
  const [older, newer, posted] = await Promise.all([
    from ? readVersion(data.repository, from) : null,
    to ? readVersion(data.repository, to) : null,
    // Without them, the comparison only lacks the dates and the unchanged pages with comments.
    reviewsOf(data, from).catch(() => ({ reviewed: [], reviews: [] })),
  ]);
  const { reviewed } = posted;
  const reviews = [store.review, ...posted.reviews.map(({ review }) => review)];
  const pages = comparePages(whole, older, newer, reviews);
  const label = (/** @type {string} */ commit) => {
    const review = reviewed.find((each) => each.commit === commit);
    return review ? `${commit.slice(0, 7)}, reviewed ${formatDate(review.date)}` : commit.slice(0, 7);
  };
  return new VersionSource(
    { ...data, base: from ? { commit: from, label: label(from) } : data.base, head: to ? { commit: to, label: label(to) } : data.head, pages },
    whole,
    older,
    newer,
  );
}

/** @param {Source} whole @param {Version | null} from @param {Version | null} to @param {readonly Review[]} reviews @returns {Page[]} */
function comparePages(whole, from, to, reviews) {
  const { data } = whole;
  const copies = new Set(data.older);
  const here = new Map(data.pages.flatMap((page) => [page.before, page.after]).flatMap((picture) => (picture ? [[picture.blob, picture]] : [])));
  /** @param {Version} version @param {string} path @param {Picture} like @returns {Picture | null} */
  const pictureIn = ({ commit, files }, path, like) => {
    const blob = files.get(path);
    if (!blob) return null;
    const known = here.get(blob);
    if (known) return { ...known, commit, path };
    const copy = `read/images/${blob.slice(0, 20)}.webp`;
    if (copies.has(copy)) return { blob, path, commit, image: copy, width: 1400, height: Math.round((1400 * like.height) / like.width) };
    return { blob, path, commit, image: whole.raw(commit, path), width: 2048, height: Math.round((2048 * like.height) / like.width), remote: true };
  };
  return data.pages.flatMap((page) => {
    const like = /** @type {Picture} */ (page.after ?? page.before);
    const after = to ? pictureIn(to, like.path, like) : page.after;
    let before = from ? pictureIn(from, like.path, like) : page.before;
    /** @type {Page["status"]} */
    let status = !before ? "added" : !after ? "removed" : before.blob === after.blob ? "same" : "changed";
    let movedFrom;
    const elsewhere = after && from && status !== "same" ? from.paths.get(after.blob) : undefined;
    if (from && elsewhere) {
      before = pictureIn(from, elsewhere, like);
      status = "moved";
      movedFrom = `page ${Number(/(\d+)\.png$/.exec(elsewhere)?.[1])}`;
    }
    if (!before && !after) return [];
    // A page that should have changed and didn't is worth seeing.
    const noted = reviews.some(({ pages }) => pages[page.id]?.layout || pages[page.id]?.comments.some((comment) => !comment.resolved));
    if ((status === "same" || status === "moved") && !noted) return [];
    const { movedFrom: _, ...rest } = page;
    return [{ ...rest, before, after, status, ...(movedFrom && { movedFrom }), ...(to && { outdated: true }) }];
  });
}

/** @param {string} href @param {string} label @param {string} detail @param {boolean} current */
const choice = (href, label, detail, current) => h("a", { class: "link", href, "aria-current": current ? "true" : null }, label, h("small", null, detail));

/**
 * What can be chosen for a pull request: everything, what changed since a review, or any two of its commits.
 * @param {Source} source @param {Store} store
 */
export function versionChoices(source, store) {
  const { data } = source.whole;
  const now = versionsIn(location.search);
  const body = h("div", { class: "versions" }, h("p", { class: "hint", role: "status" }, "Loading versions…"));
  const everything = choice(addressOf({}), "Whole pull request", `${data.base.label} → latest`, !now);
  const load = async () => {
    const [posted, commits] = await Promise.all([listReviewed(data), listCommits(data)]);
    /** @type {Map<string, string>} */
    const reviewed = new Map();
    const { review } = store;
    if (!isEmpty(review) && COMMIT.test(review.head) && review.head !== data.head.commit) reviewed.set(review.head, "Your review in this browser");
    for (const { commit, author, date } of posted) {
      if (COMMIT.test(commit) && commit !== data.head.commit && !reviewed.has(commit)) reviewed.set(commit, `${author}, ${formatDate(date)}`);
    }
    const options = (/** @type {string} */ name, /** @type {string} */ first, /** @type {string} */ value) => {
      const group = (/** @type {string} */ label, /** @type {[string, string][]} */ entries) => entries.length > 0 && h("optgroup", { label }, ...entries.map(([commit, text]) => h("option", { value: commit }, `${commit.slice(0, 7)} ${text}`)));
      const select = h("select", { name }, h("option", { value: "" }, first), group("Reviewed versions", [...reviewed]), group("Commits", commits.filter(({ commit }) => commit !== data.head.commit && !reviewed.has(commit)).map(({ commit, title }) => [commit, title])));
      select.value = value;
      // The address can name a commit that isn't in the list.
      if (value && select.value !== value) select.append(h("option", { value, selected: true }, value.slice(0, 7)));
      return { select, field: h("label", { class: "field" }, h("span", null, name === "from" ? "Before" : "After"), select) };
    };
    const from = options("from", `${data.base.label} (base)`, now?.from ?? "");
    const to = options("to", "Latest version", now?.to ?? "");
    body.replaceChildren(
      h("div", { class: "pull-list" }, everything),
      h("h3", null, "Changes since a review"),
      reviewed.size
        ? h("div", { class: "pull-list" }, ...[...reviewed].map(([commit, text]) => choice(addressOf({ from: commit }), text, commit.slice(0, 7), now?.from === commit && !now.to)))
        : h("p", { class: "hint" }, "No earlier reviewed versions found, or nothing has changed since the last review."),
      h("h3", null, "Other versions"),
      h(
        "form",
        { class: "picker", onsubmit: (/** @type {Event} */ event) => (event.preventDefault(), location.assign(addressOf({ from: from.select.value, to: to.select.value }))) },
        from.field,
        to.field,
        h("button", { type: "submit", class: "button button-main" }, "Compare"),
      ),
    );
  };
  load().catch((error) => body.replaceChildren(h("div", { class: "pull-list" }, everything), h("p", { class: "notice" }, `Couldn't list versions: ${error instanceof Error ? error.message : error}`)));
  return body;
}

/** @param {Source} source @param {Store} store */
export function openVersions(source, store) {
  openDialog("Compare versions", [versionChoices(source, store)]);
}
