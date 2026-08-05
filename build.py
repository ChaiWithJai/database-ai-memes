#!/usr/bin/env python3
"""Download locked formats and render every community meme through Memegen.link."""

from __future__ import annotations

import argparse
import json
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import quote, urlparse
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parent
API = "https://api.memegen.link"
RAW_BASE = "https://raw.githubusercontent.com/ChaiWithJai/database-ai-memes/main/formats"
USER_AGENT = "database-ai-memes/2.0"
COMMUNITIES = ("postgres", "inference-engineering", "ai-labs")


def fetch(url: str) -> bytes:
    for attempt in range(8):
        request = Request(url, headers={"User-Agent": USER_AGENT})
        try:
            with urlopen(request, timeout=60) as response:
                if response.status != 200:
                    raise RuntimeError(f"HTTP {response.status}: {url}")
                return response.read()
        except HTTPError as error:
            if error.code not in {429, 500, 502, 503, 504} or attempt == 7:
                raise
            retry_after = error.headers.get("Retry-After")
            delay = int(retry_after) if retry_after and retry_after.isdigit() else min(30, 2 ** attempt)
            time.sleep(delay)
    raise RuntimeError(f"Unable to fetch: {url}")


def image_extension(url: str) -> str:
    suffix = Path(urlparse(url).path).suffix.lower()
    return suffix if suffix in {".jpg", ".jpeg", ".png", ".webp"} else ".jpg"


def validate_image(data: bytes, url: str) -> None:
    signatures = (b"\x89PNG", b"\xff\xd8\xff", b"RIFF")
    if not data.startswith(signatures):
        raise RuntimeError(f"Unexpected image response: {url}")


def write_download(url: str, destination: Path) -> None:
    data = fetch(url)
    validate_image(data, url)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(data)


def custom_render_url(background: str, captions: list[str]) -> str:
    encoded = "/".join(quote(caption, safe="") for caption in captions)
    return f"{API}/images/custom/{encoded}.png?background={quote(background, safe='')}"


def format_path(format_entry: dict) -> Path:
    return ROOT / "formats" / f"{format_entry['id']}{image_extension(format_entry['image_url'])}"


def raw_background(format_entry: dict) -> str:
    return f"{RAW_BASE}/{format_path(format_entry).name}"


def render_one(format_entry: dict, community: str) -> Path:
    captions = format_entry["captions"][community]
    output = ROOT / community / f"{format_entry['id']}.png"
    source_host = urlparse(format_entry["image_url"]).hostname or ""
    background = format_entry["image_url"] if source_host == "i.imgflip.com" else raw_background(format_entry)
    source_url = custom_render_url(background, captions)
    try:
        write_download(source_url, output)
    except HTTPError as error:
        if error.code not in {403, 422}:
            raise
        write_download(custom_render_url(raw_background(format_entry), captions), output)
    return output


def validate_catalog(formats: list[dict]) -> None:
    ids = [entry["id"] for entry in formats]
    if len(ids) != 44 or len(set(ids)) != 44:
        raise RuntimeError("formats.json must contain exactly 44 unique formats")
    for entry in formats:
        if set(entry["captions"]) != set(COMMUNITIES):
            raise RuntimeError(f"Missing community captions: {entry['id']}")
        if any(len(entry["captions"][community]) != 2 for community in COMMUNITIES):
            raise RuntimeError(f"Each meme needs two captions: {entry['id']}")


def write_sources(formats: list[dict]) -> None:
    sources = [
        {
            "id": entry["id"],
            "name": entry["name"],
            "source_page": entry["source_page"],
            "image_url": entry["image_url"],
            "local_file": f"formats/{format_path(entry).name}",
            "render_api": API,
        }
        for entry in formats
    ]
    (ROOT / "formats" / "sources.json").write_text(
        json.dumps(sources, indent=2) + "\n"
    )


def write_catalog(formats: list[dict]) -> None:
    lines = [
        "# Format catalog",
        "",
        f"{len(formats)} locked formats. Each one has a Postgres, inference-engineering, and AI-lab meme.",
        "",
        "| Format | Source | Blank |",
        "|---|---|---|",
    ]
    for entry in formats:
        local = f"formats/{format_path(entry).name}"
        lines.append(
            f"| {entry['name']} | [source]({entry['source_page']}) | [image]({local}) |"
        )
    (ROOT / "CATALOG.md").write_text("\n".join(lines) + "\n")


def clean_outputs() -> None:
    for community in COMMUNITIES:
        output_dir = ROOT / community
        output_dir.mkdir(exist_ok=True)
        for old_image in output_dir.glob("*.png"):
            old_image.unlink()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--formats-only",
        action="store_true",
        help="Download and lock blank formats without rendering memes",
    )
    args = parser.parse_args()

    formats = json.loads((ROOT / "formats.json").read_text())
    validate_catalog(formats)
    formats_dir = ROOT / "formats"
    formats_dir.mkdir(exist_ok=True)

    expected = {format_path(entry).name for entry in formats}
    for old_format in formats_dir.iterdir():
        if old_format.is_file() and old_format.name != "sources.json" and old_format.name not in expected:
            old_format.unlink()

    with ThreadPoolExecutor(max_workers=6) as pool:
        futures = {
            pool.submit(write_download, entry["image_url"], format_path(entry)): entry
            for entry in formats
        }
        for future in as_completed(futures):
            future.result()

    write_sources(formats)
    write_catalog(formats)
    print(f"Locked {len(formats)} sourced formats.")

    if args.formats_only:
        return

    clean_outputs()
    for entry in formats:
        for community in COMMUNITIES:
            print(render_one(entry, community).relative_to(ROOT), flush=True)

    print(f"Built {len(formats) * len(COMMUNITIES)} memes from {len(formats)} formats.")


if __name__ == "__main__":
    main()
