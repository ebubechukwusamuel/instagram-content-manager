"""
upload_to_drive.py - sync a rendered post package to Google Drive.

Idempotent: matches on filename, so re-running updates in place instead of
creating duplicates. Drives the `gws` CLI (Google Workspace).

    export DRIVE_PARENT_ID=1AbCdEf...        # the folder posts go into
    python upload_to_drive.py --post-dir posts/2026-10-20-my-topic
    python upload_to_drive.py --post-dir posts/2026-10-20-my-topic --folder "Carousel 13"
    python upload_to_drive.py --post-dir posts/... --dry-run

To find a folder ID, open it in Drive and copy the last path segment of the URL.

Requires: gws on PATH and authenticated. Nothing is published to Instagram from
here; delivery stops at Drive.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

FOLDER_MIME = "application/vnd.google-apps.folder"
DOC_NAMES = ("brief.md", "posting-checklist.md", "review.md", "notes.md")


class Gws:
    """Thin retrying wrapper around the gws CLI."""

    def __init__(self, retries: int = 3) -> None:
        self.retries = retries
        self.calls = 0

    def __call__(self, *args: str, cwd: Path | None = None) -> dict:
        cmd = ["gws", *args]
        last = ""
        for attempt in range(self.retries):
            self.calls += 1
            proc = subprocess.run(
                cmd, capture_output=True, text=True, encoding="utf-8", shell=True,
                cwd=str(cwd) if cwd else None,
            )
            if proc.returncode == 0:
                out = proc.stdout.strip()
                start = out.find("{")
                if start == -1:
                    return {}
                try:
                    return json.loads(out[start:])
                except json.JSONDecodeError:
                    return {}
            last = proc.stderr.strip() or proc.stdout.strip()
            if attempt < self.retries - 1:
                time.sleep(2 * (attempt + 1))
        raise RuntimeError(f"gws {' '.join(args[:3])} failed after {self.retries} tries: {last}")


def children(gws: Gws, parent_id: str) -> list[dict]:
    q = f"'{parent_id}' in parents and trashed = false"
    return gws("drive", "files", "list", "--params",
               json.dumps({"q": q, "pageSize": 200})).get("files", [])


def ensure_folder(gws: Gws, name: str, parent_id: str, dry: bool) -> str | None:
    if dry:
        print(f"  [dry-run] would ensure folder: {name}")
        return None
    for f in children(gws, parent_id):
        if f.get("name") == name and f.get("mimeType") == FOLDER_MIME:
            print(f"  folder exists: {name}")
            return f["id"]
    body = {"name": name, "mimeType": FOLDER_MIME, "parents": [parent_id]}
    folder_id = gws("drive", "files", "create", "--json", json.dumps(body)).get("id")
    print(f"  created folder: {name}")
    return folder_id


def push(gws: Gws, local: Path, parent_id: str, dry: bool) -> None:
    if dry:
        print(f"  [dry-run] would upload {local.name}")
        return
    for f in children(gws, parent_id):
        if f.get("name") == local.name:
            gws("drive", "files", "update",
                "--params", json.dumps({"fileId": f["id"]}),
                "--upload", local.name, cwd=local.parent)
            print(f"  updated  {local.name}")
            return
    body = {"name": local.name, "parents": [parent_id]}
    gws("drive", "files", "create", "--json", json.dumps(body),
        "--upload", local.name, cwd=local.parent)
    print(f"  uploaded {local.name}")


def collect(post: Path) -> list[Path]:
    files = [post / n for n in DOC_NAMES if (post / n).exists()]
    files += sorted(post.glob("*.pdf"))
    slides = post / "assets" / "slides"
    if slides.is_dir():
        files += sorted(slides.glob("*.png"))
    return [f for f in files if f.is_file()]


def main() -> None:
    ap = argparse.ArgumentParser(description="Sync a post package to Google Drive")
    ap.add_argument("--post-dir", required=True, help="path to the post package folder")
    ap.add_argument("--parent-id", default=os.environ.get("DRIVE_PARENT_ID", ""),
                    help="Drive folder ID (or set DRIVE_PARENT_ID)")
    ap.add_argument("--folder", default="", help="Drive subfolder name (defaults to post folder name)")
    ap.add_argument("--dry-run", action="store_true", help="list actions without calling the API")
    args = ap.parse_args()

    post = Path(args.post_dir).resolve()
    if not post.is_dir():
        sys.exit(f"not a directory: {post}")
    if not args.parent_id:
        sys.exit("missing --parent-id (or set DRIVE_PARENT_ID)")

    files = collect(post)
    if not files:
        sys.exit(f"nothing to upload in {post}. Render the slides first.")

    gws = Gws()
    folder = args.folder or post.name
    print(f"syncing {post.name} -> Drive folder '{folder}' ({len(files)} files)")

    folder_id = ensure_folder(gws, folder, args.parent_id, args.dry_run)
    if folder_id is None and not args.dry_run:
        sys.exit("could not resolve destination folder")

    for f in files:
        push(gws, f, folder_id or args.parent_id, args.dry_run)

    print(f"done. {gws.calls} gws call(s).")


if __name__ == "__main__":
    main()
