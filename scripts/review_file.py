#!/usr/bin/env python3
# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///
"""Read a review from the comic review tool, and make its lettering edits.

    python3 scripts/review_file.py show SOURCE [--json]
    python3 scripts/review_file.py apply SOURCE [--dry-run] [--only PAGE] [--rebase]
    python3 scripts/review_file.py list --pr NUMBER

SOURCE is the address of a pull request comment (https://github.com/…/pull/7#issuecomment-123), a file with
the text of the comments or the review's JSON, a link from the viewer that contains a review, or - for standard
input. If a review was too long for one comment, the address of any of its comments is enough.

"apply" changes the layout files in the working tree. It either makes every edit that was asked for or changes
nothing. It refuses a layout that isn't the version that the reviewer edited; --rebase allows that if the items
they changed are still the same. Afterwards, make the finished pages again with letter_page.py.

review/format/README.md describes the format. Reviews are written by anyone who can comment on a pull request, so
this checks everything it reads, and only ever writes to layout files that already exist.
"""

import argparse
import base64
import binascii
import contextlib
import dataclasses
import datetime
import difflib
import hashlib
import itertools
import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
import zlib
from collections.abc import Callable, Iterable, Iterator, Mapping, Sequence
from typing import Final

ROOT: Final = pathlib.Path(__file__).resolve().parents[1]
LAYOUTS: Final = pathlib.PurePosixPath("visual-bible/typography/lettering/layouts")
FORMAT: Final = "unsong-review/1"
FENCE_INFO: Final = "json unsong-review"
LAYOUT_FIELDS: Final = ("panels", "keep_clear", "elsewhere")

# These are the limits in format.js.
LONGEST_TEXT: Final = 8000
LONGEST_MARK_TEXT: Final = 500
MOST_PAGES: Final = 500
MOST_COMMENTS: Final = 300
MOST_MARKS: Final = 200
MOST_POINTS: Final = 5000
MOST_CHANGES: Final = 500
LONGEST_CHANGE: Final = 20_000
FURTHEST: Final = 10_000
LONGEST_INPUT: Final = 4_000_000

COLOURS: Final = ("red", "yellow", "green", "blue", "magenta", "white")
# The control characters that could upset a terminal, and the ones that turn the text around them backwards.
UNSAFE: Final = re.compile("[\0-\x08\x0b-\x1f\x7f-\x9f\u202a-\u202e\u2066-\u2069\ufeff]")
SURROGATE: Final = re.compile("[\ud800-\udfff]")

type Json = Mapping[str, Json] | Sequence[Json] | str | int | float | bool | None
type Point = tuple[float, ...]


class ReviewError(Exception):
    """Something to tell the user."""


# --- What a review is ---


@dataclasses.dataclass(frozen=True)
class Mark:
    type: str
    colour: str
    places: tuple[Point, ...]
    text: str = ""
    size: Point | None = None  # of the box around the text

    def as_json(self) -> Mapping[str, Json]:
        head = {"type": self.type, "colour": self.colour}
        match self.type:
            case "pin":
                return head | {"at": self.places[0]}
            case "text":
                return head | {"at": self.places[0], "text": self.text} | ({"size": self.size} if self.size else {})
            case "box" | "ellipse":
                return head | {"box": (*self.places[0], *self.places[1])}
            case "arrow" | "line":
                return head | {"from": self.places[0], "to": self.places[1]}
        return head | {"points": self.places}


@dataclasses.dataclass(frozen=True)
class Comment:
    id: str
    side: str
    text: str
    created: str
    marks: tuple[Mark, ...]
    resolved: bool | None = None
    blob: str | None = None

    def as_json(self) -> Mapping[str, Json]:
        optional = {name: value for name, value in (("resolved", self.resolved), ("blob", self.blob)) if value is not None}
        return {"id": self.id, "side": self.side, "text": self.text, "created": self.created, "marks": [m.as_json() for m in self.marks]} | optional


@dataclasses.dataclass(frozen=True)
class FieldChange:
    index: int
    fields: Mapping[str, Json]

    def as_json(self) -> Mapping[str, Json]:
        return {"index": self.index, "fields": self.fields}


@dataclasses.dataclass(frozen=True)
class Removal:
    index: int

    def as_json(self) -> Mapping[str, Json]:
        return {"index": self.index, "remove": True}


@dataclasses.dataclass(frozen=True)
class Insertion:
    item: Mapping[str, Json]
    at: int

    def as_json(self) -> Mapping[str, Json]:
        return {"insert": self.item, "at": self.at}


@dataclasses.dataclass(frozen=True)
class LayoutChange:
    """A change to the fields next to "items"."""

    fields: Mapping[str, Json]

    def as_json(self) -> Mapping[str, Json]:
        return {"layout": self.fields}


type Change = FieldChange | Removal | Insertion | LayoutChange


@dataclasses.dataclass(frozen=True)
class LayoutEdit:
    path: str
    base: str
    changes: tuple[Change, ...]
    names: Mapping[int, str] = dataclasses.field(default_factory=dict)

    def as_json(self) -> Mapping[str, Json]:
        names = {"names": {str(index): name for index, name in self.names.items()}} if self.names else {}
        return {"path": self.path, "base": self.base} | names | {"changes": [change.as_json() for change in self.changes]}


@dataclasses.dataclass(frozen=True)
class PageReview:
    verdict: str | None
    before: str | None
    after: str | None
    comments: tuple[Comment, ...]
    layout: LayoutEdit | None

    def as_json(self) -> Mapping[str, Json]:
        return {
            "verdict": self.verdict,
            "blobs": {"before": self.before, "after": self.after},
            "comments": [comment.as_json() for comment in self.comments],
            "layout": self.layout and self.layout.as_json(),
        }


@dataclasses.dataclass(frozen=True)
class Review:
    id: str
    author: str | None
    created: str
    updated: str
    repository: str
    pull: int | None
    base: str
    head: str
    summary: str
    pages: Mapping[str, PageReview]
    missing: tuple[int, ...] = ()

    def as_json(self) -> Mapping[str, Json]:
        head = {"format": FORMAT, "id": self.id} | ({} if self.author is None else {"author": self.author})
        middle = {name: getattr(self, name) for name in ("created", "updated", "repository", "pull", "base", "head", "summary")}
        return head | middle | {"pages": {name: page.as_json() for name, page in self.pages.items()}} | ({"missing": self.missing} if self.missing else {})


