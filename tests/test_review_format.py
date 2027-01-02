"""format.js, and how it and review_file.py read each other's reviews."""

from __future__ import annotations

import html.parser
import json
import pathlib
import re
import shutil
import subprocess
from collections.abc import Iterator, Mapping, Sequence

import pytest

hypothesis = pytest.importorskip("hypothesis")
from hypothesis import strategies as st  # noqa: E402

import review_file  # noqa: E402

FORMAT = pathlib.Path(__file__).resolve().parents[1] / "review/format"
MODULE = FORMAT.parent / "app/js/format.js"
EXAMPLES = ("comments", "lettering", "approval")
GITHUB_LIMIT = 65_536
TIME = "2026-01-31T12:00:00Z"
LINK = "https://example.org/changes.html"

# A process that answers one question for each line, because starting Node for each example would take minutes.
SERVER = """
import {createInterface} from "node:readline";
const format = await import(process.argv[1]);
for await (const line of createInterface({input: process.stdin})) {
  const {name, args} = JSON.parse(line);
  const problems = [];
  try {
    if (name === "fromMarkdown") args.push({onProblem: message => problems.push(message)});
    console.log(JSON.stringify({value: await format[name](...args) ?? null, problems, polluted: ({}).polluted ?? null}));
  } catch (error) {
    console.log(JSON.stringify({error: error.message}));
  }
}
"""


class JavaScriptError(Exception):
    pass


class Format:
    """The functions of format.js."""

    def __init__(self, process: subprocess.Popen[str]) -> None:
        self.process = process
        self.problems: Sequence[str] = ()

    def __call__(self, name: str, *args: object) -> object:
        assert self.process.stdin and self.process.stdout
        self.process.stdin.write(json.dumps({"name": name, "args": args}) + "\n")
        self.process.stdin.flush()
        answer = json.loads(self.process.stdout.readline())
        if "error" in answer:
            raise JavaScriptError(answer["error"])
        assert answer["polluted"] is None
        self.problems = answer["problems"]
        return answer["value"]


@pytest.fixture(scope="module")
def js() -> Iterator[Format]:
    if not (node := shutil.which("node")):
        pytest.skip("Node is not installed")
    command = (node, "--input-type=module", "-e", SERVER, MODULE.as_uri())
    with subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, encoding="utf-8") as process:
        yield Format(process)
        assert process.stdin
        process.stdin.close()


def example(name: str) -> Mapping[str, object]:
    return json.loads((FORMAT / f"examples/{name}.json").read_text(encoding="utf-8"))


def comment(text: str = "", marks: Sequence[object] = (), name: str = "c1", **others: object) -> dict[str, object]:
    return {"id": name, "side": "after", "text": text, "created": TIME, "marks": list(marks)} | others


def page(*comments: object, layout: object = None, verdict: str | None = None) -> dict[str, object]:
    return {"verdict": verdict, "blobs": {"before": None, "after": None}, "comments": list(comments), "layout": layout}


def review(pages: Mapping[str, object] | None = None, **others: object) -> dict[str, object]:
    return {
        "format": "unsong-review/1", "id": "01c0f1de-5a3b-4c1d-8e2f-000000000001", "created": TIME, "updated": TIME, "repository": "example/comic",
        "pull": 7, "base": "a" * 40, "head": "b" * 40, "summary": "", "pages": pages or {},
    } | others  # fmt: skip


def in_python(texts: Sequence[str]) -> Sequence[object]:
    def fail(problem: str) -> None:
        raise AssertionError(problem)

    return json.loads(json.dumps([found.as_json() for found in review_file.reviews_in(texts, fail)]))


def prose(markdown: str) -> str:
    return markdown.partition("<details>\n")[0]


# --- The examples ---


@pytest.mark.parametrize("name", EXAMPLES)
def test_examples_follow_the_schema(name: str) -> None:
    jsonschema = pytest.importorskip("jsonschema")
    schema = json.loads((FORMAT / "review.schema.json").read_text(encoding="utf-8"))
    jsonschema.Draft202012Validator.check_schema(schema)
    jsonschema.Draft202012Validator(schema).validate(example(name))


