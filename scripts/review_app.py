#!/usr/bin/env python3
"""Build the review tool bundle, compiling its Rust lettering engine to WebAssembly.

See ``review/DESIGN.md`` for the bundle layout. Output is keyed by a content
hash of its sources so previews with identical inputs share a build. The
compiled WebAssembly module is cached separately because the UI changes more
often than the Rust crate and compilation is the slowest step.

If Cargo is unavailable or compilation fails, the review page still builds
without the lettering editor.
"""

from __future__ import annotations

import argparse
from collections.abc import Iterator, Mapping, Sequence
import contextlib
import dataclasses
import fcntl
import hashlib
import html
import io
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tomllib
from typing import Final

from PIL import Image, ImageChops

import publish_release
import review_data

REPO_ROOT: Final = pathlib.Path(__file__).resolve().parents[1]
APP: Final = "review/app/"
TEMPLATE: Final = "review/app/index.html"
ENGINE: Final = "review/engine/"
FONTS: Final = "visual-bible/typography/fonts/custom/"
FRAMES: Final[Mapping[str, str]] = {
    f"frames/{colour}.webp": f"visual-bible/typography/assets/telepathy-frame-{colour}-chroma.png"
    for colour in ("cream", "blue")
}
SCRIPT: Final = "scripts/review_app.py"
SOURCES: Final = (APP, ENGINE, FONTS, *FRAMES.values(), SCRIPT)
NOT_COMPILED: Final = ("tests/", "tools/", "target/")
"""Folders of the engine that don't change what it does here."""
TARGET: Final = "wasm32-unknown-unknown"
ENGINE_NAME: Final = "engine.wasm"
ERROR_NAME: Final = "engine-error.txt"
PLACEHOLDER_RE: Final = re.compile(r"\{\{(title|app|data)\}\}")


@dataclasses.dataclass(frozen=True)
class App:
    key: str
    engine_error: str = ""
    """Why it has no caption editor."""


@dataclasses.dataclass(frozen=True)
class Sources:
    """The files that a build is made from, at a commit or in the working folder."""

    root: pathlib.Path
    snapshot: review_data.Snapshot

    @classmethod
    def at(cls, root: pathlib.Path, commit: str) -> Sources:
        """Read the sources from git. CI's checkout doesn't have all of them as files."""
        if commit:
            return cls(root, review_data.snapshot(root, commit, folders=SOURCES))
        return cls(root, review_data.working_snapshot(root, SOURCES))

    @property
    def app(self) -> tuple[str, ...]:
        fonts = (path for path in self.snapshot.files if path.startswith(FONTS) and path.endswith(".ttf"))
        files = (path for path in self.snapshot.files if path.startswith(APP) and path != TEMPLATE)
        return (*files, *fonts)

    @property
    def engine(self) -> tuple[str, ...]:
        return tuple(
            path
            for path in self.snapshot.files
            if path.startswith(ENGINE)
            and not path.removeprefix(ENGINE).startswith(NOT_COMPILED)
            and not path.endswith(".md")
        )

    @property
    def frames(self) -> tuple[str, ...]:
        return tuple(path for path in FRAMES.values() if path in self.snapshot.files)

    def key(self, *paths: str) -> str:
        """Identify the content of these files."""
        listing = "".join(f"{self.snapshot.files.get(path)} {path}\n" for path in sorted(paths))
        return hashlib.sha256(listing.encode()).hexdigest()[:20]

    @property
    def app_key(self) -> str:
        return self.key(TEMPLATE, *self.app, *self.engine, *self.frames, SCRIPT)

    def read(self, *paths: str) -> Mapping[str, bytes]:
        return review_data.read_files(self.root, self.snapshot, paths)


@contextlib.contextmanager
def locked(folder: pathlib.Path, part: str) -> Iterator[None]:
    """Let only one build make this part at a time, so that two don't compile the same engine.

    The parts have their own locks, because the page shouldn't have to wait for the compiler.
    """
    folder.mkdir(parents=True, exist_ok=True)
    with (folder / f"{part}.lock").open("w") as file:
        fcntl.flock(file, fcntl.LOCK_EX)
        yield