# --- Checking what was read ---


def fail(where: str, problem: str) -> ReviewError:
    return ReviewError(f"This review can't be used: {where} {problem}.")


def as_object(value: object, where: str) -> Mapping[str, object]:
    if not isinstance(value, dict):
        raise fail(where, "is not an object")
    return value


def as_list(value: object, where: str, longest: int) -> Sequence[object]:
    if not isinstance(value, list):
        raise fail(where, "is not a list")
    if len(value) > longest:
        raise fail(where, f"has more than {longest} entries")
    return value


def matching(value: object, where: str, pattern: str, what: str) -> str:
    if not isinstance(value, str) or not re.fullmatch(pattern, value, re.ASCII):
        raise fail(where, f"is not {what}")
    return value


def one_of(value: object, where: str, options: Sequence[str]) -> str:
    if value not in options:
        raise fail(where, f"is not one of {', '.join(options)}")
    return str(value)


def whole(value: object, where: str, low: int, high: int) -> int:
    if isinstance(value, bool) or not isinstance(value, int | float) or value != value // 1 or not low <= value <= high:
        raise fail(where, f"is not a whole number from {low} to {high}")
    return int(value)


def plain_text(value: object, where: str, longest: int) -> str:
    if not isinstance(value, str):
        raise fail(where, "is not text")
    text = SURROGATE.sub("\ufffd", UNSAFE.sub("", re.sub("\r\n?|[\u2028\u2029]", "\n", value)))
    if len(text) > longest:
        raise fail(where, f"is longer than {longest} characters")
    return text


def numbers(value: object, where: str, count: int) -> Point:
    if not isinstance(value, list) or len(value) != count:
        raise fail(where, f"is not a list of {count} numbers")
    if any(isinstance(entry, bool) or not isinstance(entry, int | float) or not abs(entry) <= FURTHEST for entry in value):
        raise fail(where, "is not a usable position")
    return tuple(value)


def time(value: object, where: str) -> str:
    text = matching(value, where, r"\d{4}-\d\d-\d\dT\d\d:\d\d(:\d\d(\.\d{1,9})?)?Z", "a time in UTC, such as 2026-01-31T12:00:00Z")
    try:
        moment(text)
    except ValueError:
        raise fail(where, "is not a time") from None
    return text


def moment(text: str) -> datetime.datetime:
    return datetime.datetime.fromisoformat(text)


def commit(value: object, where: str) -> str:
    return "" if value == "" else matching(value, where, r"[0-9a-f]{7,64}", "a commit")


def blob(value: object, where: str) -> str | None:
    return None if value is None else matching(value, where, r"[0-9a-f]{7,64}", "a git hash or null")


def json_value(value: object, where: str, depth: int = 0) -> Json:
    if depth > 6:
        raise fail(where, "is nested too deeply")
    match value:
        case None | bool():
            return value
        case str():
            if len(value) > LONGEST_CHANGE or SURROGATE.search(value):
                raise fail(where, "is too long or has broken characters")
            return value
        case int() | float():
            if not abs(value) <= 1e6:
                raise fail(where, "is not a usable number")
            return value
        case list():
            return [json_value(entry, where, depth + 1) for entry in as_list(value, where, 2000)]
    return fields(value, where, depth)


def fields(value: object, where: str, depth: int = 0) -> Mapping[str, Json]:
    entries = as_object(value, where)
    if len(entries) > 60:
        raise fail(where, "has too many fields")
    if not all(re.fullmatch(r"[A-Za-z]\w{0,39}", name, re.ASCII) for name in entries):
        raise fail(where, "has a field with an unusable name")
    return {name: json_value(entry, f"{where}.{name}", depth + 1) for name, entry in entries.items()}


def layout_path(value: object, where: str) -> str:
    if not isinstance(value, str) or len(value) > 300 or not re.fullmatch(r"[\w. ()+-]+(/[\w. ()+-]+)*\.json", value) or any(re.fullmatch(r"\.+", part) for part in value.split("/")):
        raise fail(where, "is not the path of a layout")
    return value


def parse_mark(value: object, where: str) -> Mark:
    raw = as_object(value, where)
    kind = one_of(raw.get("type"), f"{where}.type", ("pin", "box", "ellipse", "arrow", "line", "pen", "text"))
    colour = one_of(raw.get("colour", "red"), f"{where}.colour", COLOURS)
    match kind:
        case "box" | "ellipse":
            x0, y0, x1, y1 = numbers(raw.get("box"), f"{where}.box", 4)
            places = ((min(x0, x1), min(y0, y1)), (max(x0, x1), max(y0, y1)))
        case "arrow" | "line":
            places = (numbers(raw.get("from"), f"{where}.from", 2), numbers(raw.get("to"), f"{where}.to", 2))
        case "pen":
            places = tuple(numbers(entry, f"{where}.points", 2) for entry in as_list(raw.get("points"), f"{where}.points", MOST_POINTS))
            if not places:
                raise fail(f"{where}.points", "is empty")
        case _:
            places = (numbers(raw.get("at"), f"{where}.at", 2),)
    if kind != "text":
        return Mark(kind, colour, places)
    size = tuple(max(length, 1) for length in numbers(raw["size"], f"{where}.size", 2)) if "size" in raw else None
    return Mark(kind, colour, places, plain_text(raw.get("text"), f"{where}.text", LONGEST_MARK_TEXT), size)


def parse_comment(value: object, where: str) -> Comment:
    raw = as_object(value, where)
    resolved = raw.get("resolved")
    if "resolved" in raw and not isinstance(resolved, bool):
        raise fail(f"{where}.resolved", "is neither true nor false")
    return Comment(
        id=matching(raw.get("id"), f"{where}.id", r"[\w-]{1,64}", "an id"),
        side=one_of(raw.get("side"), f"{where}.side", ("before", "after")),
        text=plain_text(raw.get("text"), f"{where}.text", LONGEST_TEXT),
        created=time(raw.get("created"), f"{where}.created"),
        marks=tuple(parse_mark(entry, f"{where}.marks[{i}]") for i, entry in enumerate(as_list(raw.get("marks"), f"{where}.marks", MOST_MARKS))),
        resolved=resolved,
        blob=blob(raw.get("blob"), f"{where}.blob"),
    )