@pytest.mark.parametrize("name", EXAMPLES)
def test_examples_are_up_to_date(js: Format, name: str) -> None:
    context = example("page-data")
    written = js("toMarkdown", example(name), context["data"], {"link": context["link"], "panels": context["panels"]})
    assert written == [(FORMAT / f"examples/{name}.md").read_text(encoding="utf-8")]


@pytest.mark.parametrize("ending", ["\n", "\r\n"])
@pytest.mark.parametrize("name", EXAMPLES)
def test_both_languages_read_the_examples(js: Format, name: str, ending: str) -> None:
    text = (FORMAT / f"examples/{name}.md").read_text(encoding="utf-8").replace("\n", ending)
    assert js("fromMarkdown", [text]) == in_python([text]) == [example(name)]


@pytest.mark.parametrize("name", EXAMPLES)
def test_links(js: Format, name: str) -> None:
    link = js("toLink", example(name), LINK)
    assert isinstance(link, str) and link.startswith(f"{LINK}#?load=")
    assert js("fromLink", link) == example(name)
    [found] = review_file.read_source(link, lambda path: pytest.fail(path), pytest.fail)
    assert json.loads(json.dumps(found.review.as_json())) == example(name)


# --- Reviews of every kind ---

letters = st.characters(exclude_categories=("Cs",))
awkward = st.sampled_from(("`", "```", "~~~\n", "@octocat", "#12", "</details>", "<!--", "\n", "\r\n", "\\", "$", "\u202e", "\0", "\u2028", "> ", "&amp;", "    ", "```json unsong-review\n", "\u05d0", "🙂"))
texts = st.lists(st.one_of(awkward, st.text(letters, max_size=8)), max_size=20).map("".join)
coordinates = st.one_of(st.integers(-100, 4000), st.floats(-10_000, 10_000))
points = st.tuples(coordinates, coordinates)
colours = st.sampled_from(review_file.COLOURS)
marks = st.one_of(
    st.fixed_dictionaries({"type": st.just("pin"), "colour": colours, "at": points}),
    st.fixed_dictionaries({"type": st.sampled_from(("box", "ellipse")), "colour": colours, "box": st.tuples(*[coordinates] * 4)}),
    st.fixed_dictionaries({"type": st.sampled_from(("arrow", "line")), "colour": colours, "from": points, "to": points}),
    st.fixed_dictionaries({"type": st.just("pen"), "colour": colours, "points": st.lists(points, min_size=1, max_size=30)}),
    st.fixed_dictionaries({"type": st.just("text"), "colour": colours, "at": points, "text": texts}, optional={"size": points}),
)
values = st.one_of(st.none(), st.booleans(), st.integers(-5000, 5000), texts, st.lists(st.integers(0, 3000), max_size=4), st.lists(texts, max_size=3))
fields = st.dictionaries(st.sampled_from(("at", "tail", "lines", "angle", "from", "breaks", "quad", "join")), values, max_size=4)
changes = st.one_of(
    st.fixed_dictionaries({"index": st.integers(0, 9), "fields": fields}),
    st.fixed_dictionaries({"index": st.integers(0, 9), "remove": st.just(True)}),
    st.fixed_dictionaries({"insert": fields, "at": st.integers(0, 9)}),
    st.fixed_dictionaries({"layout": st.dictionaries(st.sampled_from(review_file.LAYOUT_FIELDS), values)}),
)
edits = st.fixed_dictionaries({"path": st.just("layouts/ch001-p001.json"), "base": st.just("c" * 40), "changes": st.lists(changes, min_size=1, max_size=4)})
comments = st.lists(st.tuples(texts, st.lists(marks, max_size=4)), max_size=3).map(lambda entries: [comment(text, found, f"c{i}") for i, (text, found) in enumerate(entries)])
pages = st.builds(lambda found, layout, verdict: page(*found, layout=layout, verdict=verdict), comments, st.none() | edits, st.sampled_from(("approved", "changes")))
reviews = st.builds(
    lambda found, summary, author: review(found, summary=summary, author=author),
    st.dictionaries(st.sampled_from(("ch001/page-001", "ch001/page-002", "ch002/page-001")), pages),
    texts,
    st.text(letters, max_size=20),
)


