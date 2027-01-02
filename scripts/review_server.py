#!/usr/bin/env python3
# /// script
# requires-python = ">=3.12"
# dependencies = [
#   "fonttools",
#   "numpy",
#   "pillow",
# ]
# ///
"""Serve the comic review tool locally to compare any two revisions in a browser.

  review_server.py                  uncommitted working tree vs. origin/main
  review_server.py main my-branch   any two branches, tags, or commits
  review_server.py --pull 24        an open pull request

By default this compares from the merge base, matching pull request diffs;
pass ``--direct`` to compare the two revisions directly. You can switch
revisions from the browser without restarting.

Listens on localhost only. Images are generated on demand and cached under
``output/review-cache/``, and the app and WebAssembly engine rebuild
automatically when their sources change.
"""

from __future__ import annotations

import argparse
from collections.abc import Callable, Mapping, Sequence
import concurrent.futures
import contextlib
import dataclasses
import datetime
import functools
import http
import http.server
import json
import mimetypes
import os
import pathlib
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import threading
import time
from typing import Any, Final
import urllib.parse

import publish_release
import review_app
import review_data
import web_reader

REPO_ROOT: Final = pathlib.Path(__file__).resolve().parents[1]
HOST: Final = "127.0.0.1"
DEFAULT_PORT: Final = 8788
DEFAULT_BASE: Final = "origin/main"
LONGEST_REQUEST: Final = 2_000_000
IMAGE_WORKERS: Final = 4
RECENT_COMMITS: Final = 40
PULLS_AGE: Final = datetime.timedelta(minutes=1)
"""How long to keep what GitHub said about pull requests."""
APPS_AGE: Final = datetime.timedelta(days=3)
IMAGE_RE: Final = re.compile(r"([0-9a-f]{20})(-art|-thumb)?\.webp")
IMAGE_KINDS: Final = {kind.suffix: kind for kind in (web_reader.FINISHED, web_reader.ART, web_reader.THUMB)}
FULL_RE: Final = re.compile(r"([0-9a-f]{40}|[0-9a-f]{64})\.png")
LAYOUT_RE: Final = re.compile(rf"{re.escape(review_data.LAYOUTS)}/([\w-]+)-p(\d{{3}})\.json")
PNG_SIGNATURE: Final = b"\x89PNG\r\n\x1a\n"
KEPT_FIELDS: Final = ("art", "script")
"""Fields of a layout that name other files, which the page has no reason to change."""
FOREVER: Final = "private, max-age=31536000, immutable"
"""For addresses that name the content they lead to."""
SECURITY_HEADERS: Final[Mapping[str, str]] = {
    # The page brings the rest of its policy itself, so that it's the same here as on GitHub Pages.
    "Content-Security-Policy": "frame-ancestors 'none'",
    "Cross-Origin-Resource-Policy": "same-origin",
    "Referrer-Policy": "no-referrer",
    "X-Content-Type-Options": "nosniff",
}
FIND_FONTS: Final = """
import json, sys
sys.path.insert(0, sys.argv[1])
import letter_page
from fontTools import ttLib
found = {
    role: getattr(letter_page, name)
    for role, name in {"hebrew": "HEBREW_FONT", "music": "MUSIC_FONT", "sfx-lower": "LOWERCASE_SFX_FONT"}.items()
    if hasattr(letter_page, name)
}
# The engine names a voice's second font after what it's for.
accents = {"speech": "accent", "voiceover": "accent", "verse": "roman", "scripture": "roman"}
for name, voice in letter_page.VOICES.items():
    found[name] = voice.regular
    if voice.accent:
        found[name + "-" + accents.get(name, "italic")] = voice.accent
print(json.dumps([
    {"role": role, "path": str(path), "name": ttLib.TTFont(path, fontNumber=0)["name"].getDebugName(6)}
    for role, path in found.items()
]))
"""


class RequestError(Exception):
    """Something to tell the user, with the HTTP status that goes with it."""

    def __init__(self, status: http.HTTPStatus, message: str) -> None:
        super().__init__(message)
        self.status = status