def parse_change(value: object, where: str) -> Change:
    raw = as_object(value, where)
    change: Change
    if "layout" in raw:
        change = LayoutChange(fields(raw["layout"], f"{where}.layout"))
        for name in change.fields:
            one_of(name, f"a field in {where}.layout", LAYOUT_FIELDS)
    elif "insert" in raw:
        change = Insertion(fields(raw["insert"], f"{where}.insert"), whole(raw.get("at"), f"{where}.at", 0, 10_000))
    else:
        index = whole(raw.get("index"), f"{where}.index", 0, 10_000)
        if "remove" in raw:
            if raw["remove"] is not True:
                raise fail(f"{where}.remove", "is not true")
            change = Removal(index)
        else:
            change = FieldChange(index, fields(raw.get("fields"), f"{where}.fields"))
    if len(json.dumps(change.as_json(), ensure_ascii=False, separators=(",", ":"))) > LONGEST_CHANGE * 1.1:  # Python writes some numbers longer
        raise fail(where, f"is longer than {LONGEST_CHANGE} characters")
    return change


def parse_layout(value: object, where: str) -> LayoutEdit | None:
    if value is None:
        return None
    raw = as_object(value, where)
    names = as_object(raw.get("names", {}), f"{where}.names")
    if len(names) > MOST_CHANGES:
        raise fail(f"{where}.names", "has too many entries")
    edit = LayoutEdit(
        path=layout_path(raw.get("path"), f"{where}.path"),
        base=matching(raw.get("base"), f"{where}.base", r"[0-9a-f]{40}|[0-9a-f]{64}", "a complete git hash"),
        changes=tuple(parse_change(entry, f"{where}.changes[{i}]") for i, entry in enumerate(as_list(raw.get("changes"), f"{where}.changes", MOST_CHANGES))),
        names={
            int(matching(index, f"a number in {where}.names", r"\d{1,5}", "the number of an item")): plain_text(name, f"{where}.names", LONGEST_MARK_TEXT)
            for index, name in names.items()
        },
    )
    return edit if edit.changes else None


def parse_page(value: object, where: str) -> PageReview:
    raw = as_object(value, where)
    blobs = as_object(raw.get("blobs") or {}, f"{where}.blobs")
    comments = tuple(parse_comment(entry, f"{where}.comments[{i}]") for i, entry in enumerate(as_list(raw.get("comments") or [], f"{where}.comments", MOST_COMMENTS)))
    if len({comment.id for comment in comments}) < len(comments):
        raise fail(f"{where}.comments", "has two comments with the same id")
    return PageReview(
        verdict=None if raw.get("verdict") is None else one_of(raw["verdict"], f"{where}.verdict", ("approved", "changes")),
        before=blob(blobs.get("before"), f"{where}.blobs.before"),
        after=blob(blobs.get("after"), f"{where}.blobs.after"),
        comments=comments,
        layout=parse_layout(raw.get("layout"), f"{where}.layout"),
    )


def parse_review(value: object) -> Review:
    """Check a review, and copy the fields that this version knows."""
    raw = as_object(value, "it")
    if not isinstance(given := raw.get("format"), str) or not (version := re.fullmatch(r"unsong-review/([0-9]{1,6})", given)):
        raise fail("its format", f"is not {FORMAT}")
    if int(version[1]) > 1:
        raise ReviewError(f"This review was made with a newer version of the review tool (format {version[1]}; this version reads format 1). Update this repository to read it.")
    if given != FORMAT:
        raise fail("its format", f"is not {FORMAT}")
    pages = as_object(raw.get("pages"), "pages")
    if len(pages) > MOST_PAGES:
        raise fail("pages", f"has more than {MOST_PAGES} entries")
    for name in pages:
        if len(name) > 100 or not re.fullmatch(r"[A-Za-z0-9][\w-]*(/[A-Za-z0-9][\w-]*)+", name, re.ASCII):
            raise fail("pages", f"has an unusable page id, {json.dumps(name[:60])}")
    return Review(
        id=matching(raw.get("id"), "id", r"(?i:[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12})", "a UUID").lower(),
        author=None if raw.get("author") is None else re.sub(r"\s+", " ", plain_text(raw["author"], "author", 100)),
        created=time(raw.get("created"), "created"),
        updated=time(raw.get("updated"), "updated"),
        repository=matching(raw.get("repository"), "repository", r"(?!\.+/)[\w.-]{1,100}/(?!\.+$)[\w.-]{1,100}", "a repository such as owner/name"),
        pull=None if raw.get("pull") is None else whole(raw["pull"], "pull", 1, 10**9),
        base=commit(raw.get("base"), "base"),
        head=commit(raw.get("head"), "head"),
        summary=plain_text(raw.get("summary") or "", "summary", LONGEST_TEXT),
        pages={name: parse_page(page, f"pages[{json.dumps(name)}]") for name, page in pages.items()},
    )


# --- Finding reviews in text ---


@dataclasses.dataclass(frozen=True)
class Part:
    """A review, or the piece of a long one that is in one comment."""

    review: Review
    number: int = 1
    of: int = 1


def load_json(text: str) -> object:
    def refuse(name: str) -> None:
        raise ValueError(f"{name} is not JSON")

    try:
        return json.loads(text, parse_constant=refuse)
    except (ValueError, RecursionError):
        raise ReviewError("This review can't be used: its data is damaged or incomplete.") from None


def read_part(text: str) -> Part:
    raw = load_json(text)
    review = parse_review(raw)
    if not isinstance(raw, dict) or "part" not in raw:
        return Part(review)
    part = as_object(raw["part"], "part")
    of = whole(part.get("of"), "part.of", 1, 1000)
    return Part(review, whole(part.get("number"), "part.number", 1, of), of)