@hypothesis.settings(max_examples=150, deadline=None)
@hypothesis.given(reviews)
def test_round_trip(js: Format, given: Mapping[str, object]) -> None:
    written = js("toMarkdown", given, None, {"link": LINK})
    read = js("fromMarkdown", [text.replace("\n", "\r\n") for text in written])
    assert not js.problems
    assert in_python(written) == read
    # Writing rounds the marks, so it is the second round trip that has to change nothing.
    assert js("fromMarkdown", js("toMarkdown", read, None)) == read
    [again] = read
    assert list(again["pages"]) == list(given["pages"])
    clean = [review_file.plain_text(c["text"], "", 10**6) for p in given["pages"].values() for c in p["comments"]]
    assert [c["text"] for p in again["pages"].values() for c in p["comments"]] == clean


class Outline(html.parser.HTMLParser):
    """The elements of a page, and what is outside its lists."""

    def __init__(self, text: str) -> None:
        super().__init__()
        self.elements: set[str] = set()
        self.outside, self.depth = "", 0
        self.feed(text)

    def handle_starttag(self, tag: str, attrs: object) -> None:
        self.elements.add(tag)
        self.depth += tag in ("ul", "ol")

    def handle_endtag(self, tag: str) -> None:
        self.depth -= tag in ("ul", "ol")

    def handle_data(self, data: str) -> None:
        self.outside += "" if self.depth else data


def rendered(markdown: str) -> str:
    markdown_it = pytest.importorskip("markdown_it")
    return markdown_it.MarkdownIt("commonmark", {"html": True}).enable(("table", "strikethrough")).render(prose(markdown))


INLINE: Final = {"h2", "ul", "ol", "li", "p", "br", "a", "em", "strong", "s", "code", "img", "blockquote", "hr", "pre"}


@hypothesis.settings(max_examples=300, deadline=None)
@hypothesis.example("\n===\n---\na | b\n:-:\n# x\n###### y\n<details>\n[a]: http://b\n```\nopen")
@hypothesis.example("`\n`<details>`")
@hypothesis.example("\\<details> \\\\<details> \\`<details>`")
@hypothesis.example("a\n\n    ```json unsong-review\n~~~")
@hypothesis.given(st.lists(texts, min_size=1, max_size=3))
def test_words_stay_in_their_list(js: Format, words: Sequence[str]) -> None:
    given = review({"ch001/page-001": page(*(comment(text, name=f"c{i}") for i, text in enumerate(words)))})
    [written] = js("toMarkdown", given, None, {"link": LINK})
    seen = Outline(rendered(written))
    assert seen.elements <= INLINE
    assert " ".join(seen.outside.split()) == "Comic review See these comments in the viewer"
    assert len(js("fromMarkdown", [written])) == 1


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("**Bold**, _italic_, ~~gone~~ and `<b> #1 @x`", "**Bold**, _italic_, ~~gone~~ and `<b> #1 @x`"),
        ("See [the card](https://example.org/a_b#12) or https://example.org/#12", "See [the card](https://example.org/a_b#12) or https://example.org/#12"),
        ("Ask @octocat about #12", "Ask @\u2060octocat about #\u206012"),
        ("a <b>tag</b>", "a \\<b>tag\\</b>"),
        ("One:\n- two\n  - three\n\nFour", "One:\n  - two\n    - three\n\n  Four"),
        ("One\n# Two", "One\n  \\# Two"),
    ],
)
def test_markdown_in_comments(js: Format, text: str, expected: str) -> None:
    [written] = js("toMarkdown", review({"ch001/page-001": page(comment(text))}), None)
    assert f"\n- Page 1: {expected}\n\n<details>" in written