@dataclasses.dataclass(frozen=True)
class Choice:
    """The two versions to compare, as the user named them."""

    base: str = DEFAULT_BASE
    head: str = review_data.WORKTREE
    direct: bool = False
    pull: int | None = None

    @classmethod
    def from_query(cls, query: str, default: Choice) -> Choice:
        """Read the choice from a page's address. Without one, use the choice from the command line."""
        fields = dict(urllib.parse.parse_qsl(query))
        if pull := fields.get("pull"):
            if not pull.isdecimal():
                raise RequestError(http.HTTPStatus.BAD_REQUEST, "Invalid pull request number.")
            return cls(pull=int(pull))
        if not {"base", "head"} & fields.keys():
            return default
        return cls(fields.get("base", DEFAULT_BASE), fields.get("head", review_data.WORKTREE), fields.get("direct") == "1")

    @property
    def query(self) -> str:
        if self.pull is not None:
            return f"?pull={self.pull}"
        fields = {"base": self.base, "head": self.head, **({"direct": "1"} if self.direct else {})}
        return f"?{urllib.parse.urlencode(fields)}"


@dataclasses.dataclass(frozen=True)
class Resolved:
    """The commits that a choice stands for right now. The head is empty for the working folder."""

    base: str
    head: str
    base_label: str
    head_label: str
    pull: review_data.PullRequest | None = None

    @property
    def query(self) -> str:
        """An address that keeps leading to the same comparison after a branch moves."""
        return Choice(self.base, self.head or review_data.WORKTREE, direct=True).query


@dataclasses.dataclass(frozen=True)
class SavedLayout:
    blob: str
    rendered: bool
    messages: tuple[str, ...]


def png_size(start: bytes) -> review_data.Size | None:
    """Read the size of a PNG from its first 24 bytes."""
    if len(start) < 24 or not start.startswith(PNG_SIGNATURE):
        return None
    width, height = struct.unpack(">II", start[16:24])
    return width, height