def blocks_in(text: str) -> Iterator[str]:
    """The contents of the review blocks in some Markdown. Blocks in quotes and in other code blocks don't count."""
    fence, inside = "", None
    for line in re.split("\r\n|\r|\n", text):
        if fence:
            if (end := re.fullmatch(r" {0,3}(`+|~+)[ \t]*", line)) and end[1][0] == fence[0] and len(end[1]) >= len(fence):
                if inside is not None:
                    yield "\n".join(inside)
                fence, inside = "", None
            elif inside is not None:
                inside.append(line)
        elif (start := re.fullmatch(r" {0,3}(`{3,}|~{3,})(.*)", line)) and not (start[1][0] == "`" and "`" in start[2]):
            fence, inside = start[1], [] if start[2].strip() == FENCE_INFO else None


def joined_pages(first: PageReview, second: PageReview) -> PageReview:
    comments = {comment.id: comment for comment in first.comments}
    for comment in second.comments:
        known = comments.get(comment.id)
        comments[comment.id] = dataclasses.replace(known, text=known.text or comment.text, marks=known.marks + comment.marks) if known else comment
    layout = first.layout or second.layout
    if first.layout and second.layout:
        if (first.layout.path, first.layout.base) != (second.layout.path, second.layout.base):
            raise ReviewError("This review can't be used: its parts edit different layouts for the same page.")
        layout = dataclasses.replace(first.layout, changes=first.layout.changes + second.layout.changes)
    return dataclasses.replace(first, comments=tuple(comments.values()), layout=layout)


def joined(parts: Mapping[int, Part], of: int) -> Review:
    ordered = tuple(parts[number].review for number in sorted(parts))
    pages: dict[str, PageReview] = {}
    for name, page in itertools.chain.from_iterable(review.pages.items() for review in ordered):
        pages[name] = joined_pages(pages[name], page) if name in pages else page
    summary = next((review.summary for review in ordered if review.summary), "")
    # Together the parts can be over a limit that each of them keeps to.
    whole_review = parse_review(json.loads(json.dumps(dataclasses.replace(ordered[0], summary=summary, pages=pages).as_json())))
    return dataclasses.replace(whole_review, missing=tuple(sorted(set(range(1, of + 1)) - parts.keys())))


def reviews_in(texts: Iterable[str], on_problem: Callable[[str], None]) -> tuple[Review, ...]:
    """The reviews in the comments of one person. Whatever can't be read is reported and left out."""
    found: dict[str, list[Part]] = {}
    for text in texts:
        if len(text) > LONGEST_INPUT:
            on_problem("This text is too long to be a review.")
            continue
        for block in (text,) if text.lstrip().startswith("{") else blocks_in(text):
            try:
                part = read_part(block)
            except ReviewError as error:
                on_problem(str(error))
            else:
                found.setdefault(part.review.id, []).append(part)
    reviews = []
    for parts in found.values():
        # A review that was posted again after more work on it has the same id and a later time.
        newest = max(moment(part.review.updated) for part in parts)
        current = tuple(part for part in parts if moment(part.review.updated) == newest)
        ways = tuple((of, {part.number: part for part in reversed(current) if part.of == of}) for of in dict.fromkeys(part.of for part in current))
        of, best = max(ways, key=lambda way: len(way[1]) / way[0])
        try:
            reviews.append(joined(best, of))
        except ReviewError as error:
            on_problem(str(error))
    return tuple(reviews)


def unpacked(data: str) -> str:
    """The JSON from a link. A few bytes can unpack to gigabytes, so this stops at a limit."""
    try:
        if not re.fullmatch(r"[\w-]{1,100000}", data, re.ASCII):
            raise ValueError
        stream = zlib.decompressobj(wbits=-15)
        text = stream.decompress(base64.b64decode(data + "=" * (-len(data) % 4), altchars=b"-_"), LONGEST_INPUT)
        if not stream.eof:
            raise ValueError
        return text.decode("utf-8")
    except (ValueError, binascii.Error, zlib.error):
        raise ReviewError("The review in this link is damaged. Perhaps the link was cut off when it was copied.") from None


# --- GitHub ---


@dataclasses.dataclass(frozen=True)
class Post:
    """A pull request comment."""

    user: str
    address: str
    body: str


@dataclasses.dataclass(frozen=True)
class Found:
    review: Review
    post: Post | None = None  # the first comment with a part of it


def fetch(path: str) -> object:
    """Read something from GitHub's API: with gh if it is there and logged in, or else without an account."""
    with contextlib.suppress(FileNotFoundError, subprocess.TimeoutExpired, ValueError):
        done = subprocess.run(("gh", "api", path), capture_output=True, timeout=60, check=False)
        if done.returncode == 0:
            return json.loads(done.stdout)
    request = urllib.request.Request(f"https://api.github.com/{path}", headers={"Accept": "application/vnd.github+json", "User-Agent": "comic-review-tool"})
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return json.loads(response.read())
    except urllib.error.HTTPError as error:
        raise ReviewError(f"GitHub answered with error {error.code}. A private repository needs gh, after gh auth login.") from None
    except (OSError, ValueError) as error:
        raise ReviewError(f"GitHub can't be reached: {error}") from None


type Fetch = Callable[[str], object]


def as_post(raw: object) -> Post:
    match raw:
        case {"html_url": str(address), "body": str() | None as body, "user": {"login": str(user)}}:
            return Post(user, address, body or "")
        case {"html_url": str(address), "body": str() | None as body, "user": None}:  # the account is gone
            return Post("ghost", address, body or "")
    raise ReviewError("GitHub sent a comment that can't be read.")


def posts_on(repository: str, pull: int, api: Fetch) -> Iterator[Post]:
    for page in range(1, 101):
        batch = api(f"repos/{repository}/issues/{pull}/comments?per_page=100&page={page}")
        if not isinstance(batch, list):
            raise ReviewError("GitHub sent something other than comments.")
        yield from map(as_post, batch)
        if len(batch) < 100:
            return


def reviews_on(repository: str, pull: int, api: Fetch, on_problem: Callable[[str], None]) -> Iterator[Found]:
    """The reviews on a pull request. Each person's comments are read separately: a review's id says nothing about who
    wrote it, and nobody should be able to replace someone else's."""
    by_user: dict[str, list[Post]] = {}
    for post in posts_on(repository, pull, api):
        by_user.setdefault(post.user, []).append(post)
    for posts in by_user.values():
        for review in reviews_in((post.body for post in posts), on_problem):
            yield Found(review, next(post for post in posts if review.id in post.body.lower() and f'"{review.updated}"' in post.body))


