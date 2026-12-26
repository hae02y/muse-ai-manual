#!/usr/bin/env python3
"""Check the editable Muse manuscript before either publication target is touched."""

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGES = ROOT / "pages"
EXPECTED = [PAGES / f"{i:02d}.md" for i in range(20)]
LINK = re.compile(r"!?\[[^]]*\]\(([^)]+)\)")
URL = re.compile(r"https?://[^\s)>]+")


def prose_chars(text: str) -> int:
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    text = re.sub(r"^\s*(?:#|>|\||[-*]|\d+\.)[^\n]*$", "", text, flags=re.M)
    text = re.sub(r"!?\[([^]]*)\]\([^)]+\)", r"\1", text)
    text = re.sub(r"https?://\S+", "", text)
    return len(re.sub(r"\s+", "", text))


def main() -> int:
    errors = []
    for path in EXPECTED:
        if not path.is_file():
            errors.append(f"missing page: {path.name}")
    if errors:
        print(json.dumps({"ok": False, "errors": errors}, ensure_ascii=False, indent=2))
        return 1
    files = [ROOT / "README.md", ROOT / "TOC.md", ROOT / "SERIES.md"] + EXPECTED
    stats = {"pages": len(EXPECTED), "prose_chars": {}, "image_pages": [], "source_urls": 0}
    for path in files:
        text = path.read_text()
        if path in EXPECTED:
            count = prose_chars(text)
            stats["prose_chars"][path.name] = count
            if count < (900 if path.name == "00.md" else 2400):
                errors.append(f"short explanatory prose: {path.name} {count}")
            if "![" in text:
                stats["image_pages"].append(path.name)
            if path.name != "00.md" and "2026-12-26" not in text and "2026년 12월 26일" not in text:
                errors.append(f"missing as-of date: {path.name}")
        stats["source_urls"] += len(URL.findall(text))
        for target in LINK.findall(text):
            if target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            local = (path.parent / target.split("#", 1)[0]).resolve()
            if not local.is_file():
                errors.append(f"broken local link: {path.relative_to(ROOT)} -> {target}")
    toc = (ROOT / "TOC.md").read_text()
    for i in range(20):
        if f"pages/{i:02d}.md" not in toc:
            errors.append(f"TOC missing page {i:02d}")
    if len(stats["image_pages"]) < 15:
        errors.append(f"image-bearing pages below 15: {len(stats['image_pages'])}")
    if stats["source_urls"] < 100:
        errors.append(f"too few source URLs: {stats['source_urls']}")
    print(json.dumps({"ok": not errors, "errors": errors, "stats": stats}, ensure_ascii=False, indent=2))
    return int(bool(errors))


if __name__ == "__main__":
    raise SystemExit(main())