def write(folder: pathlib.Path, files: Mapping[str, bytes]) -> None:
    for name, data in files.items():
        target = folder / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)


def replace_file(target: pathlib.Path, data: bytes) -> None:
    """Write a file so that an interrupted build can't leave half of it."""
    target.parent.mkdir(parents=True, exist_ok=True)
    partial = target.with_name(f"{target.name}.partial")
    partial.write_bytes(data)
    partial.replace(target)


def transparent_frame(picture: bytes) -> bytes:
    """Make the green around a telepathy frame transparent, exactly like ``framed()`` in letter_page.py.

    That one needs numpy, which the site build doesn't have.
    """
    with Image.open(io.BytesIO(picture)) as source:
        red, green, blue = source.convert("RGB").split()
    other = ImageChops.lighter(red, blue)
    spill = ImageChops.subtract(green, other)
    alpha = spill.point([round(255 * (1 - min(max((value - 30) / 190, 0), 1))) for value in range(256)])
    is_background = spill.point([255 if value > 30 else 0 for value in range(256)])
    clean = Image.merge("RGBA", (red, Image.composite(other, green, is_background), blue, alpha))
    file = io.BytesIO()
    clean.save(file, "WEBP", quality=90, alpha_quality=100)
    return file.getvalue()


class CompileError(Exception):
    pass