def from_comment(repository: str, comment: str, api: Fetch, on_problem: Callable[[str], None]) -> Iterator[Found]:
    raw = api(f"repos/{repository}/issues/comments/{comment}")
    post = as_post(raw)
    for review in reviews_in((post.body,), on_problem):
        pull = re.search(r"/(?:pull|issues)/([0-9]+)#", post.address)
        if review.missing and pull:
            others = (other.body for other in posts_on(repository, int(pull[1]), api) if other.user == post.user)
            # Only the parts of this same version: the address names one export, and a newer one may be there too.
            same_version = (text for text in others if any(review.id in block.lower() and f'"{review.updated}"' in block for block in blocks_in(text)))
            yield from (Found(whole_review, post) for whole_review in reviews_in((post.body, *same_version), on_problem) if whole_review.id == review.id)
        else:
            yield Found(review, post)


def read_source(source: str, api: Fetch, on_problem: Callable[[str], None]) -> tuple[Found, ...]:
    if comment := re.fullmatch(r"https://github\.com/([\w.-]+/[\w.-]+)/(?:pull|issues)/[0-9]+(?:/\w+)?(?:\?[^#]*)?#issuecomment-([0-9]+)", source, re.ASCII):
        found = tuple(from_comment(comment[1], comment[2], api, on_problem))
    elif source.startswith(("https://", "http://")):
        if not (data := re.search(r"#.*[?&]load=([^&#]*)", source)):
            raise ReviewError("This address has no review in it. Use the address of a pull request comment, which ends in #issuecomment- and a number.")
        found = tuple(map(Found, reviews_in((unpacked(data[1]),), on_problem)))
    else:
        try:
            data_read = sys.stdin.buffer.read(LONGEST_INPUT * 4) if source == "-" else pathlib.Path(source).read_bytes()
            text = data_read.decode("utf-8-sig")
        except (OSError, ValueError) as error:
            raise ReviewError(f"{source} can't be read: {error}") from None
        found = tuple(map(Found, reviews_in((text,), on_problem)))
    if not found:
        raise ReviewError("There is no review here that can be read.")
    return found


# --- Changing a layout without disturbing the rest of it ---
#
# editor.py can do this too, but it needs numpy and Pillow, and has fewer fields and other changes. The rules are in
# review/format/README.md. The engine follows them as well, and layout-edit-cases.json tests both.


@dataclasses.dataclass(frozen=True)
class Member:
    """Where one field of a JSON object is in its text."""

    name: str
    start: int
    name_end: int
    value_start: int
    end: int


def skip_space(text: str, position: int) -> int:
    while text[position] in " \t\r\n":
        position += 1
    return position


def elements(text: str) -> tuple[tuple[int, int], ...]:
    """The start and end of each entry in the text of a JSON list."""
    return tuple(element_spans(text))


def element_spans(text: str) -> Iterator[tuple[int, int]]:
    decoder, position = json.JSONDecoder(), skip_space(text, 1)
    while text[position] != "]":
        _, end = decoder.raw_decode(text, position)
        yield position, end
        position = skip_space(text, end)
        if text[position] == ",":
            position = skip_space(text, position + 1)


def members(text: str) -> tuple[Member, ...]:
    """The fields in the text of a JSON object."""
    return tuple(member_spans(text))


def member_spans(text: str) -> Iterator[Member]:
    decoder, position = json.JSONDecoder(), skip_space(text, 1)
    while text[position] != "}":
        name, name_end = decoder.raw_decode(text, position)
        value_start = skip_space(text, skip_space(text, name_end) + 1)
        _, end = decoder.raw_decode(text, value_start)
        yield Member(name, position, name_end, value_start, end)
        position = skip_space(text, end)
        if text[position] == ",":
            position = skip_space(text, position + 1)


def as_text(value: Json) -> str:
    return json.dumps(value, ensure_ascii=False)


def same(a: object, b: object) -> bool:
    """Whether two values from JSON are the same. Python would also say so of 1 and true."""
    match a, b:
        case dict(), dict():
            return a.keys() == b.keys() and all(same(a[name], b[name]) for name in a)
        case list() | tuple(), list() | tuple():
            return len(a) == len(b) and all(map(same, a, b))
    return isinstance(a, bool) == isinstance(b, bool) and a == b


def separator_in(text: str, spans: Sequence[tuple[int, int]]) -> str:
    """What stands between two entries of a list or an object, going by the first two or by the start."""
    return text[spans[0][1] : spans[1][0]] if len(spans) > 1 else "," + (text[1 : spans[0][0]] or " ")


def write_value(value: Json, example: str) -> str:
    """Write a value. A list gets the spacing of the list in the example, and keeps the entries that are the same."""
    spans = elements(example) if isinstance(value, list) and example.startswith("[") else ()
    if not value or not isinstance(value, list) or not spans:
        return as_text(value)
    old = tuple(example[start:end] for start, end in spans)
    written = (old[i] if i < len(old) and same(json.loads(old[i]), entry) else write_value(entry, old[0]) for i, entry in enumerate(value))
    return example[: spans[0][0]] + separator_in(example, spans).join(written) + example[spans[-1][1] :]


def value_of(text: str, name: str) -> str:
    return next((text[m.value_start : m.end] for m in members(text) if m.name == name), "")


def set_field(text: str, name: str, value: Json, examples: Sequence[str], before: str) -> str:
    """Change one field in the text of an object. A new one goes in front of the field "before", or of the last one, so
    that no other line changes."""
    known = members(text)
    place = next((i for i, member in enumerate(known) if member.name == name), None)
    if place is not None:
        old = known[place]
        if value is None:
            if len(known) == 1:
                return "{}"
            if place + 1 < len(known):
                return text[: old.start] + text[known[place + 1].start :]
            return text[: known[place - 1].end] + text[old.end :]
        written = text[old.value_start : old.end]
        if same(json.loads(written), value):
            return text
        example = written if written.startswith("[") and elements(written) else next((found for e in examples if (found := value_of(text, e))), "")
        return text[: old.value_start] + write_value(value, example) + text[old.end :]
    if value is None:
        return text
    example = next((found for e in examples if (found := value_of(text, e))), "")
    if not known:
        return f"{{{as_text(name)}: {write_value(value, example)}}}"
    after = next((member for member in known if member.name == before), known[-1])
    new = as_text(name) + text[known[0].name_end : known[0].value_start] + write_value(value, example)
    return text[: after.start] + new + separator_in(text, tuple((m.start, m.end) for m in known)) + text[after.start :]