# --- Long reviews ---


@pytest.mark.parametrize(
    "pages",
    [
        pytest.param({f"ch001/page-{i:03}": page(comment("word " * 1200)) for i in range(1, 30)}, id="many pages"),
        pytest.param({"ch001/page-001": page(*(comment("*\n" * 3999, name=f"c{i}") for i in range(12)))}, id="one long page"),
        pytest.param({"ch001/page-001": page(comment("`" * 8000), comment("@a" * 4000, name="c2"), comment("$" * 8000, name="c3"))}, id="characters that need the most room"),
        pytest.param({"ch001/page-001": page(comment("x", [{"type": "text", "colour": "red", "at": [i, i], "text": "#1" * 250} for i in range(200)]))}, id="one comment with many marks"),
        pytest.param({"ch001/page-001": page(layout={"path": "a.json", "base": "c" * 40, "changes": [{"index": i, "fields": {"lines": ["x" * 900]}} for i in range(200)]})}, id="many edits"),
    ],
)
def test_long_reviews_are_divided(js: Format, pages: Mapping[str, object]) -> None:
    given = review(pages, summary="s" * 8000)
    parts = js("toMarkdown", given, None, {"link": LINK})
    assert isinstance(parts, list) and len(parts) > 1
    for number, text in enumerate(parts, 1):
        assert len(text.replace("\n", "\r\n").encode("utf-16-le")) // 2 <= GITHUB_LIMIT
        assert f"part {number} of {len(parts)}" in text
    shuffled = [*reversed(parts), parts[0]]  # one of them twice
    assert js("fromMarkdown", shuffled) == in_python(shuffled) == [given]
    assert js("toLink", given | {"summary": "".join(chr(0x4E00 + i * 7919 % 20000) for i in range(8000))}, LINK) is None

    [incomplete] = js("fromMarkdown", parts[1:])
    assert incomplete["missing"] == [1]
    assert in_python(parts[1:]) == [incomplete]


def test_pages_stay_whole_if_they_fit(js: Format) -> None:
    given = review({f"ch001/page-{i:03}": page(*(comment("word " * 1000, name=f"c{j}") for j in range(3))) for i in range(1, 6)})
    parts = js("toMarkdown", given, None)
    names = [name for text in parts for name in re.findall(r'^"(ch001/page-\d+)":', text, re.MULTILINE)]
    assert names == sorted(set(names))


def test_long_pen_strokes_get_simpler(js: Format) -> None:
    straight = [[i / 3, 100.2] for i in range(5000)]
    zigzag = [[i % 2000, (i * 7919) % 3000] for i in range(5000)]
    given = review({"ch001/page-001": page(comment("", [{"type": "pen", "colour": "red", "points": p} for p in (straight, zigzag)]))})
    [read] = js("fromMarkdown", js("toMarkdown", given, None))
    first, second = (mark["points"] for mark in read["pages"]["ch001/page-001"]["comments"][0]["marks"])
    assert first == [[0, 100], [1666, 100]]
    assert 2 < len(second) <= 1000


# --- Finding reviews in comments ---


def written(js: Format, *args: object, **others: object) -> str:
    [text] = js("toMarkdown", review(*args, **others), None)
    return text


def both(js: Format, texts: Sequence[str]) -> Sequence[Mapping[str, object]]:
    found = js("fromMarkdown", texts)
    seen: list[str] = []
    assert json.loads(json.dumps([r.as_json() for r in review_file.reviews_in(texts, seen.append)])) == found
    assert len(seen) == len(js.problems)
    return found


def test_newest_version_counts(js: Format) -> None:
    old, new = written(js, summary="old"), written(js, summary="new", updated="2026-01-31T12:00:00.5Z")
    assert [found["summary"] for found in both(js, [new, old])] == ["new"]