def compile_engine(sources: Sources, cache: pathlib.Path) -> bytes:
    """Compile the engine and return the WebAssembly module."""
    if not sources.engine:
        raise CompileError("Review engine source files are missing.")
    if shutil.which("cargo") is None:
        raise CompileError("Cargo isn't installed. Install Rust from https://rustup.rs/ and build again.")
    # Always in the same folder, because cargo starts over when a crate's folder has another name.
    folder = cache / "source"
    shutil.rmtree(folder, ignore_errors=True)
    write(folder, {path.removeprefix(ENGINE): data for path, data in sources.read(*sources.engine).items()})
    locked_versions = ("--locked",) if (folder / "Cargo.lock").exists() else ()
    # Cargo has to start in the crate's folder to use the version of Rust in its rust-toolchain.toml.
    result = subprocess.run(
        ("cargo", "build", "--release", "--lib", "--target", TARGET, *locked_versions),
        cwd=folder,
        env={**os.environ, "CARGO_TARGET_DIR": str(cache / "target"), "CARGO_TERM_COLOR": "never"},
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode:
        print(result.stderr, file=sys.stderr)
        errors = (line for line in result.stderr.splitlines() if line.startswith("error"))
        raise CompileError(f"Failed to compile the review engine: {next(errors, 'cargo build failed.')}")
    manifest = tomllib.loads((folder / "Cargo.toml").read_text(encoding="utf-8"))
    name = manifest.get("lib", {}).get("name") or manifest["package"]["name"].replace("-", "_")
    module = cache / "target" / TARGET / "release" / f"{name}.wasm"
    if not module.is_file():
        raise CompileError("Review engine did not produce a WebAssembly module.")
    return optimized(module)


def optimized(module: pathlib.Path) -> bytes:
    """Make the module smaller and faster with wasm-opt, if it's installed."""
    if shutil.which("wasm-opt"):
        smaller = module.with_suffix(".optimized")
        result = subprocess.run(
            ("wasm-opt", "-O3", str(module), "-o", str(smaller)), capture_output=True, text=True, check=False
        )
        if result.returncode == 0:
            return smaller.read_bytes()
        print(f"wasm-opt failed, so the engine isn't optimized: {result.stderr}", file=sys.stderr)
    return module.read_bytes()


def cached_engine(sources: Sources, cache: pathlib.Path) -> bytes:
    path = cache / "engine" / f"{sources.key(*sources.engine)}.wasm"
    if not path.exists():
        replace_file(path, compile_engine(sources, cache))
    os.utime(path)  # Remember that it's still used. See remove_unused().
    return path.read_bytes()


def cached_frame(sources: Sources, source: str, cache: pathlib.Path) -> bytes:
    path = cache / "frames" / f"{sources.key(source)}.webp"
    if not path.exists():
        replace_file(path, transparent_frame(sources.read(source)[source]))
    os.utime(path)
    return path.read_bytes()


def remove_unused(cache: pathlib.Path, since: float) -> None:
    """Delete engines and frames that no build has used since this time."""
    for folder in ("engine", "frames"):
        for path in (cache / folder).glob("*"):
            if path.stat().st_mtime < since:
                path.unlink()


def existing(folder: pathlib.Path) -> App | None:
    """Return the build in this folder, if it's finished."""
    error = folder / ERROR_NAME
    if (folder / ENGINE_NAME).exists():
        return App(folder.name)
    return App(folder.name, error.read_text(encoding="utf-8")) if error.exists() else None


def assemble(sources: Sources, cache: pathlib.Path, output_dir: pathlib.Path) -> str:
    """Put everything except the engine in ``output_dir/<key>/``, unless it's there, and return the key."""
    key = sources.app_key
    with locked(cache, "app"):
        if (output_dir / key).is_dir():
            return key
        files: dict[str, bytes] = {}
        for path, data in sources.read(*sources.app).items():
            name = path.removeprefix(APP) if path.startswith(APP) else f"fonts/{pathlib.PurePath(path).name}"
            files[name] = data
        for name, source in FRAMES.items():
            if source in sources.frames:
                files[name] = cached_frame(sources, source, cache)
        partial = output_dir / f".{key}.partial"
        shutil.rmtree(partial, ignore_errors=True)
        write(partial, files)
        partial.rename(output_dir / key)
    return key


def add_engine(sources: Sources, cache: pathlib.Path, folder: pathlib.Path, *, retry: bool = False) -> App:
    """Add the engine to an app that ``assemble()`` made, compiling it if this version of it is new.

    An earlier failure is final unless ``retry`` is set, so that a broken engine isn't compiled for every preview.
    """
    with locked(cache, "engine"):
        found = existing(folder)
        if found and not (retry and found.engine_error):
            return found
        try:
            engine = cached_engine(sources, cache)
        except CompileError as problem:
            replace_file(folder / ERROR_NAME, str(problem).encode())
            return App(folder.name, str(problem))
        replace_file(folder / ENGINE_NAME, engine)
        (folder / ERROR_NAME).unlink(missing_ok=True)
        return App(folder.name)


def build(sources: Sources, cache: pathlib.Path, output_dir: pathlib.Path, *, retry: bool = False) -> App:
    """Put the whole app in ``output_dir/<key>/``, unless it's there."""
    key = assemble(sources, cache, output_dir)
    return add_engine(sources, cache, output_dir / key, retry=retry)


def render_page(sources: Sources, title: str, app_url: str, data_url: str) -> str:
    """Fill in ``index.html``. It isn't part of the app, because each comparison has its own copy."""
    if TEMPLATE not in sources.snapshot.files:
        raise publish_release.ReleaseError("Review tool template (review/app/index.html) is missing.")
    template = sources.read(TEMPLATE)[TEMPLATE].decode("utf-8")
    values = {"title": title, "app": app_url, "data": data_url}
    return PLACEHOLDER_RE.sub(lambda match: html.escape(values[match[1]]), template)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--commit", help="build this commit instead of the working folder")
    parser.add_argument("--cache", type=pathlib.Path, default=REPO_ROOT / "output/review-build")
    parser.add_argument("--output-dir", type=pathlib.Path, default=REPO_ROOT / "output/review-app")
    parser.add_argument("--strict", action="store_true", help="fail if the engine can't be built")
    args = parser.parse_args(argv)
    commit = review_data.resolve(REPO_ROOT, args.commit) if args.commit else ""
    app = build(Sources.at(REPO_ROOT, commit), args.cache, args.output_dir, retry=True)
    print(args.output_dir / app.key)
    if app.engine_error:
        print(f"Built without the lettering editor: {app.engine_error}", file=sys.stderr)
    return 1 if args.strict and app.engine_error else 0


if __name__ == "__main__":
    sys.exit(main())
