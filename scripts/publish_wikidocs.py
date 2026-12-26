#!/usr/bin/env python3
"""Publish or resume the Muse manuscript through the authorized WikiDocs CLI."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile


ROOT = Path(__file__).resolve().parents[1]
PAGES = sorted((ROOT / "pages").glob("[0-1][0-9].md"))
STATE = ROOT / "docs" / "PUBLISH_STATE.json"
IMAGE_BASE = "https://raw.githubusercontent.com/hae02y/muse-ai-manual/main/assets/"
TITLE = "처음 만나는 Muse: 개인 AI 에이전트 사용과 기술 이해"
SUMMARY = (
    "Meta Muse를 한국에서 처음 만나는 독자를 위한 비공식 안내서. "
    "첫 작업부터 연결·승인·보안 구조·실패 복구까지 공식 자료와 실습 예시로 설명합니다."
)


def identifier(value, *keys):
    if isinstance(value, dict):
        for key in keys:
            if value.get(key) is not None:
                return int(value[key])
        for item in value.values():
            try:
                return identifier(item, *keys)
            except (ValueError, TypeError, KeyError):
                pass
    raise KeyError(f"ID missing from WikiDocs response: {keys}")


def call(cli, *args):
    result = subprocess.run([cli, "--json", *map(str, args)], text=True,
                            capture_output=True, timeout=120, check=False)
    if result.returncode:
        raise RuntimeError(f"WikiDocs {args[:2]} failed: {result.stderr.strip()}")
    return json.loads(result.stdout)


def save(state):
    temporary = STATE.with_suffix(".tmp")
    temporary.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary.replace(STATE)


def render(path):
    content = path.read_text(encoding="utf-8")
    return content.replace("../assets/", IMAGE_BASE)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cli", default=os.environ.get("WIKIDOCS_CLI") or shutil.which("wikidocs"))
    parser.add_argument("--plan", action="store_true", help="show the pages without publishing")
    args = parser.parse_args()
    if len(PAGES) != 20:
        raise RuntimeError(f"expected 20 manuscript pages, found {len(PAGES)}")
    if args.plan:
        print(json.dumps({"title": TITLE, "pages": [p.name for p in PAGES]}, ensure_ascii=False))
        return
    if not args.cli:
        raise RuntimeError("Set WIKIDOCS_CLI to the installed CLI path")
    state = json.loads(STATE.read_text(encoding="utf-8")) if STATE.exists() else {"pages": {}}
    if "book_id" not in state:
        book = call(args.cli, "books", "create", "--subject", TITLE,
                    "--summary", SUMMARY, "--open-yn", "Y", "--book-type", "B")
        state["book_id"] = identifier(book, "id", "book_id")
        save(state)
    for path in PAGES:
        content = render(path)
        digest = hashlib.sha256(content.encode()).hexdigest()
        heading = content.splitlines()[0].removeprefix("# ").strip()
        old = state["pages"].get(path.name)
        if old and old["sha256"] == digest:
            continue
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", suffix=".md") as temp:
            temp.write(content)
            temp.flush()
            if old:
                page_id = old["id"]
                call(args.cli, "pages", "update", page_id, "--subject", heading,
                     "--content-file", temp.name, "--open-yn", "Y")
            else:
                page = call(args.cli, "pages", "create", "--book-id", state["book_id"],
                            "--subject", heading, "--content-file", temp.name, "--open-yn", "Y")
                page_id = identifier(page, "id", "page_id")
        state["pages"][path.name] = {"id": page_id, "sha256": digest}
        save(state)
        print(f"{path.name}: {page_id}", flush=True)
    live = call(args.cli, "books", "get", state["book_id"])
    live_ids = {int(item["id"]) for item in live.get("pages", []) if isinstance(item, dict) and "id" in item}
    expected = {item["id"] for item in state["pages"].values()}
    if len(expected) != 20 or not expected.issubset(live_ids):
        raise RuntimeError("WikiDocs book tree does not contain all 20 published pages")
    print(f"Verified https://wikidocs.net/book/{state['book_id']} ({len(expected)} pages)")


if __name__ == "__main__":
    main()