class Reviewer:
    """Compares versions of one repository and keeps the results."""

    def __init__(self, root: pathlib.Path, cache: pathlib.Path) -> None:
        self.root = root
        self.cache = cache
        self.apps = cache / "review-app"
        self.build_cache = root / "output/review-build"
        (cache / "read/images").mkdir(parents=True, exist_ok=True)
        self.lock = threading.Lock()
        self.save_lock = threading.Lock()
        self.image_slots = threading.Semaphore(IMAGE_WORKERS)
        self.image_locks: dict[str, threading.Lock] = {}
        self.on_disk: dict[str, pathlib.Path] = {}
        self.sizes: dict[str, review_data.Size] = {}
        self.engines: dict[str, concurrent.futures.Future[review_app.App]] = {}
        self.pulls: dict[int, tuple[float, Mapping[str, Any]]] = {}
        self.background = concurrent.futures.ThreadPoolExecutor(2)
        self.compiler = concurrent.futures.ThreadPoolExecutor(1)
        for folder in self.apps.glob("*"):  # Every change to the page's source leaves one behind.
            if folder.stat().st_mtime < time.time() - APPS_AGE.total_seconds():
                shutil.rmtree(folder)
        self.newest_review = 0
        self.compare_commits = functools.lru_cache(maxsize=16)(self.uncached_comparison)

    # --- Choosing what to compare ---

    def resolve(self, choice: Choice) -> Resolved:
        if choice.pull is not None:
            pull = self.pull_request(choice.pull)
            base, head = pull["baseRefOid"], pull["headRefOid"]
            self.fetch(base, head)
            return Resolved(
                review_data.merge_base(self.root, base, head),
                head,
                pull["baseRefName"],
                pull["headRefName"],
                review_data.PullRequest(choice.pull, pull["title"]),
            )
        in_folder = choice.head == review_data.WORKTREE
        head = "" if in_folder else review_data.resolve(self.root, choice.head)
        base = review_data.resolve(self.root, choice.base)
        if not choice.direct:
            base = review_data.merge_base(self.root, base, head or "HEAD")
        return Resolved(base, head, choice.base, "Working folder" if in_folder else choice.head)

    def github(self, *arguments: str) -> Any:
        """Ask GitHub something with ``gh``, which has to be installed and signed in."""
        try:
            result = subprocess.run(
                ("gh", *arguments), cwd=self.root, capture_output=True, text=True, check=True, timeout=20
            )
        except FileNotFoundError:
            raise publish_release.ReleaseError("Viewing a pull request requires the GitHub CLI (`gh`).") from None
        except subprocess.TimeoutExpired:
            raise publish_release.ReleaseError("Timed out waiting for GitHub.") from None
        except subprocess.CalledProcessError as error:
            raise publish_release.ReleaseError(f"GitHub CLI failed: {error.stderr.strip()}") from None
        return json.loads(result.stdout)

    def pull_request(self, number: int) -> Mapping[str, Any]:
        oldest = time.monotonic() - PULLS_AGE.total_seconds()
        if number in self.pulls and self.pulls[number][0] > oldest:
            return self.pulls[number][1]
        fields = "number,title,headRefName,headRefOid,baseRefName,baseRefOid"
        found = self.github("pr", "view", str(number), "--json", fields)
        self.pulls[number] = (time.monotonic(), found)
        return found

    def fetch(self, *commits: str) -> None:
        """Download the commits that aren't here yet, without changing any branch."""
        listing = subprocess.run(
            ("git", "cat-file", "--batch-check"),
            cwd=self.root,
            input="".join(f"{commit}\n" for commit in commits),
            capture_output=True,
            text=True,
            check=True,
        ).stdout
        if missing := [line.split()[0] for line in listing.splitlines() if line.endswith(" missing")]:
            options = ("--quiet", "--no-tags", "--no-write-fetch-head")
            publish_release.run(self.root, "git", "fetch", *options, "origin", *missing)

    def refs(self, choice: Choice) -> Mapping[str, object]:
        """List what can be compared, for the page's menus."""

        def git(*arguments: str) -> list[list[str]]:
            listing = publish_release.run(self.root, "git", *arguments).decode("utf-8", "replace")
            return [line.split("\0") for line in listing.splitlines()]

        def branches(folder: str) -> list[Mapping[str, object]]:
            command = ("for-each-ref", "--sort=-committerdate")
            names = "--format=%(refname:short)%00%(symref)%00%(committerdate:relative)%00%(contents:subject)"
            return [
                {"ref": name, "label": name, "detail": f"{date}: {subject}"}
                for name, link, date, subject in git(*command, names, folder)
                if not link
            ]

        try:
            pulls = self.github("pr", "list", "--limit", "50", "--json", "number,title,headRefName,baseRefName")
        except publish_release.ReleaseError:
            pulls = ()  # The rest works without GitHub.
        pull_options = [
            {
                "ref": pull["headRefName"],
                "label": f"#{pull['number']} {pull['title']}",
                "detail": f"{pull['headRefName']} into {pull['baseRefName']}",
                "pull": pull["number"],
            }
            for pull in pulls
        ]
        commits = [
            {"ref": commit, "label": f"{commit[:10]} {subject}", "detail": date}
            for commit, date, subject in git("log", f"-{RECENT_COMMITS}", "--format=%H%x00%cr%x00%s", "HEAD")
        ]
        groups = [
            {
                "label": "Local",
                "options": [{"ref": review_data.WORKTREE, "label": "Working folder", "detail": "Includes uncommitted files"}],
            },
            {"label": "Pull requests", "options": pull_options},
            {"label": "Branches", "options": branches("refs/heads")},
            {"label": "Remote branches", "options": branches("refs/remotes")},
            {"label": "Tags", "options": branches("refs/tags")},
            {"label": "Recent commits", "options": commits},
        ]
        return {
            "current": {"base": choice.base, "head": choice.head, "direct": choice.direct, "pull": choice.pull},
            "groups": [group for group in groups if group["options"]],
        }

    # --- Comparing ---

    def uncached_comparison(self, base: str, head: str) -> review_data.Comparison:
        after = review_data.snapshot(self.root, head) if head else review_data.working_snapshot(self.root)
        return review_data.compare(review_data.snapshot(self.root, base), after)

    def comparison(self, resolved: Resolved) -> review_data.Comparison:
        if resolved.head:
            found = self.compare_commits(resolved.base, resolved.head)
        else:
            found = self.uncached_comparison(resolved.base, "")
            self.on_disk |= found.after.on_disk
        return dataclasses.replace(
            found,
            before=dataclasses.replace(found.before, label=resolved.base_label),
            after=dataclasses.replace(found.after, label=resolved.head_label),
        )

    def describer(self, resolved: Resolved, choice: Choice, engine_error: str = "") -> review_data.Describer:
        local = {
            "refs": f"refs{choice.query}",
            "save": None if resolved.head else "save",
            "fonts": "fonts",
        }
        context = review_data.Context(
            pull=resolved.pull, local=local, engine_error=engine_error, query=resolved.query
        )
        titles = review_data.issue_titles(self.root, resolved.head)
        return review_data.Describer(self.comparison(resolved), context, titles, self.size)

    def review(self, choice: Choice) -> Mapping[str, object]:
        resolved = self.resolve(choice)
        describer = self.describer(resolved, choice, self.engine_error())
        pages = [page for change in describer.comparison.pages for page in (change.before, change.after) if page]
        # Each size takes a git process, so an 80-page comparison would be slow one by one.
        with concurrent.futures.ThreadPoolExecutor(8) as pool:
            list(pool.map(lambda blob: self.size(blob, web_reader.FINISHED), {page.blob for page in pages}))
        self.make_ahead(describer.comparison)
        return describer.review()

    def details(self, choice: Choice, name: str) -> Mapping[str, object]:
        resolved = self.resolve(choice)
        describer = self.describer(resolved, choice)
        wanted = [
            change
            for change in describer.comparison.pages
            if review_data.has_details(change) and review_data.details_path(change) == f"review/{name}"
        ]
        if not wanted:
            raise RequestError(http.HTTPStatus.NOT_FOUND, "That page didn't change.")
        lettering = review_data.read_lettering(self.root, describer.comparison, wanted)
        return describer.details(lettering[wanted[0].id])

    # --- Images ---

    def file_of(self, blob: str) -> pathlib.Path | None:
        """Where the picture is in the working folder, if git doesn't have it and it hasn't changed since."""
        path = self.on_disk.get(blob)
        if path is None:
            return None
        with contextlib.suppress(publish_release.ReleaseError):
            if publish_release.run(self.root, "git", "hash-object", "--", str(path)).decode().strip() == blob:
                return path
        raise RequestError(http.HTTPStatus.GONE, "This image has changed. Reload the page.")

    def picture(self, blob: str) -> bytes:
        """Return a full-size PNG."""
        path = self.file_of(blob)
        try:
            data = path.read_bytes() if path else web_reader.read_blob(self.root, blob)
        except (RuntimeError, OSError):
            raise RequestError(http.HTTPStatus.NOT_FOUND, "Image not found.") from None
        if not data.startswith(PNG_SIGNATURE):
            raise RequestError(http.HTTPStatus.NOT_FOUND, "Not a valid PNG image.")
        return data

    def size(self, blob: str, kind: web_reader.ImageKind) -> review_data.Size:
        """Return the size that the web copy of a picture has, without making it."""
        if blob not in self.sizes:
            if path := self.on_disk.get(blob):
                with path.open("rb") as file:
                    start = file.read(24)
            else:
                # Stop git after the first few bytes, instead of reading several megabytes.
                with subprocess.Popen(
                    ("git", "cat-file", "blob", blob), cwd=self.root, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL
                ) as process:
                    assert process.stdout is not None
                    start = process.stdout.read(24)
                    process.kill()
            # Something else with a .png name still gets a place on the page, where its image shows as broken.
            self.sizes[blob] = png_size(start) or (2048, 3072)
        return web_reader.web_size(*self.sizes[blob])

    def full_name(self, prefix: str) -> str:
        """Return the blob that an image's shorter name stands for."""
        if known := next((blob for blob in (*self.on_disk, *self.sizes) if blob.startswith(prefix)), None):
            return known
        try:
            return publish_release.run(self.root, "git", "rev-parse", "--verify", f"{prefix}^{{blob}}").decode().strip()
        except publish_release.ReleaseError:
            raise RequestError(http.HTTPStatus.NOT_FOUND, "Image not found.") from None

    def image(self, blob: str, kind: web_reader.ImageKind) -> pathlib.Path:
        """Return the web copy of a picture, making it if this is the first time."""
        target = self.cache / web_reader.image_path(blob, kind)
        if target.exists():
            return target
        if kind is web_reader.THUMB:
            self.image(blob, web_reader.FINISHED)
            return web_reader.write_thumb(self.cache, blob)
        with self.lock:
            lock = self.image_locks.setdefault(target.name, threading.Lock())
        with lock, self.image_slots:
            if not target.exists():
                web_reader.save_image(self.picture(blob), target, kind)
        return target

    def make_ahead(self, comparison: review_data.Comparison) -> None:
        """Start making the images of a comparison in order, so that they're usually ready before they're needed."""
        with self.lock:
            self.newest_review += 1
            number = self.newest_review

        def make(blob: str) -> None:
            if number == self.newest_review:  # Otherwise somebody has opened another comparison since.
                with contextlib.suppress(RequestError, OSError):
                    self.image(blob, web_reader.FINISHED)

        for change in comparison.pages:
            for page in (change.after, change.before):
                if page and not (self.cache / web_reader.image_path(page.blob)).exists():
                    self.background.submit(make, page.blob)

    # --- The page itself ---

    def app(self, sources: review_app.Sources) -> str:
        """Build the page if its source has changed, and return its key. The engine follows in the background."""
        key = sources.app_key
        with self.lock:
            if key not in self.engines or not (self.apps / key).is_dir():
                review_app.assemble(sources, self.build_cache, self.apps)
                self.engines[key] = self.compiler.submit(
                    review_app.add_engine, sources, self.build_cache, self.apps / key, retry=True
                )
        return key

    def engine_error(self) -> str:
        """Say why the newest engine couldn't be built, if that's known already."""
        with self.lock:
            newest = next(reversed(self.engines.values()), None)
        return newest.result().engine_error if newest and newest.done() and not newest.exception() else ""

    def app_file(self, name: str) -> pathlib.Path:
        key, _, rest = name.partition("/")
        with self.lock:
            engine = self.engines.get(key)
        if engine is None:
            raise RequestError(http.HTTPStatus.NOT_FOUND, "This build of the review app is no longer available. Reload the page.")
        if rest == review_app.ENGINE_NAME and (error := engine.result().engine_error):  # Waits for the compiler.
            raise RequestError(http.HTTPStatus.SERVICE_UNAVAILABLE, error)
        return inside(self.apps / key, rest)

    def page(self, choice: Choice) -> str:
        sources = review_app.Sources.at(self.root, "")
        key = self.app(sources)
        name = f"#{choice.pull}" if choice.pull is not None else f"{choice.base} and {choice.head}"
        return review_app.render_page(
            sources, f"Changes in {name} – Unsong", f"review-app/{key}/", f"review.json{choice.query}"
        )

    # --- Fonts ---

    @functools.cached_property
    def fonts(self) -> Mapping[str, Mapping[str, str]]:
        """The fonts that letter_page.py finds on this computer, by role. They mustn't be published."""
        lettering = self.root / "visual-bible/typography/lettering"
        result = subprocess.run(
            (sys.executable, "-c", FIND_FONTS, str(lettering)), capture_output=True, text=True, check=False
        )
        if result.returncode:
            reason = (result.stderr.strip().splitlines() or ["command failed"])[-1]
            raise RequestError(http.HTTPStatus.SERVICE_UNAVAILABLE, f"Could not resolve fonts via letter_page.py: {reason}")
        return {font["role"]: font for font in json.loads(result.stdout)}

    @functools.cached_property
    def installed_fonts(self) -> Mapping[str, pathlib.Path]:
        """The fonts installed on this computer, by PostScript name. Without fontconfig there are none."""
        try:
            result = subprocess.run(
                ("fc-list", "--format", "%{postscriptname}\t%{file}\n"), capture_output=True, text=True, check=True
            )
        except (OSError, subprocess.CalledProcessError):
            return {}
        fonts = (line.partition("\t") for line in result.stdout.splitlines())
        # A collection has several fonts in one file, which the engine can't tell apart.
        return {name: pathlib.Path(path) for name, _, path in fonts if path.lower().endswith((".ttf", ".otf"))}

    # --- Saving ---

    def blob_of(self, path: pathlib.Path) -> str:
        return publish_release.run(self.root, "git", "hash-object", "--", str(path)).decode().strip()

    def save(self, name: str, base: str, text: str, render: bool) -> SavedLayout:
        """Replace a layout in the working folder, if it's still the one that was edited."""
        match = LAYOUT_RE.fullmatch(name)
        path = self.root / name
        if not match or path.is_symlink() or not path.is_file():
            raise RequestError(http.HTTPStatus.FORBIDDEN, "Only layouts that exist can be saved.")
        if not path.resolve().is_relative_to(self.root / review_data.LAYOUTS):
            raise RequestError(http.HTTPStatus.FORBIDDEN, "Only layouts in the repository can be saved.")
        with self.save_lock:
            changed = RequestError(
                http.HTTPStatus.CONFLICT, f"{path.name} changed after you opened it, so nothing was saved. Reload the page."
            )
            if self.blob_of(path) != base:
                raise changed
            check_layout(text, path.read_text(encoding="utf-8"))
            handle, temporary = tempfile.mkstemp(prefix=f".{path.stem}.", suffix=".tmp", dir=path.parent)
            try:
                with os.fdopen(handle, "wb") as file:
                    file.write(text.encode("utf-8"))
                    file.flush()
                    os.fsync(file.fileno())
                os.chmod(temporary, path.stat().st_mode & 0o777)
                if self.blob_of(path) != base:  # Look again as late as possible.
                    raise changed
                os.replace(temporary, path)
            except BaseException:
                pathlib.Path(temporary).unlink(missing_ok=True)
                raise
            rendered, messages = self.render(path, match[1], match[2]) if render else (False, ())
            return SavedLayout(self.blob_of(path), rendered, messages)

    def render(self, layout: pathlib.Path, chapter: str, number: str) -> tuple[bool, tuple[str, ...]]:
        """Letter a finished page again, as ``make letter`` does, and archive the one it replaces."""
        folder = self.root / "chapters" / chapter
        target = folder / f"finished-pages/page-{number}.png"
        if not target.parent.is_dir():
            return False, (f"{chapter} has no finished pages, so nothing was drawn.",)
        new = target.with_name(f".page-{number}.new.png")
        new.unlink(missing_ok=True)
        try:
            result = subprocess.run(
                (sys.executable, str(self.root / "visual-bible/typography/lettering/letter_page.py"), str(layout), str(new)),
                cwd=self.root,
                capture_output=True,
                text=True,
                check=False,
            )
            notes = tuple(line.removeprefix("Note: ") for line in result.stdout.splitlines())
            if result.returncode or not new.exists():
                lines = result.stderr.strip().splitlines()
                # A refusal lists its reasons. Anything else is a traceback, which ends with the reason.
                reasons = lines[1:] if lines[:1] == ["Not saved:"] else lines[-1:]
                refused = "The layout was saved, but letter_page.py could not render the page."
                return False, (refused, *(line.removeprefix("- ") for line in reasons), *notes)
            if target.exists():
                if target.read_bytes() == new.read_bytes():
                    return True, notes
                archive(target, folder / "archive")
            new.replace(target)
            return True, notes
        finally:
            new.unlink(missing_ok=True)