@pytest.mark.parametrize(
    "wrap",
    [
        pytest.param(lambda text: "\n".join(f"> {line}" for line in text.splitlines()), id="quoted in a reply"),
        pytest.param(lambda text: f"``````\n{text}\n``````", id="shown in a code block"),
        pytest.param(lambda text: text.replace("json unsong-review", "json"), id="other JSON"),
        pytest.param(lambda text: "Looks good to me", id="other comment"),
    ],
)
def test_what_is_not_a_review(js: Format, wrap: object) -> None:
    assert both(js, [wrap(written(js))]) == []
    assert not js.problems


def test_damaged_reviews_do_not_hide_others(js: Format) -> None:
    good = written(js)
    broken = good.replace('"pages"', '"pages')
    assert both(js, [broken, f"Hello!\n\n{good}\n\nBye"]) == [review()]
    assert "damaged" in js.problems[0]


def test_bare_json(js: Format) -> None:
    assert both(js, [json.dumps(review(), indent=1)]) == [review()]


# --- Bad input ---


def with_mark(**mark: object) -> object:
    return review({"ch001/page-001": page(comment("", [{"colour": "red"} | mark]))})


def with_change(change: object, **edit: object) -> object:
    return review({"ch001/page-001": page(layout={"path": "a/b.json", "base": "c" * 40, "changes": [change]} | edit)})


BAD = {
    "not an object": [],
    "no format": {},
    "other format": review(format="unsong-review/0"),
    "newer format": review(format="unsong-review/2"),
    "id": review(id="1"),
    "id with a line break": review(id=review()["id"] + "\n"),
    "time": review(created="yesterday"),
    "impossible time": review(created="2026-13-31T12:00:00Z"),
    "repository": review(repository="example/.."),
    "repository with a query": review(repository="a/b?c"),
    "commit": review(head="main"),
    "pull": review(pull="7"),
    "summary": review(summary="x" * 8001),
    "page id": review({"../page": page()}),
    "page id that names a built-in": review({"constructor": page()}),
    "too many pages": review({f"a/{i}": page() for i in range(501)}),
    "verdict": review({"a/b": page(verdict="maybe")}),
    "comment ids": review({"a/b": page(comment(), comment())}),
    "too many comments": review({"a/b": page(*(comment(name=str(i)) for i in range(301)))}),
    "side": review({"a/b": page(comment(side="left"))}),
    "resolved": review({"a/b": page(comment(resolved="no"))}),
    "mark type": with_mark(type="blink", at=[1, 1]),
    "mark colour": with_mark(type="pin", at=[1, 1], colour="url(x)"),
    "far away": with_mark(type="pin", at=[1, 1e9]),
    "text for a number": with_mark(type="pin", at=[1, "2"]),
    "true for a number": with_mark(type="pin", at=[1, True]),
    "half a box": with_mark(type="box", box=[1, 2]),
    "no points": with_mark(type="pen", points=[]),
    "too many points": with_mark(type="pen", points=[[1, 1]] * 5001),
    "path that climbs": with_change({"index": 0, "remove": True}, path="a/../../b.json"),
    "absolute path": with_change({"index": 0, "remove": True}, path="/etc/b.json"),
    "path to a script": with_change({"index": 0, "remove": True}, path="a.py"),
    "short base": with_change({"index": 0, "remove": True}, base="c" * 10),
    "negative index": with_change({"index": -1, "remove": True}),
    "removal that isn't": with_change({"index": 0, "remove": False}),
    "change of nothing": with_change({"index": 0}),
    "the art": with_change({"layout": {"art": "x.png"}}),
    "field name": with_change({"index": 0, "fields": {"a b": 1}}),
    "prototype": with_change({"index": 0, "fields": {"__proto__": {"polluted": 1}}}),
    "deep nesting": with_change({"index": 0, "fields": {"a": [[[[[[[[1]]]]]]]]}}),
    "huge change": with_change({"index": 0, "fields": {"a": ["x" * 9000] * 3}}),
    "broken characters": with_change({"index": 0, "fields": {"a": "\ud800"}}),
}


