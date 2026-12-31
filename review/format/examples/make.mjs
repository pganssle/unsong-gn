// Writes the Markdown of the examples again: node review/format/examples/make.mjs
// The tests check that these files are up to date, so a change in the wording shows up in a diff.
import {readFileSync, writeFileSync} from "node:fs";
import {toMarkdown} from "../../app/js/format.js";

const read = name => JSON.parse(readFileSync(new URL(name, import.meta.url), "utf8"));
const {data, link, panels} = read("page-data.json");
for (const name of ["comments", "lettering", "approval"]) {
  const [text] = toMarkdown(read(`${name}.json`), data, {link, panels});
  writeFileSync(new URL(`${name}.md`, import.meta.url), text);
}
