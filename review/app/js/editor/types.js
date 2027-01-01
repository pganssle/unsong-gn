// @ts-check
// The shapes that the editor's modules pass to each other. review/DESIGN.md has the full contract with the
// engine and the viewer; these are the parts that the editor uses.

/**
 * @typedef {[number, number]} Point
 * @typedef {[number, number, number, number]} Box
 * @typedef {Record<string, any>} RawItem  an item as the layout file has it
 *
 * @typedef {{id: string, raw: RawItem}} Entry  an item with a name that it keeps through every edit
 * @typedef {{entries: readonly Entry[], page: Record<string, any>}} Snapshot
 *   The whole layout at one moment. Snapshots are never changed in place: an edit makes a new one that shares
 *   the entries it didn't touch. "page" has the fields next to "items", such as "panels".
 *
 * @typedef {{index: number, fields: Record<string, any>}
 *   | {index: number, remove: true}
 *   | {insert: RawItem, at: number}
 *   | {layout: Record<string, any>}} Change
 * @typedef {{path: string, base: string, changes: Change[], names?: Record<string, string>}} LayoutEdit
 *
 * @typedef {{name: string, label: string, help?: string, type: string, voices: string[] | null, default?: any,
 *   min?: number, max?: number, step?: number, options?: any[], scope: "item" | "layout", fixed?: boolean}} Field
 * @typedef {{voices: ({name: string, label: string} & Record<string, any>)[], fields: Field[]}} Schema
 *
 * @typedef {{tip: Point, root: Point, control: Point, width: number, length: number}} Tail
 * @typedef {{name: string, voice: string, shape: string, box: Box, outline: string, centre: Point, radii: Point | null, lines: string[],
 *   scriptWords: string[], breaks: number[] | null, size: number, lead: number, tracking: number, bend: number,
 *   least: Point, roomy: boolean, extent: Point, tails: Tail[], error: string | null, suggestedBreaks: number[] | null,
 *   unsupported: string[]}} ItemInfo
 * @typedef {Record<string, any> & {op: string}} Op
 * @typedef {{text: string, items: number[]}} Note
 * @typedef {{items: ItemInfo[], groups: {items: number[], ops: Op[]}[], problems: Note[], advisories: Note[]}} Scene
 *
 * @typedef {{role: string, label: string, postscriptNames: string[], fallback: string, bundled: boolean}} FontRole
 * @typedef {{
 *   fontRoles(): FontRole[],
 *   setFont(role: string, bytes: Uint8Array): void,
 *   schema(): Schema,
 *   scene(input: {layout: any, script: any, height: number}): Scene,
 *   evenBreaks(input: {item: RawItem, script: any, lines: number}): number[],
 *   applyChanges(text: string, changes: Change[]): string,
 * }} Engine
 *
 * @typedef {{
 *   element: HTMLElement, svg: SVGGElement, size: {width: number, height: number},
 *   toPage(event: {clientX: number, clientY: number}): Point, readonly scale: number,
 *   onView(callback: () => void): () => void,
 *   setPicture(which: "finished" | "art" | null): void, suspendPan(on: boolean): void,
 * }} Pane
 */
export {};
