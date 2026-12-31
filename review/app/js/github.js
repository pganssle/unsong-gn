// @ts-check
// Reads the reviews that people posted as comments on the pull request. It never writes anything.
//
// Without signing in, GitHub answers 60 requests an hour for each address. So answers are kept,
// asked for again at most once a minute, and an old one is better than none.

/** @import {Review, ReviewData} from "./types.js" */

import { fromMarkdown } from "./format.js";

const API = "https://api.github.com";
const CACHE = "unsong-review-github";
const FRESH = 60_000;
const MOST_PAGES = 10;

/** @typedef {{id: number, body: string, created_at: string, updated_at: string, html_url: string, user: {login: string} | null}} GitHubComment */
/** @typedef {{review: Review, author: string, date: string, url: string}} PostedReview */

/** An error with a message for the reader. */
export class GitHubError extends Error {}

/** @param {string} url @param {boolean} [again]  ask GitHub even if there is a recent answer @returns {Promise<Response>} */
async function get(url, again = false) {
  // The cache is missing in some private windows and on plain http. It works without, too.
  const cache = await globalThis.caches?.open(CACHE).catch(() => null);
  const old = (await cache?.match(url).catch(() => null)) ?? null;
  if (old && !again && Date.now() - Number(old.headers.get("x-kept")) < FRESH) return old;
  /** @type {Record<string, string>} */
  const headers = { Accept: "application/vnd.github+json" };
  const etag = old?.headers.get("etag");
  if (etag) headers["If-None-Match"] = etag;
  /** @type {Response} */
  let response;
  try {
    // The browser's own cache would hide the 304.
    response = await fetch(url, { headers, cache: "no-store" });
  } catch {
    if (old) return old;
    throw new GitHubError("Couldn't reach GitHub.");
  }
  const found = response.status === 304 && old ? old : response;
  if (found.ok) {
    const kept = new Headers({ "x-kept": String(Date.now()) });
    for (const name of ["etag", "link", "content-type"]) {
      const value = found.headers.get(name);
      if (value) kept.set(name, value);
    }
    const body = await found.arrayBuffer();
    await cache?.put(url, new Response(body, { headers: kept })).catch(() => {});
    return new Response(body, { headers: kept });
  }
  if (old) return old;
  if (response.status === 403 || response.status === 429) {
    const reset = Number(response.headers.get("x-ratelimit-reset"));
    const when = reset ? ` It starts again at ${new Date(reset * 1000).toLocaleTimeString(undefined, { hour: "2-digit", minute: "2-digit" })}.` : "";
    throw new GitHubError(`GitHub's rate limit was reached.${when} You can still paste a comment's text here.`);
  }
  if (response.status === 404) throw new GitHubError("Comment or pull request not found.");
  throw new GitHubError(`GitHub returned an error (${response.status}).`);
}

/** @param {readonly GitHubComment[]} comments @returns {PostedReview[]} */
export function findReviews(comments) {
  /** @type {Map<string, GitHubComment[]>} */
  const byAuthor = new Map();
  for (const comment of comments) {
    const author = comment.user?.login ?? "ghost";
    byAuthor.set(author, [...(byAuthor.get(author) ?? []), comment]);
  }
  // One author at a time, because anybody can post something with the id of someone else's review.
  return [...byAuthor].flatMap(([author, own]) =>
    fromMarkdown(own.map((comment) => comment.body ?? "")).map((review) => {
      // The last comment with this review is the one to link to.
      const comment = own.findLast((each) => each.body?.includes(review.id)) ?? own[own.length - 1];
      return { review, author, date: comment.updated_at ?? comment.created_at, url: comment.html_url };
    }),
  ).sort((a, b) => b.date.localeCompare(a.date));
}

/** The reviews in a pull request's comments, newest first. @param {ReviewData} data @param {{again?: boolean}} [options]  again: don't settle for a recent answer @returns {Promise<PostedReview[]>} */
export async function listReviews(data, { again = false } = {}) {
  if (!data.pull) return [];
  /** @type {GitHubComment[]} */
  const comments = [];
  for (let page = 1; page <= MOST_PAGES; page += 1) {
    const response = await get(`${API}/repos/${data.repository}/issues/${data.pull.number}/comments?per_page=100&page=${page}`, again);
    comments.push(...(await response.json()));
    if (!response.headers.get("link")?.includes('rel="next"')) break;
  }
  return findReviews(comments);
}

/** One comment, with the other parts of the review if it has any. @param {ReviewData} data @param {string} id @returns {Promise<PostedReview[]>} */
export async function readComment(data, id) {
  if (!/^\d+$/.test(id)) throw new GitHubError("Invalid comment number in the link.");
  const response = await get(`${API}/repos/${data.repository}/issues/comments/${id}`);
  /** @type {GitHubComment} */
  const comment = await response.json();
  const found = findReviews([comment]);
  if (!found.length) throw new GitHubError("No review found in that comment.");
  if (!found.some(({ review }) => review.missing?.length)) return found;
  const ids = new Set(found.map(({ review }) => review.id));
  const all = (await listReviews(data)).filter(({ review, author }) => ids.has(review.id) && author === comment.user?.login);
  return all.length ? all : found;
}

/** A picture that isn't on the branch any more. @param {string} repository @param {string} blob @returns {Promise<string>} a URL for this page only */
export async function readBlob(repository, blob) {
  if (!/^[0-9a-f]{7,64}$/.test(blob)) throw new GitHubError("The review refers to an invalid image.");
  let response;
  try {
    response = await fetch(`${API}/repos/${repository}/git/blobs/${blob}`, { headers: { Accept: "application/vnd.github.raw+json" } });
  } catch {
    throw new GitHubError("Couldn't reach GitHub.");
  }
  if (!response.ok) throw new GitHubError("Couldn't load the image from GitHub.");
  return URL.createObjectURL(new Blob([await response.arrayBuffer()], { type: "image/png" }));
}
