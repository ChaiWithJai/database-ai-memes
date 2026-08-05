#!/usr/bin/env python3
"""Source meme formats and render all community memes through Memegen.link."""

from __future__ import annotations

import json
from pathlib import Path
from urllib.parse import quote
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parent
API = "https://api.memegen.link"
USER_AGENT = "community-meme-repo/1.0"


def fetch(url: str) -> bytes:
    request = Request(url, headers={"User-Agent": USER_AGENT})
    with urlopen(request, timeout=45) as response:
        if response.status != 200:
            raise RuntimeError(f"HTTP {response.status}: {url}")
        return response.read()


def write_download(url: str, destination: Path) -> None:
    data = fetch(url)
    if not data.startswith(b"\x89PNG") and not data.startswith(b"\xff\xd8\xff"):
        raise RuntimeError(f"Unexpected image response: {url}")
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(data)


def render_url(template: str, captions: list[str]) -> str:
    encoded = "/".join(quote(caption, safe="") for caption in captions)
    return f"{API}/images/{template}/{encoded}.png"


def main() -> None:
    memes = json.loads((ROOT / "memes.json").read_text())
    catalog = json.loads(fetch(f"{API}/templates/").decode())
    templates = {entry["id"]: entry for entry in catalog}
    required = sorted({meme["template"] for meme in memes})

    missing = [template for template in required if template not in templates]
    if missing:
        raise RuntimeError(f"API templates not found: {', '.join(missing)}")

    communities = sorted({meme["community"] for meme in memes})
    for community in communities:
        output_dir = ROOT / community
        output_dir.mkdir(exist_ok=True)
        for old_image in output_dir.glob("*.png"):
            old_image.unlink()

    formats_dir = ROOT / "formats"
    formats_dir.mkdir(exist_ok=True)
    for old_format in formats_dir.glob("*.jpg"):
        old_format.unlink()

    sources = []
    for template in required:
        entry = templates[template]
        blank_url = entry["blank"]
        write_download(blank_url, formats_dir / f"{template}.jpg")
        sources.append({
            "id": template,
            "name": entry["name"],
            "api": f"{API}/templates/{template}",
            "blank": blank_url,
        })

    for meme in memes:
        url = render_url(meme["template"], meme["captions"])
        output = ROOT / meme["community"] / f"{meme['slug']}.png"
        write_download(url, output)
        print(output.relative_to(ROOT))

    (formats_dir / "sources.json").write_text(
        json.dumps(sources, indent=2) + "\n"
    )

    print(f"Built {len(memes)} memes from {len(required)} API templates.")


if __name__ == "__main__":
    main()
