#!/usr/bin/env python
"""Restore the raw SPTrans GTFS feeds from the GitHub release `dados-gtfs-v1`.

The 123 monthly feeds (`google_transit_201501.zip` ... `google_transit_202503.zip`,
1.5 GB) are deliberately kept out of git. They live as release assets; this script
downloads them into `dados/bruto/gtfs/` and checks every SHA-256 against
`tools/gtfs_manifest_sha256.txt`.

Standard library only. Downloads are unauthenticated (public release); pass
`--token` or set `GITHUB_TOKEN` only to lift the 60 requests/hour API limit.

    python tools/fetch_gtfs.py                 # fill dados/bruto/gtfs, skip intact files
    python tools/fetch_gtfs.py --dry-run       # print what would be downloaded
    python tools/fetch_gtfs.py --out /tmp/gtfs # restore somewhere else
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

OWNER = "fran-dea"
REPO = "public-transport-sptrans"
TAG = "dados-gtfs-v1"
MANIFEST_ASSET = "gtfs_manifest_sha256.txt"
HERE = Path(__file__).resolve().parent
DEFAULT_MANIFEST = HERE / MANIFEST_ASSET
DEFAULT_OUT = HERE.parent / "dados" / "bruto" / "gtfs"
CHUNK = 1 << 20


def api_json(path: str, token: str | None) -> object:
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "Cache-Control": "no-cache",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(f"https://api.github.com{path}", headers=headers)
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.load(resp)


def release_assets(token: str | None) -> dict[str, dict]:
    """Map asset name -> asset dict (name, browser_download_url, size).

    Unauthenticated API responses come from a shared edge cache, which can lag behind
    recent uploads and truncate the first page, so every request carries a nonce and
    paging runs until an empty page.
    """
    release = api_json(f"/repos/{OWNER}/{REPO}/releases/tags/{TAG}?nonce={time.time_ns()}", token)
    release_id = release["id"]
    assets: dict[str, dict] = {}
    page = 1
    while True:
        items = api_json(
            f"/repos/{OWNER}/{REPO}/releases/{release_id}/assets"
            f"?per_page=100&page={page}&nonce={time.time_ns()}",
            token,
        )
        if not items:
            return assets
        for item in items:
            assets[item["name"]] = item
        page += 1


def read_manifest(path: Path, token: str | None, assets: dict[str, dict]) -> dict[str, str]:
    if not path.exists() and MANIFEST_ASSET in assets:
        url = assets[MANIFEST_ASSET]["browser_download_url"]
        with urllib.request.urlopen(url, timeout=60) as resp:
            path.write_bytes(resp.read())
    sums: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        digest, _, name = line.partition("  ")
        sums[name.strip()] = digest
    return sums


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for block in iter(lambda: fh.read(CHUNK), b""):
            h.update(block)
    return h.hexdigest()


def download(url: str, dest: Path) -> None:
    part = dest.with_suffix(dest.suffix + ".part")
    with urllib.request.urlopen(url, timeout=120) as resp, part.open("wb") as fh:
        total = int(resp.headers.get("Content-Length") or 0)
        done = 0
        for block in iter(lambda: resp.read(CHUNK), b""):
            fh.write(block)
            done += len(block)
            if total:
                print(f"\r  {dest.name} {done * 100 // total:3d}%", end="", flush=True)
    print("\r" + " " * 40, end="\r")
    os.replace(part, dest)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT, help=f"target directory (default: {DEFAULT_OUT})")
    parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST, help="SHA-256 manifest")
    parser.add_argument("--token", default=os.environ.get("GITHUB_TOKEN"), help="GitHub token (optional)")
    parser.add_argument("--jobs", type=int, default=4, help="parallel downloads (default: 4)")
    parser.add_argument("--dry-run", action="store_true", help="only report what is missing")
    args = parser.parse_args()

    assets = release_assets(args.token)
    if not assets:
        print(f"error: release {TAG} has no assets", file=sys.stderr)
        return 1
    sums = read_manifest(args.manifest, args.token, assets)
    if not sums:
        print(f"error: manifest {args.manifest} is empty", file=sys.stderr)
        return 1

    args.out.mkdir(parents=True, exist_ok=True)
    todo = []
    present = 0
    absent = []
    for name, want in sorted(sums.items()):
        target = args.out / name
        if target.exists() and sha256(target) == want:
            present += 1
            continue
        if name not in assets:
            absent.append(name)
            continue
        todo.append((assets[name]["browser_download_url"], target))

    for name in absent:
        print(f"warning: {name} missing from release {TAG}", file=sys.stderr)
    print(
        f"{len(sums)} feeds in manifest, {present} already present, {len(todo)} to fetch"
        + (f", {len(absent)} missing from release" if absent else "")
    )
    if args.dry_run or not todo:
        for url, target in todo:
            print(f"would fetch {target.name}")
        return 0

    failures: list[str] = []

    def worker(item: tuple[str, Path]) -> None:
        url, target = item
        try:
            for attempt in range(3):
                try:
                    download(url, target)
                    break
                except (urllib.error.URLError, TimeoutError) as exc:
                    if attempt == 2:
                        raise
                    print(f"retry {target.name}: {exc}", file=sys.stderr)
        except Exception as exc:  # noqa: BLE001 - report and keep going
            failures.append(f"{target.name}: {exc}")
            return
        got = sha256(target)
        if got != sums[target.name]:
            failures.append(f"{target.name}: sha256 {got} != {sums[target.name]}")
        print(f"ok {target.name}")

    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        list(pool.map(worker, todo))

    if failures:
        print(f"\n{len(failures)} failure(s):", file=sys.stderr)
        for line in failures:
            print(f"  {line}", file=sys.stderr)
        return 1
    print(f"\nall {len(sums)} feeds verified in {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