def write_item(item: Mapping[str, Json], sibling: str) -> str:
    """Write a new item in the style of the first one in the file."""
    known = members(sibling) if "\n" in sibling else ()
    if not known:
        return as_text(item)
    first, example = known[0], value_of(sibling, "at")
    colon = sibling[first.name_end : first.value_start]
    written = (as_text(name) + colon + write_value(value, example) for name, value in item.items())
    return sibling[: first.start] + separator_in(sibling, tuple((m.start, m.end) for m in known)).join(written) + sibling[known[-1].end :]


def check_item(item: object, where: str) -> None:
    if not isinstance(item, dict) or item.get("voice") is None or item.get("at") is None:
        raise ReviewError(f"{where} would have no voice or no position.")
    if item.get("lines") is None and item.get("from") is None:
        raise ReviewError(f"{where} would have no words.")


def set_fields(values: Mapping[str, Json], changes: Mapping[str, Json]) -> Mapping[str, Json]:
    return {name: value for name, value in (dict(values) | dict(changes)).items() if value is not None or name not in changes}


def new_items(text: str, changes: Sequence[Change]) -> tuple[str, Sequence[Json]]:
    """The text of the list of items after the changes, and what it should say."""
    spans = elements(text)
    old = tuple(text[start:end] for start, end in spans)
    written, wanted = list(old), [json.loads(item) for item in old]
    removed, inserted = set(), {}
    for change in changes:
        match change:
            case FieldChange(index) | Removal(index) if index >= len(old):
                raise ReviewError(f"The layout has no items[{index}].")
            case Insertion(_, at) if at > len(old):
                raise ReviewError(f"The layout has no place {at} for a new item.")
            case Removal(index):
                removed.add(index)
            case Insertion(item, at):
                item = set_fields({}, item)
                check_item(item, "A new item")
                inserted.setdefault(at, []).append(item)
            case FieldChange(index, values):
                wanted[index] = set_fields(wanted[index], values)
                for name, value in values.items():
                    written[index] = set_field(written[index], name, value, ("at",), "tail")
    for index in {change.index for change in changes if isinstance(change, FieldChange)} - removed:
        check_item(wanted[index], f"items[{index}]")
    if not removed and not inserted:
        for (start, end), item in reversed(tuple(zip(spans, written, strict=True))):
            text = text[:start] + item + text[end:]
        return text, wanted
    # Each entry comes with what stood in front of it in the file, if anything did.
    separator = separator_in(text, spans) if spans else ", "
    entries: list[tuple[str, str]] = []
    result: list[Json] = []
    for index in range(len(old) + 1):
        for item in inserted.get(index, ()):
            entries.append((separator, write_item(item, old[0] if old else "")))
            result.append(item)
        if index < len(old) and index not in removed:
            entries.append((text[spans[index - 1][1] : spans[index][0]] if index else separator, written[index]))
            result.append(wanted[index])
    if not entries:
        return "[]", result
    opening, ending = (text[: spans[0][0]], text[spans[-1][1] :]) if spans else ("[", "]")
    return opening + entries[0][1] + "".join(gap + item for gap, item in entries[1:]) + ending, result


def apply_changes(text: str, changes: Sequence[Change]) -> str:
    """Make changes in the text of a layout. Every index counts the items of the file as it was before."""
    try:
        wanted = json.loads(text)
        start = skip_space(text, 0)
        body, after = text[start:], ""
        end = json.JSONDecoder().raw_decode(body)[1]
        body, after = body[:end], body[end:]
        place = next(member for member in members(body) if member.name == "items")
        items, wanted["items"] = new_items(body[place.value_start : place.end], changes)
        if not isinstance(wanted, dict) or not body[place.value_start] == "[":
            raise ValueError
    except (ValueError, TypeError, IndexError, StopIteration):
        raise ReviewError("The file is not a layout.") from None
    body = body[: place.value_start] + items + body[place.end :]
    for change in changes:
        if isinstance(change, LayoutChange):
            wanted = set_fields(wanted, change.fields)
            for name, value in change.fields.items():
                body = set_field(body, name, value, ("panels", "keep_clear"), "items")
    result = text[:start] + body + after
    if not same(json.loads(result), wanted):
        raise ReviewError("The changes could not be written cleanly, so nothing was saved.")
    return result


def rebased(old: str, new: str, changes: Sequence[Change]) -> tuple[Change, ...]:
    """The same changes for a newer version of a layout, if what they change is still the same there."""
    before, after = json.loads(old), json.loads(new)
    items, current = before["items"], after["items"]

    def find(index: int) -> int | None:
        if index >= len(items):
            return None
        if index < len(current) and same(items[index], current[index]):
            return index
        places = tuple(i for i, item in enumerate(current) if same(item, items[index]))
        return places[0] if len(places) == 1 else None

    def moved(change: Change) -> Change:
        match change:
            case FieldChange(index) | Removal(index):
                if (place := find(index)) is None:
                    raise ReviewError(f"items[{index}] has changed since the review.")
                return dataclasses.replace(change, index=place)
            case Insertion(_, at):
                if at == len(items):
                    return dataclasses.replace(change, at=len(current))
                if (place := find(at)) is not None:
                    return dataclasses.replace(change, at=place)
                if at and (place := find(at - 1)) is not None:
                    return dataclasses.replace(change, at=place + 1)
                raise ReviewError(f"The items around the place for a new one, items[{at}], have changed since the review.")
            case LayoutChange(values):
                if different := next((name for name in values if not same(before.get(name), after.get(name))), None):
                    raise ReviewError(f"“{different}” has changed since the review.")
        return change

    return tuple(map(moved, changes))


# --- The repository ---


