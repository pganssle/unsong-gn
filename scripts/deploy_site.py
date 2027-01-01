#!/usr/bin/env python3
"""Build everything GitHub Pages serves: the site, and a draft for each open pull request.

A repository has only one Pages site and every deployment replaces all of it, so
the drafts are rebuilt each time and go in ``preview/pr-N/``. Each one shows the
result of merging the pull request into the current commit. A pull request that
can't be built gets a page saying so, and doesn't stop the rest.

The Pages workflow runs this. It also writes a comment and a check for each pull request.
"""

from __future__ import annotations

import argparse
from collections.abc import Mapping, Sequence
import dataclasses
import html
import json
import pathlib
import re
import subprocess
import sys
import tempfile
import time
from typing import Any, Final

import build_site
import publish_release
import release_manifest
import review_app
import web_reader

COMMENT_MARKER: Final = "<!-- site-preview -->"
"""The workflow finds the comment to update by this."""
REVIEW_HEAD_RE: Final = re.compile(r'"head": ?"([0-9a-f]{64}|[0-9a-f]{40})"')
REVIEWERS: Final = frozenset({"OWNER", "MEMBER", "COLLABORATOR"})
"""Anyone can comment, but only these can have a version's pictures put on the site."""
MOST_REVIEWED: Final = 4


@dataclasses.dataclass(frozen=True)
class PullRequest:
    number: int
    title: str
    head: str
    base: str
    """The tip of the branch it targets. For a stacked pull request, that isn't main."""
    head_label: str = ""
    base_label: str = ""
    reviewed: tuple[str, ...] = ()
    """Earlier commits that reviews were posted on, newest first."""

    @property
    def folder(self) -> str:
        return f"preview/pr-{self.number}"

    @property
    def url(self) -> str:
        return f"{release_manifest.SITE_URL}{self.folder}/"


def reviewed_commits(raw: Mapping[str, Any]) -> tuple[str, ...]:
    """Find the commits that the reviews in a pull request's comments are about, newest first."""
    heads = (
        head
        for comment in reversed(raw.get("comments", ()))
        if comment["authorAssociation"] in REVIEWERS and "```json unsong-review" in comment["body"]
        for head in REVIEW_HEAD_RE.findall(comment["body"])
        if head != raw["headRefOid"]
    )
    return tuple(dict.fromkeys(heads))[:MOST_REVIEWED]


def load_pull_requests(path: pathlib.Path) -> tuple[PullRequest, ...]:
    """Read the output of ``gh pr list``, leaving out forks, whose code mustn't run here."""
    return tuple(
        PullRequest(
            raw["number"],
            raw["title"],
            raw["headRefOid"],
            raw["baseRefOid"],
            raw.get("headRefName", ""),
            raw.get("baseRefName", ""),
            reviewed_commits(raw),
        )
        for raw in json.loads(path.read_text(encoding="utf-8"))
        if not raw["isCrossRepository"]
    )


def published_manifest(root: pathlib.Path) -> release_manifest.Manifest:
    """Leave out a release that is prepared but not uploaded, so no link goes to a missing file."""
    manifest = release_manifest.load(root / publish_release.MANIFEST_NAME)
    listing = publish_release.run(root, "git", "ls-remote", "--tags", "origin").decode()
    tags = {line.split("refs/tags/", 1)[1] for line in listing.splitlines()}
    return release_manifest.Manifest(tuple(release for release in manifest.releases if release.tag in tags))


def merge(worktree: pathlib.Path, commit: str) -> str:
    """Merge a commit and return the result."""
    identity = ("-c", "user.name=preview", "-c", "user.email=preview@localhost", "-c", "commit.gpgsign=false")
    # Looking for renames would download the artwork to compare it.
    command = ("merge", "--quiet", "--no-edit", "-X", "no-renames", commit)
    result = subprocess.run(("git", *identity, *command), cwd=worktree, capture_output=True, text=True, check=False)
    if result.returncode:
        print(result.stdout, result.stderr, file=sys.stderr)
        raise publish_release.ReleaseError("It couldn't be merged into main. It probably has conflicts.")
    return publish_release.run(worktree, "git", "rev-parse", "HEAD").decode().strip()


def fetch(root: pathlib.Path, pulls: Sequence[PullRequest]) -> None:
    """Fetch the commits of every pull request."""
    commits = dict.fromkeys(commit for pull in pulls for commit in (pull.base, pull.head))
    if commits:
        publish_release.run(root, "git", "fetch", "--quiet", "origin", *commits)


def fetch_reviewed(root: pathlib.Path, pull: PullRequest) -> tuple[str, ...]:
    """Fetch the earlier versions that were reviewed, and return those that GitHub still has."""

    def available(commits: Sequence[str]) -> bool:
        command = ("git", "fetch", "--quiet", "origin", *commits)
        return subprocess.run(command, cwd=root, capture_output=True, check=False).returncode == 0

    if not pull.reviewed or available(pull.reviewed):
        return pull.reviewed
    return tuple(commit for commit in pull.reviewed if available((commit,)))