def archive(page: pathlib.Path, folder: pathlib.Path) -> pathlib.Path:
    """Copy a page into the archive under a name that isn't taken."""
    folder.mkdir(exist_ok=True)
    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    name = f"{page.stem}-pre-reletter-{stamp}"
    target = folder / f"{name}.png"
    count = 1
    while target.exists():
        count += 1
        target = folder / f"{name}-{count}.png"
    shutil.copy2(page, target)
    return target


def check_layout(text: str, old_text: str) -> None:
    """Refuse a layout that isn't one, or that takes its art or words from somewhere else."""

    def refuse(message: str) -> RequestError:
        return RequestError(http.HTTPStatus.UNPROCESSABLE_ENTITY, message)

    try:
        layout, old = json.loads(text), json.loads(old_text)
    except (ValueError, RecursionError):
        raise refuse("The layout isn't valid JSON.") from None
    if not isinstance(layout, dict) or not isinstance(layout.get("items"), list):
        raise refuse("Layout is missing an `items` list.")
    if any(layout.get(field) != old.get(field) for field in KEPT_FIELDS):
        raise refuse("Cannot modify `art` or `script` from the review editor.")


def inside(folder: pathlib.Path, name: str) -> pathlib.Path:
    """Return a file in a folder. Refuse a path that leads out of it."""
    path = (folder / name).resolve()
    if not path.is_relative_to(folder.resolve()) or not path.is_file():
        raise RequestError(http.HTTPStatus.NOT_FOUND, "Not found.")
    return path