def git(root: pathlib.Path, *arguments: str) -> bytes | None:
    """What git prints, or None if it fails."""
    try:
        done = subprocess.run(("git", "-C", str(root), *arguments), capture_output=True, timeout=30, check=False)
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return None
    return done.stdout if done.returncode == 0 else None


def blob_hash(data: bytes, base: str) -> str:
    """The hash that git gives a file, by the kind of hash that "base" is."""
    return hashlib.new("sha256" if len(base) == 64 else "sha1", b"blob %d\0" % len(data) + data, usedforsecurity=False).hexdigest()


def old_version(root: pathlib.Path, base: str) -> str | None:
    data = git(root, "cat-file", "blob", base)
    try:
        return None if data is None else data.decode("utf-8")
    except UnicodeDecodeError:
        return None


@dataclasses.dataclass(frozen=True)
class Edited:
    path: str
    file: pathlib.Path
    old: str
    new: str


def locate(root: pathlib.Path, folder: pathlib.PurePosixPath, path: str) -> pathlib.Path:
    """The file that an edit names, which has to be a layout that exists."""
    named = pathlib.PurePosixPath(path)
    file = root / named
    if named.parent != folder or named.name.startswith("."):
        raise ReviewError(f"{path} is not in {folder}, so it is left alone.")
    if file.is_symlink() or not file.is_file() or file.resolve().parent != root.resolve() / folder:
        raise ReviewError(f"{path} is not a file here.")
    return file


def edited(root: pathlib.Path, folder: pathlib.PurePosixPath, edit: LayoutEdit, rebase: bool) -> Edited:
    file = locate(root, folder, edit.path)
    data = file.read_bytes()
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        raise ReviewError(f"{edit.path} is not UTF-8 text.") from None
    changes = edit.changes
    if (now := blob_hash(data, edit.base)) != edit.base:
        kind = (git(root, "rev-parse", "--show-object-format") or b"").decode().strip()
        if kind and (kind == "sha256") != (len(edit.base) == 64):
            raise ReviewError(f"The review of {edit.path} has the other kind of git hash than this repository, so it belongs to another one.")
        base = old_version(root, edit.base)
        if base is not None and same(json.loads(apply_changes(base, changes)), load_json(text)):
            return Edited(edit.path, file, text, text)
        if not rebase:
            raise ReviewError(f"{edit.path} has changed since the review (it was {edit.base[:10]} and is {now[:10]}). --rebase makes the edits anyway if the items they change are the same.")
        if base is None:
            raise ReviewError(f"The version of {edit.path} that was reviewed, {edit.base[:10]}, isn't in this repository. Fetch the commit that was reviewed, and try again.")
        try:
            changes = rebased(base, text, changes)
        except ReviewError as error:
            raise ReviewError(f"{edit.path}: {error}") from None
        except (ValueError, TypeError, KeyError):
            raise ReviewError(f"{edit.path} is not a layout.") from None
    try:
        return Edited(edit.path, file, text, apply_changes(text, changes))
    except ReviewError as error:
        raise ReviewError(f"{edit.path}: {error}") from None


def save(change: Edited) -> None:
    """Replace a file in one step, so that nobody sees half of it."""
    handle, name = tempfile.mkstemp(prefix=f".{change.file.name}.", suffix=".tmp", dir=change.file.parent)
    temporary = pathlib.Path(name)
    try:
        with os.fdopen(handle, "wb") as file:
            file.write(change.new.encode("utf-8"))
        temporary.chmod(change.file.stat().st_mode & 0o777)
        if change.file.read_bytes() != change.old.encode("utf-8"):
            raise ReviewError(f"{change.path} was changed by something else just now. Try again.")
        temporary.replace(change.file)
    except BaseException:
        temporary.unlink(missing_ok=True)
        raise


# --- Printing ---


def printable(text: str) -> str:
    """Text with its control characters spelled out, so that it can't do anything to a terminal."""
    return re.sub(f"{UNSAFE.pattern}|[\r\u2028\u2029\ud800-\udfff]", lambda found: f"\\u{ord(found[0]):04x}", text)


def say(text: str = "", *, error: bool = False) -> None:
    print(printable(text), file=sys.stderr if error else sys.stdout)


def quoted(text: str, indent: str = "") -> str:
    return "\n".join(f"{indent}| {line}" for line in text.strip().split("\n"))


def in_words(mark: Mark) -> str:
    places = tuple(f"({x:g}, {y:g})" for x, y in mark.places)
    match mark.type:
        case "box" | "ellipse":
            return f"{mark.colour} {mark.type} from {places[0]} to {places[1]}"
        case "arrow":
            return f"{mark.colour} arrow from {places[0]} that points at {places[1]}"
        case "line":
            return f"{mark.colour} line from {places[0]} to {places[1]}"
        case "pen":
            xs, ys = zip(*mark.places, strict=True)
            return f"{mark.colour} pen drawing within ({min(xs):g}, {min(ys):g}) to ({max(xs):g}, {max(ys):g})"
        case "text":
            return f"{json.dumps(mark.text, ensure_ascii=False)} written in {mark.colour} at {places[0]}"
    return f"{mark.colour} pin at {places[0]}"


def describe(found: Found) -> Iterator[str]:
    review = found.review
    yield f"Review {review.id}" + (f" by {review.author}" if review.author else "")
    if found.post:
        yield f"Posted by {found.post.user} on GitHub: {found.post.address}"
    yield f"{review.repository}" + (f", pull request {review.pull}" if review.pull else "") + f": {review.base[:10] or 'the working tree'} (old) and {review.head[:10] or 'the working tree'} (new). Last changed {review.updated}."
    yield 'Positions are (x, y) in pixels from the upper left corner of a page that is 2048 px wide. Lines with "|" are the reviewer\'s words.'
    if review.missing:
        yield f"WARNING: this is incomplete. Missing: part {', '.join(map(str, review.missing))}."
    if review.summary.strip():
        yield f"\n{quoted(review.summary)}"
    for name, page in review.pages.items():
        yield f"\n== {name}" + {None: "", "approved": ": approved", "changes": ": changes requested"}[page.verdict] + " =="
        for number, comment in enumerate(page.comments, 1):
            marks = "; ".join(map(in_words, comment.marks)) or "the whole page"
            yield f"{number}. On the {'old' if comment.side == 'before' else 'new'} version{', resolved' if comment.resolved else ''}: {marks}"
            if comment.text.strip():
                yield quoted(comment.text, "   ")
        if page.layout:
            count = len(page.layout.changes)
            yield f"{count} lettering edit{'' if count == 1 else 's'} to {page.layout.path} (git blob {page.layout.base[:10]}). Use --json to see the raw changes, or apply to make them."