def build_preview(
    root: pathlib.Path, pull: PullRequest, published: pathlib.Path, output_dir: pathlib.Path, build_cache: pathlib.Path
) -> str:
    """Build one draft with the pull request's own scripts and return a summary of its changes."""
    main = publish_release.run(root, "git", "rev-parse", "HEAD").decode().strip()
    with tempfile.TemporaryDirectory() as temporary:
        merged = pathlib.Path(temporary) / "merged"
        publish_release.run(root, "git", "worktree", "add", "--quiet", "--detach", str(merged), "HEAD")
        try:
            # A stacked pull request includes the ones below it, but only its own changes are listed.
            base = merge(merged, pull.base)
            merge(merged, pull.head)
            result = subprocess.run(
                (
                    sys.executable,
                    str(merged / "scripts/build_site.py"),
                    f"--preview={pull.number}",
                    f"--title={pull.title}",
                    f"--base={base}",
                    f"--manifest={published}",
                    "--image-base=../../",
                    # The review tool links to these, because the merges are never pushed.
                    f"--pull-head={pull.head}",
                    f"--pull-base={pull.base}",
                    f"--main={main}",
                    f"--head-label={pull.head_label}",
                    f"--base-label={pull.base_label}",
                    f"--build-cache={build_cache}",
                    *(f"--reviewed={commit}" for commit in fetch_reviewed(root, pull)),
                    f"--output-dir={output_dir / pull.folder}",
                ),
                cwd=merged,
                capture_output=True,
                text=True,
                check=False,
            )
            if result.returncode:
                print(result.stdout, result.stderr, file=sys.stderr)
                last_line = (result.stderr.strip().splitlines() or ["The build failed."])[-1]
                raise publish_release.ReleaseError(last_line)
            return result.stdout.strip().splitlines()[-1]
        finally:
            publish_release.run(root, "git", "worktree", "remove", "--force", str(merged))


def write_check(pull: PullRequest, succeeded: bool, summary: str, comments_dir: pathlib.Path) -> None:
    """Write the check shown on a pull request, which links to its draft. It's named after the commit it's for."""
    check = {
        "state": "success" if succeeded else "failure",
        "context": "Site preview",
        "description": summary[:140],  # GitHub refuses longer ones.
        "target_url": pull.url,
    }
    (comments_dir / f"{pull.head}.json").write_text(json.dumps(check), encoding="utf-8")


def write_failure(pull: PullRequest, reason: str, output_dir: pathlib.Path) -> None:
    folder = output_dir / pull.folder
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "index.html").write_text(
        '<!DOCTYPE html>\n<html lang="en">\n<meta charset="utf-8">\n<meta name="robots" content="noindex">\n'
        f"<title>No preview of #{pull.number}</title>\n"
        f"<h1>#{pull.number} can't be previewed</h1>\n<p>{html.escape(reason)}</p>\n</html>\n",
        encoding="utf-8",
    )


def deploy(
    root: pathlib.Path,
    pulls: Sequence[PullRequest],
    output_dir: pathlib.Path,
    comments_dir: pathlib.Path,
    build_cache: pathlib.Path,
) -> None:
    started = time.time()
    manifest = published_manifest(root)
    build_site.build_site(manifest, output_dir, root / publish_release.COVERS_DIR, root)
    comments_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as temporary:
        published = pathlib.Path(temporary) / publish_release.MANIFEST_NAME
        release_manifest.save(manifest, published)
        try:
            fetch(root, pulls)
            fetched = True
        except publish_release.ReleaseError:
            fetched = False  # One of them may be gone. Below, that only stops its own preview.
        for pull in pulls:
            try:
                if not fetched:
                    fetch(root, (pull,))
                summary = build_preview(root, pull, published, output_dir, build_cache)
                write_check(pull, True, summary, comments_dir)
                if (output_dir / pull.folder / "changes.html").exists():
                    summary = f"[Review the changes]({pull.url}changes.html): {summary}"
                message = f"**[Preview the site]({pull.url})** · {summary}"
            except publish_release.ReleaseError as error:
                print(f"#{pull.number}: {error}", file=sys.stderr)
                write_failure(pull, str(error), output_dir)
                write_check(pull, False, str(error), comments_dir)
                message = f"This can't be previewed: {error}"
            comment = f"{COMMENT_MARKER}\n{message}\n\nBuilt from {pull.head} merged into `main`.\n"
            (comments_dir / f"{pull.number}.md").write_text(comment, encoding="utf-8")
    web_reader.remove_unused_images(output_dir)
    review_app.remove_unused(build_cache, started)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--pull-requests", type=pathlib.Path, required=True, help="JSON from `gh pr list`")
    parser.add_argument("--output-dir", type=pathlib.Path, required=True)
    parser.add_argument("--comments-dir", type=pathlib.Path, required=True)
    parser.add_argument(
        "--build-cache", type=pathlib.Path, default=build_site.BUILD_CACHE, help="where to keep the compiled review tool"
    )
    parser.add_argument("--root", type=pathlib.Path, default=build_site.REPO_ROOT, help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    pulls = load_pull_requests(args.pull_requests)
    deploy(args.root.resolve(), pulls, args.output_dir.resolve(), args.comments_dir, args.build_cache.resolve())
    return 0


if __name__ == "__main__":
    sys.exit(main())