@dataclasses.dataclass(frozen=True)
class Response:
    kind: str
    body: bytes
    headers: Mapping[str, str] = dataclasses.field(default_factory=dict)
    status: http.HTTPStatus = http.HTTPStatus.OK


def as_json(value: object, status: http.HTTPStatus = http.HTTPStatus.OK) -> Response:
    return Response("application/json", review_data.as_json(value).encode(), status=status)


class Server(http.server.ThreadingHTTPServer):
    daemon_threads = True

    def __init__(self, port: int, reviewer: Reviewer, choice: Choice) -> None:
        super().__init__((HOST, port), Handler)
        self.reviewer = reviewer
        self.choice = choice

    @property
    def hosts(self) -> tuple[str, ...]:
        return tuple(f"{name}:{self.server_port}" for name in (HOST, "localhost"))

    @property
    def url(self) -> str:
        return f"http://{HOST}:{self.server_port}/changes.html"


class Handler(http.server.BaseHTTPRequestHandler):
    server: Server
    protocol_version = "HTTP/1.1"  # A page loads many small files, which can share a connection.
    timeout = 60

    def do_GET(self) -> None:
        self.respond(self.get)

    def do_POST(self) -> None:
        self.respond(self.post)

    def respond(self, action: Callable[[str, str], Response]) -> None:
        try:
            # Another site could point its own name at this address, so the name has to be this computer's.
            if self.headers.get("Host") not in self.server.hosts:
                raise RequestError(http.HTTPStatus.FORBIDDEN, "This address is not allowed.")
            address = urllib.parse.urlsplit(self.path)
            response = action(urllib.parse.unquote(address.path).removeprefix("/"), address.query)
        except RequestError as error:
            response = as_json({"error": str(error)}, error.status)
        except publish_release.ReleaseError as error:
            response = as_json({"error": str(error)}, http.HTTPStatus.UNPROCESSABLE_ENTITY)
        except Exception as error:  # The page shows it. Without this the browser would only say that it failed.
            message = f"{type(error).__name__}: {error}"
            print(message, file=sys.stderr)
            response = as_json({"error": message}, http.HTTPStatus.INTERNAL_SERVER_ERROR)
        if response.status >= http.HTTPStatus.BAD_REQUEST:
            self.close_connection = True  # The rest of a refused request may still be on its way.
        with contextlib.suppress(ConnectionError):
            self.send_response(response.status)
            headers = {"Cache-Control": "no-cache", **SECURITY_HEADERS, **response.headers}
            for name, value in {"Content-Type": response.kind, "Content-Length": str(len(response.body)), **headers}.items():
                self.send_header(name, value)
            if self.close_connection:
                self.send_header("Connection", "close")
            self.end_headers()
            self.wfile.write(response.body)

    def get(self, path: str, query: str) -> Response:
        reviewer = self.server.reviewer
        if self.headers.get("Sec-Fetch-Site") == "cross-site" and self.headers.get("Sec-Fetch-Mode") != "navigate":
            raise RequestError(http.HTTPStatus.FORBIDDEN, "Cross-site requests are not allowed.")
        folder, _, name = path.rpartition("/")
        match folder, name:
            case "", "":
                target = f"/changes.html{f'?{query}' if query else ''}"
                return Response("text/plain", b"", {"Location": target}, http.HTTPStatus.FOUND)
            case "", "changes.html":
                return Response("text/html; charset=utf-8", reviewer.page(self.choice(query)).encode())
            case "", "review.json":
                return as_json(reviewer.review(self.choice(query)))
            case "", "refs":
                return as_json(reviewer.refs(self.choice(query)))
            case "", "fonts":
                fonts = [
                    {"role": role, "name": font["name"], "url": f"fonts/{role}"} for role, font in reviewer.fonts.items()
                ]
                return as_json({"fonts": fonts})
            case "review", _:
                return as_json(reviewer.details(self.choice(query), name))
            case "read/images", _ if match := IMAGE_RE.fullmatch(name):
                kind = IMAGE_KINDS[match[2] or ""]
                image = reviewer.image(reviewer.full_name(match[1]), kind)
                return Response("image/webp", image.read_bytes(), {"Cache-Control": FOREVER})
            case "full", _ if match := FULL_RE.fullmatch(name):
                return Response("image/png", reviewer.picture(match[1]), {"Cache-Control": FOREVER})
            case "fonts", "installed":
                names = dict.fromkeys(urllib.parse.parse_qs(query).get("name", ()))
                found = [
                    {"name": name, "url": f"fonts/installed/{urllib.parse.quote(name)}"}
                    for name in names
                    if name in reviewer.installed_fonts
                ]
                return as_json({"fonts": found})
            case "fonts/installed", _ if name in reviewer.installed_fonts:
                return Response("font/ttf", reviewer.installed_fonts[name].read_bytes())
            case "fonts", _ if name in reviewer.fonts:
                font = reviewer.fonts[name]
                return Response("font/ttf", pathlib.Path(font["path"]).read_bytes(), {"X-Font-Name": font["name"]})
        if path.startswith("review-app/"):
            file = reviewer.app_file(path.removeprefix("review-app/"))
            kind = "application/wasm" if file.suffix == ".wasm" else mimetypes.guess_type(file.name)[0]
            return Response(kind or "application/octet-stream", file.read_bytes(), {"Cache-Control": FOREVER})
        raise RequestError(http.HTTPStatus.NOT_FOUND, "Not found.")

    def choice(self, query: str) -> Choice:
        return Choice.from_query(query, self.server.choice)

    def post(self, path: str, query: str) -> Response:
        # Browsers always say which site a POST comes from, so a request that doesn't say is refused too.
        own = f"http://{self.headers['Host']}"
        if self.headers.get("Origin") != own or self.headers.get("Sec-Fetch-Site", "same-origin") != "same-origin":
            raise RequestError(http.HTTPStatus.FORBIDDEN, "Save requests must originate from the review page.")
        if self.headers.get_content_type() != "application/json":
            raise RequestError(http.HTTPStatus.UNSUPPORTED_MEDIA_TYPE, "Changes must be sent as JSON.")
        length = self.headers.get("Content-Length", "")
        if not length.isdecimal() or int(length) > LONGEST_REQUEST:
            raise RequestError(http.HTTPStatus.REQUEST_ENTITY_TOO_LARGE, "Missing or oversized Content-Length header.")
        if path != "save":
            raise RequestError(http.HTTPStatus.NOT_FOUND, "Not found.")
        try:
            request = json.loads(self.rfile.read(int(length)))
        except (ValueError, RecursionError):
            raise RequestError(http.HTTPStatus.BAD_REQUEST, "Invalid JSON body.") from None
        match request:
            case {"path": str(name), "base": str(base), "text": str(text)}:
                render = request.get("render") is True
                return as_json(dataclasses.asdict(self.server.reviewer.save(name, base, text, render)))
        raise RequestError(http.HTTPStatus.BAD_REQUEST, "Incomplete save request.")

    def log_message(self, format: str, *args: object) -> None:
        """Keep the terminal quiet. The page shows every error."""


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("base", nargs="?", default=DEFAULT_BASE, help="what to compare with (default: %(default)s)")
    parser.add_argument(
        "head", nargs="?", default=review_data.WORKTREE, help="the version with the changes (default: %(default)s)"
    )
    parser.add_argument("--pull", "--pr", type=int, metavar="NUMBER", help="compare what this pull request changes")
    parser.add_argument("--direct", action="store_true", help="compare the two as they are, not since they split")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT, help="0 picks a free one (default: %(default)s)")
    parser.add_argument("--repository", type=pathlib.Path, default=REPO_ROOT, help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    root = args.repository.resolve()
    choice = Choice(args.base, args.head, args.direct, args.pull)
    reviewer = Reviewer(root, root / "output/review-cache")
    try:
        reviewer.resolve(choice)  # Say now if there's no such branch, instead of in the browser.
        server = Server(args.port, reviewer, choice)
    except publish_release.ReleaseError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    except OSError as error:
        print(f"error: Can't use port {args.port}: {error.strerror}. Try another one with --port.", file=sys.stderr)
        return 1
    print(f"Serving on {server.url}\nPress Ctrl+C to quit.", flush=True)
    with server, contextlib.suppress(KeyboardInterrupt):
        server.serve_forever()
    for pool in (reviewer.background, reviewer.compiler):
        pool.shutdown(wait=False, cancel_futures=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