# --- The commands ---


def chosen(found: Sequence[Found], wanted: str | None) -> tuple[Found, ...]:
    result = tuple(entry for entry in found if wanted is None or entry.review.id.startswith(wanted.lower()))
    if not result:
        raise ReviewError(f"There is no review {wanted} here.")
    return result


def show(arguments: argparse.Namespace, api: Fetch) -> None:
    found = chosen(read_source(arguments.source, api, warn), arguments.review)
    if arguments.json:
        reviews = [entry.review.as_json() for entry in found]
        # ASCII, so that no character in it can affect a terminal.
        print(json.dumps(reviews[0] if len(reviews) == 1 else reviews, indent=1))
        return
    say("\n\n".join("\n".join(describe(entry)) for entry in found))


def apply(arguments: argparse.Namespace, api: Fetch) -> None:
    found = chosen(read_source(arguments.source, api, warn), arguments.review)
    if len(found) > 1:
        raise ReviewError("There are several reviews here. Choose one with --review: " + ", ".join(entry.review.id for entry in found))
    review = found[0].review
    if review.missing:
        raise ReviewError(f"This review is incomplete: part {', '.join(map(str, review.missing))} is missing, and edits could be in it.")
    if unknown := set(arguments.only) - review.pages.keys():
        raise ReviewError(f"The review has nothing on {', '.join(sorted(unknown))}.")
    edits = tuple(page.layout for name, page in review.pages.items() if page.layout and (not arguments.only or name in arguments.only))
    if not edits:
        say("There are no lettering edits to make.")
        return
    if len({edit.path for edit in edits}) < len(edits):
        raise ReviewError("Two pages of this review edit the same layout. Choose one with --only.")
    results, problems = [], []
    for edit in edits:
        try:
            results.append(edited(arguments.root, arguments.layouts, edit, arguments.rebase))
        except ReviewError as error:
            problems.append(str(error))
    if problems:
        raise ReviewError("\n".join((*problems, "Nothing was changed.")))
    for result in results:
        if result.new == result.old:
            say(f"{result.path} already has these edits.")
            continue
        if arguments.dry_run:
            lines = difflib.unified_diff(result.old.splitlines(), result.new.splitlines(), f"a/{result.path}", f"b/{result.path}", lineterm="")
            say("\n".join(lines))
            continue
        save(result)
        say(f"Changed {result.path}")


def list_reviews(arguments: argparse.Namespace, api: Fetch) -> None:
    repository = arguments.repository or origin(arguments.root)
    found = tuple(reviews_on(repository, arguments.pr, api, warn))
    if not found:
        say(f"Pull request {arguments.pr} has no reviews from the review tool.")
    for entry in found:
        review, pages = entry.review, entry.review.pages.values()
        facts = (
            f"{len(pages)} pages",
            f"{sum(page.verdict == 'changes' for page in pages)} to change",
            f"{sum(len(page.comments) for page in pages)} comments",
            f"lettering edits on {sum(page.layout is not None for page in pages)}",
            *(("INCOMPLETE",) if review.missing else ()),
        )
        say(f"{review.updated}  {entry.post.user if entry.post else ''}  {', '.join(facts)}\n  {entry.post.address if entry.post else ''}")


def origin(root: pathlib.Path) -> str:
    address = (git(root, "remote", "get-url", "origin") or b"").decode(errors="replace").strip()
    if found := re.search(r"github\.com[:/]([\w.-]+/[\w.-]+?)(?:\.git)?/?$", address, re.ASCII):
        return found[1]
    raise ReviewError("This repository has no origin on GitHub. Say which one with --repository OWNER/NAME.")


def warn(problem: str) -> None:
    say(problem, error=True)


def repository_name(text: str) -> str:
    if not re.fullmatch(r"[\w.-]+/[\w.-]+", text, re.ASCII):
        raise argparse.ArgumentTypeError("it has to look like OWNER/NAME")
    return text


def parser() -> argparse.ArgumentParser:
    result = argparse.ArgumentParser(description="Read a review from the comic review tool, and make its lettering edits.")
    result.add_argument("--root", type=pathlib.Path, default=ROOT, help="folder of the repository (default: the one with this script)")
    commands = result.add_subparsers(required=True, metavar="COMMAND")

    source = argparse.ArgumentParser(add_help=False)
    source.add_argument("source", metavar="SOURCE", help="address of a pull request comment, a file, a link from the viewer, or - for standard input")
    source.add_argument("--review", metavar="ID", help="the review to use if there are several; the start of its id is enough")

    command = commands.add_parser("show", parents=[source], help="print a review")
    command.add_argument("--json", action="store_true", help="as JSON, with its parts put together")
    command.set_defaults(run=show)

    command = commands.add_parser("apply", parents=[source], help="make the lettering edits in the layout files")
    command.add_argument("--dry-run", action="store_true", help="only print what would change")
    command.add_argument("--only", action="append", default=[], metavar="PAGE", help="only this page, such as ch014/page-003; can be repeated")
    command.add_argument("--rebase", action="store_true", help="also edit layouts that have changed since, if the edited items haven't")
    command.add_argument("--layouts", type=pathlib.PurePosixPath, default=LAYOUTS, help="folder of the layouts in the repository (default: %(default)s)")
    command.set_defaults(run=apply)

    command = commands.add_parser("list", help="list the reviews on a pull request")
    command.add_argument("--pr", type=int, required=True, metavar="NUMBER")
    command.add_argument("--repository", type=repository_name, metavar="OWNER/NAME", help="default: the origin of this repository")
    command.set_defaults(run=list_reviews)
    return result


def main(arguments: Sequence[str] | None = None, api: Fetch = fetch) -> int:
    options = parser().parse_args(arguments)
    try:
        options.run(options, api)
    except ReviewError as error:
        say(str(error), error=True)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