@pytest.mark.parametrize("value", BAD.values(), ids=BAD)
def test_bad_reviews_are_refused(js: Format, value: object) -> None:
    with pytest.raises(JavaScriptError, match="review") as in_js:
        js("validate", value)
    with pytest.raises(review_file.ReviewError, match="review"):
        review_file.parse_review(value)
    if isinstance(value, dict) and value.get("format") == "unsong-review/2":
        assert "newer format version" in str(in_js.value)


@pytest.mark.parametrize("text", ['{"format": NaN}', "[" * 100_000, "{" * 10, '{"a": 1e999}', ""], ids=["NaN", "deep", "cut off", "infinite", "empty"])
def test_bad_json(js: Format, text: str) -> None:
    assert both(js, [f"```json unsong-review\n{text}\n```"]) == []
    assert len(js.problems) == 1


def test_unknown_fields_are_left_out_with_a_warning(js: Format) -> None:
    result = js("validate", with_mark(type="pin", at=[1, 2], glow=True) | {"mood": "good"})
    assert result["review"] == with_mark(type="pin", at=[1, 2])
    assert len(result["warnings"]) == 2 and "mood" in " ".join(result["warnings"])


def test_drawing_backwards(js: Format) -> None:
    result = js("validate", with_mark(type="box", box=[30, 40, 10, 20]))
    assert result["review"] == with_mark(type="box", box=[10, 20, 30, 40])


def test_new_review(js: Format) -> None:
    data = {"repository": "example/comic", "pull": None, "base": {"commit": "a" * 40}, "head": {"commit": ""}, "pages": []}
    new = js("newReview", data)
    assert js("validate", new) == {"review": new, "warnings": []}
    assert (new["pull"], new["head"], new["pages"]) == (None, "", {})


@pytest.mark.parametrize("data", ["", "AAAA", "!!", "7cEJ"])
def test_damaged_links(js: Format, data: str) -> None:
    with pytest.raises(JavaScriptError, match="corrupted or truncated"):
        js("fromLink", f"{LINK}#?load={data}")
    with pytest.raises(review_file.ReviewError, match="corrupted or truncated"):
        review_file.unpacked(data)


def test_links_that_unpack_to_too_much(js: Format) -> None:
    import base64
    import zlib

    packer = zlib.compressobj(9, wbits=-15)
    data = base64.urlsafe_b64encode(packer.compress(b" " * 5_000_000) + packer.flush()).decode().rstrip("=")
    with pytest.raises(JavaScriptError, match="corrupted or truncated"):
        js("fromLink", f"#?load={data}")
    with pytest.raises(review_file.ReviewError, match="corrupted or truncated"):
        review_file.unpacked(data)


def test_a_link_without_a_review(js: Format) -> None:
    assert js("fromLink", f"{LINK}#ch001/page-001?review=1") is None


# --- The words ---


def box_mark(*box: int) -> object:
    return {"type": "box", "colour": "red", "box": list(box)}


PANELS: Final = [[0, 0, 1000, 1000], [1000, 0, 2000, 1000], [0, 1000, 2000, 3000], [1500, 2500, 1900, 2900]]
EDIT: Final = {"path": "a/b.json", "base": "c" * 40, "changes": [{"index": 0, "remove": True}]}


def body_of(js: Format, pages: Mapping[str, object], known: Mapping[str, int]) -> str:
    """The part of the text after its title. known: how many pages of each issue are in the comparison."""
    data = {"pages": [{"id": f"{issue}/page-{n:03}", "label": f"Issue {int(issue[2:])}, page {n}", "before": None, "after": None} for issue, count in known.items() for n in range(1, count + 1)]}
    panels = {f"{issue}/page-001": {"before": None, "after": PANELS} for issue in known}
    [text] = js("toMarkdown", review(pages), data, {"link": LINK, "panels": panels})
    return prose(text).partition("\n\n")[2].rpartition("\n\n[See ")[0]


