// @ts-check
// Loads review.json and works out where everything it names is.

/** @import {ReviewData, Page, Picture, Side, Details} from "./types.js" */

const PREVIEW_WIDTH = 1400;

export class Source {
  /**
   * @param {ReviewData} data
   * @param {string} url of review.json
   */
  constructor(data, url) {
    this.data = data;
    this.url = url;
    /** The pull request as a whole, if this only compares some versions of it. @type {Source} */
    this.whole = this;
    this.images = new URL(data.imageBase, url).href;
    /** @type {Map<string, Promise<Details>>} */
    this.details = new Map();
    this.byId = new Map(data.pages.map((page, index) => [page.id, index]));
  }

  /** @param {string} path given relative to review.json */
  resolve(path) {
    return new URL(path, this.url).href;
  }

  /** @param {Picture} picture */
  preview(picture) {
    return new URL(picture.image, this.images).href;
  }

  /** @param {Picture} picture */
  thumbnail(picture) {
    return new URL(picture.thumb ?? picture.image, this.images).href;
  }

  /** The PNG as it is in the repository. @param {Picture} picture @param {Side} side */
  full(picture, side) {
    // Previews are only made smaller, never larger. So a narrow one has all the pixels there are.
    if (picture.width < PREVIEW_WIDTH || picture.remote) return this.preview(picture);
    if (this.data.local) return new URL(`full/${picture.blob}.png`, this.images).href;
    const commit = picture.commit ?? (side === "before" ? this.data.base.commit : this.data.head.commit);
    return this.raw(commit, picture.path);
  }

  /** A file on GitHub. @param {string} commit @param {string} path */
  raw(commit, path) {
    return `https://raw.githubusercontent.com/${this.data.repository}/${commit}/${path.split("/").map(encodeURIComponent).join("/")}`;
  }

  /** The layouts, script and clean art of a page. @param {Page} page @returns {Promise<Details | null>} */
  async getDetails(page) {
    if (!page.details) return null;
    let promise = this.details.get(page.id);
    if (!promise) {
      promise = fetchJson(this.resolve(page.details));
      this.details.set(page.id, promise);
      // A failure (offline, say) shouldn't stay.
      promise.catch(() => this.details.delete(page.id));
    }
    return promise;
  }
}

/** @param {string} url @param {RequestInit} [options] */
export async function fetchJson(url, options) {
  const response = await fetch(url, options);
  if (!response.ok) throw new Error(`${new URL(url).pathname}: ${response.status} ${response.statusText}`);
  return response.json();
}

/** @param {string} url @returns {Promise<Source>} */
export async function loadSource(url) {
  const absolute = new URL(url, document.baseURI).href;
  const data = await fetchJson(absolute);
  if (data.format !== "unsong-review-data/1") throw new Error("review.json is in a format that this version of the tool doesn't know.");
  return new Source(data, absolute);
}

/** The status in words. @type {Record<Page["status"], string>} */
export const STATUS = { changed: "Changed", added: "New", removed: "Removed", moved: "Moved", lettering: "Files only", same: "Unchanged" };

/** What a status means, for tooltips. @param {Page} page */
export function describeStatus(page) {
  switch (page.status) {
    case "added":
      return "New page";
    case "removed":
      return "Removed page";
    case "moved":
      return `Moved from ${page.movedFrom ?? "another page"}, not changed`;
    case "lettering":
      return "Layout or clean art changed, finished page did not";
    case "same":
      return "Not changed since that version";
    default:
      return "Changed page";
  }
}
