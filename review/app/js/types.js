// @ts-check
// Types only. The formats are described in review/DESIGN.md.

/** @typedef {"before" | "after"} Side */
/** @typedef {[number, number]} Point In page pixels, on a page 2048 px wide. */
/** @typedef {[number, number, number, number]} Box x0, y0, x1, y1 */
/** @typedef {"red" | "yellow" | "green" | "blue" | "magenta" | "white"} Colour */

/** @typedef {{blob: string, path: string, image: string, width: number, height: number, commit?: string, thumb?: string, remote?: boolean}} Picture  remote: image is a whole PNG on GitHub */
/**
 * @typedef {{
 *   id: string, issue: string, label: string, title: string,
 *   status: "changed" | "added" | "removed" | "moved" | "lettering" | "same",
 *   before: Picture | null, after: Picture | null, movedFrom?: string,
 *   layout: {path: string, before: boolean, after: boolean} | null,
 *   details: string | null, reader: string | null, outdated?: boolean
 * }} Page
 */
/**
 * @typedef {{
 *   format: string, repository: string,
 *   pull: {number: number, title: string, url: string, preview?: string} | null,
 *   base: {commit: string, label: string}, head: {commit: string, label: string},
 *   imageBase: string, site: string | null,
 *   local: null | {refs: string, save: string | null, fonts: string}, engineError?: string,
 *   older?: string[], pages: Page[]
 * }} ReviewData
 */
/**
 * @typedef {{
 *   layoutBefore: string | null, layoutAfter: string | null,
 *   artBefore: Picture | null, artAfter: Picture | null, script: object[] | null, scriptBefore?: object[] | null
 * }} Details
 */

/**
 * @typedef {(
 *   {type: "pin", at: Point} | {type: "box" | "ellipse", box: Box} |
 *   {type: "arrow" | "line", from: Point, to: Point} |
 *   {type: "pen", points: Point[]} | {type: "text", at: Point, text: string, size?: Point}
 * ) & {colour: Colour}} Mark
 */
/**
 * @typedef {{
 *   id: string, side: Side, text: string, created: string, resolved?: boolean, marks: Mark[], blob?: string | null
 * }} Comment
 */
/** @typedef {{path: string, base: string, changes: any[]}} LayoutEdit */
/** @typedef {"approved" | "changes" | null} Verdict */
/**
 * @typedef {{
 *   verdict: Verdict, blobs: {before: string | null, after: string | null},
 *   comments: Comment[], layout: LayoutEdit | null
 * }} PageReview
 */
/**
 * @typedef {{
 *   format: "unsong-review/1", id: string, author?: string, created: string, updated: string,
 *   repository: string, pull: number | null, base: string, head: string,
 *   summary: string, pages: Record<string, PageReview>, missing?: number[]
 * }} Review
 */

/**
 * Somebody else's review, and whether its marks are on the pages at the moment.
 * @typedef {{review: Review, author: string, date: string, url: string | null, shown: boolean, tag: string}} Guest
 */

export {};
