// The lettering engine: measures and draws a page's words as letter_page.py does.
//
// The work happens in engine.wasm, which is made from review/engine. This file only passes JSON in and out of its
// memory, and remembers the parts of a page that didn't change. See "The engine" in review/DESIGN.md.

// The same numbers are in review/engine/src/lib.rs.
const FONT_ROLES = 0;
const SCHEMA = 1;
const SCENE = 2;
const EVEN_BREAKS = 3;
const APPLY_CHANGES = 4;

const encoder = new TextEncoder();
const decoder = new TextDecoder();

export class Engine {
  #module;
  #exports;
  #roles;
  #schema;
  /** The fonts in use by role, to load them again if the module has to start over. */
  #fonts = new Map();
  /** Items and ops of earlier scenes, by the numbers that the module gave them. */
  #known = new Map();
  /** The groups of the last scene, by number. */
  #groups = new Map();

  constructor(module) {
    this.#module = module;
    this.#start();
    this.#roles = this.#call(FONT_ROLES, null);
    this.#schema = this.#call(SCHEMA, null);
  }

  /** The typefaces that the lettering uses, and the fonts that can stand in for them. */
  fontRoles() {
    return this.#roles;
  }

  /** Use the bytes of a TrueType or OpenType font for a role. Throws if they aren't one. */
  setFont(role, bytes) {
    const index = this.#roles.findIndex((known) => known.role === role);
    if (index < 0) throw new Error(`There is no font role called ${role}.`);
    this.#run(() => this.#sendFont(index, bytes));
    this.#fonts.set(index, bytes);
    this.#known.clear();
    this.#groups.clear();
  }

  /** The voices and every field of an item or a layout. */
  schema() {
    return this.#schema;
  }

  /**
   * Measure and draw a page. An item or a group that is the same as in the last scene is the same object, so
   * compare them with === to see what to redraw. Don't change them.
   */
  scene({ layout, script = null, height = 3072 }) {
    const found = this.#call(SCENE, { layout, script, height });
    for (const [id, part] of Object.entries(found.fresh)) this.#known.set(Number(id), part);
    const groups = found.groups.map((id, i) => {
      // Inserting an item moves the others along without changing what they look like.
      const old = this.#groups.get(id);
      const items = found.members[i];
      return old && String(old.items) === String(items) ? old : { items, ops: this.#known.get(id) };
    });
    const items = found.items.map((id) => this.#known.get(id));
    this.#groups = new Map(found.groups.map((id, i) => [id, groups[i]]));
    if (found.forget) {
      const current = new Set([...found.items, ...found.groups]);
      for (const id of this.#known.keys()) if (!current.has(id)) this.#known.delete(id);
    }
    return { items, groups, problems: found.problems, advisories: found.advisories };
  }

  /** The number of words on each line that makes the lines as even as possible. */
  evenBreaks({ item, script = null, lines }) {
    return this.#call(EVEN_BREAKS, { item, script, lines });
  }

  /** Change the text of a layout file, and leave everything else in it as it was. Throws if a change isn't allowed. */
  applyChanges(text, changes) {
    return this.#call(APPLY_CHANGES, { text, changes });
  }

  #start() {
    this.#exports = new WebAssembly.Instance(this.#module).exports;
  }

  #call(what, request) {
    const bytes = encoder.encode(JSON.stringify(request));
    return this.#run(() => this.#exports.engine_call(what, this.#send(bytes), bytes.length));
  }

  /** Copy bytes into the module's memory. The function that they are for frees them. */
  #send(bytes) {
    const data = this.#exports.engine_alloc(bytes.length);
    new Uint8Array(this.#exports.memory.buffer, data, bytes.length).set(bytes);
    return data;
  }

  #sendFont(index, bytes) {
    return this.#exports.engine_set_font(index, this.#send(bytes), bytes.length);
  }

  #run(call) {
    let answer;
    try {
      const start = call();
      answer = decoder.decode(new Uint8Array(this.#exports.memory.buffer, start, this.#exports.engine_length()));
    } catch (error) {
      // The module stops for good if it finds a fault in itself. A fresh one can still handle everything else.
      this.#restart();
      throw new Error("The lettering engine couldn't handle this.", { cause: error });
    }
    const { ok, error } = JSON.parse(answer);
    if (error !== undefined) throw new Error(error);
    return ok;
  }

  #restart() {
    this.#known.clear();
    this.#groups.clear();
    this.#start();
    for (const [index, bytes] of this.#fonts) this.#sendFont(index, bytes);
  }
}

async function fetched(url) {
  const response = await fetch(url);
  if (!response.ok) throw new Error(`${url} can't be loaded (${response.status}).`);
  return response;
}

async function compiled(url) {
  const response = await fetched(url);
  // Compiling while it downloads needs the right content type, which not every server sends.
  if (response.headers.get("Content-Type")?.startsWith("application/wasm")) return WebAssembly.compileStreaming(response);
  return WebAssembly.compile(await response.arrayBuffer());
}

/** Load the engine with its open fonts. `appUrl` is the folder of the app, ending in a slash. */
export async function loadEngine(appUrl) {
  const base = new URL(appUrl, document.baseURI);
  const module = compiled(new URL("engine.wasm", base));
  const engine = new Engine(await module);
  const files = new Map();
  for (const { fallback } of engine.fontRoles()) {
    if (!files.has(fallback)) files.set(fallback, fetched(new URL(fallback, base)).then((response) => response.arrayBuffer()));
  }
  await Promise.all(
    engine.fontRoles().map(async ({ role, fallback }) => engine.setFont(role, new Uint8Array(await files.get(fallback)))),
  );
  return engine;
}