def test_comments_are_grouped_by_issue_and_page(js: Format) -> None:
    given = {
        "ch002/page-006": page(comment("Looks weird")),
        "ch001/page-002": page(comment("Red sweater", [box_mark(1100, 100, 1300, 300)])),
        "ch001/page-001": page(comment("Build a model"), comment("Other colour", [box_mark(10, 10, 90, 90)], name="c2"), comment("Colder", name="c3", side="before"), verdict="changes"),
        **{f"ch001/page-{n:03}": page(layout=EDIT, verdict="approved" if n > 4 else None) for n in (4, 5, 6)},
        **{f"ch001/page-{n:03}": page(verdict="approved") for n in (12, 7, 8, 11)},
        "ch002/page-001": page(verdict="approved"),
        "ch002/page-002": page(verdict="changes"),
    }  # fmt: skip
    assert body_of(js, given, {"ch001": 12, "ch002": 6}) == """### Issue 1

- Page 1:
  - Overall: Build a model
  - Panel 1: Other colour
  - Overall (old version): Colder
- Page 2: Red sweater

Lettering changes requested on pages 4–6

Approved: Pages 5–8, 11 and 12

### Issue 2

- Page 2: Changes requested
- Page 6: Looks weird

Approved: Page 1"""


def test_resolved_comments_are_only_in_the_data(js: Format) -> None:
    given = {
        "ch001/page-001": page(comment("Done already", resolved=True), comment("Still wrong", name="c2")),
        "ch001/page-002": page(comment("Also done", resolved=True), verdict="approved"),
        "ch002/page-001": page(comment("Done too", resolved=True)),
    }  # fmt: skip
    assert body_of(js, given, {"ch001": 2, "ch002": 1}) == """### Issue 1

- Page 1: Still wrong

Approved: Page 2"""
    [read] = js("fromMarkdown", js("toMarkdown", review(given), None))
    assert read["pages"].keys() == given.keys()
    assert [each.get("resolved") for each in read["pages"]["ch001/page-001"]["comments"]] == [True, None]


@pytest.mark.parametrize(
    ("marks", "place"),
    [
        pytest.param([box_mark(1100, 100, 1300, 300)], ", Panel 2", id="inside"),
        pytest.param([box_mark(500, 100, 1500, 300)], ", Panels 1 and 2", id="across two"),
        pytest.param([box_mark(100, 100, 1900, 2400)], ", Panels 1–3", id="across three"),
        pytest.param([box_mark(900, 100, 1900, 300)], ", Panel 2", id="mostly in one"),
        pytest.param([box_mark(1600, 2600, 1700, 2700)], ", Panel 4", id="in an inset"),
        pytest.param([{"type": "arrow", "colour": "red", "from": [10, 10], "to": [1500, 500]}], ", Panel 2", id="arrow"),
        pytest.param([{"type": "text", "colour": "red", "at": [10, 10], "text": "x"}, box_mark(1100, 100, 1300, 300)], ", Panel 2", id="words next to a box"),
        pytest.param([{"type": "pin", "colour": "red", "at": [2040, 10]}], "", id="outside the panels"),
    ],
)
def test_panels_are_named(js: Format, marks: Sequence[object], place: str) -> None:
    assert body_of(js, {"ch001/page-001": page(comment("Hm", marks))}, {"ch001": 1}) == f"- Page 1{place}: Hm"


def test_panels_have_to_agree_with_the_script(js: Format) -> None:
    layout = json.dumps({"panels": PANELS})
    assert js("panelsIn", layout, [{}] * 4) == PANELS
    for text, script in ((layout, [{}] * 3), (layout, None), (None, [{}]), ("{", [{}]), ('{"panels": [[1, 2]]}', [{}])):
        assert js("panelsIn", text, script) is None


def test_lettering_edits_are_mentioned_and_only_the_data_has_them(js: Format) -> None:
    [text] = js("toMarkdown", with_change({"index": 4, "fields": {"angle": 3}}, names={"4": "caption @octocat"}), None)
    assert "\nLettering changes requested on page 1\n" in prose(text)
    assert "octocat" not in prose(text)
    assert '{"index":4,"fields":{"angle":3}}' in text
