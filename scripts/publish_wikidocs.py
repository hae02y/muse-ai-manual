#!/usr/bin/env python3
"""Publish or resume the Muse manuscript through the authorized WikiDocs CLI."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import time
from urllib.parse import urlsplit


ROOT = Path(__file__).resolve().parents[1]
PAGES = sorted((ROOT / "pages").glob("[0-1][0-9].md"))
STATE = ROOT / "docs" / "PUBLISH_STATE.json"
IMAGE_BASE = "https://raw.githubusercontent.com/hae02y/muse-ai-manual/main/assets/"
TITLE = "처음 쓰는 뮤즈 AI: 개인 AI 에이전트 사용과 기술 이해"
SUMMARY = (
    "Meta Muse를 한국에서 처음 만나는 독자를 위한 비공식 안내서. "
    "첫 작업부터 연결·승인·보안 구조·실패 복구까지 공식 자료와 실습 예시로 설명합니다.\n\n"
    f"![처음 쓰는 뮤즈 AI 표지]({IMAGE_BASE}muse-book-cover.png)\n\n"
    "**함께 읽기:** [처음 쓰는 피클 AI](https://wikidocs.net/book/21970) · "
    "[처음 만나는 하네스](https://wikidocs.net/book/21451) · "
    "[시리즈 길잡이](https://github.com/hae02y/muse-ai-manual/blob/main/SERIES.md)\n\n"
    "[원고와 출처](https://github.com/hae02y/muse-ai-manual) · "
    "[독자 오픈채팅방](https://open.kakao.com/o/glN01iXi)"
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
    for attempt in range(4):
        result = subprocess.run([cli, "--json", *map(str, args)], text=True,
                                capture_output=True, timeout=120, check=False)
        if result.returncode == 0:
            return json.loads(result.stdout)
        error = result.stderr + result.stdout
        if attempt < 3 and re.search(r"429|rate limit|Too Many Requests|요청.{0,8}초과", error, re.I):
            time.sleep(4 * 2 ** attempt)
            continue
        raise RuntimeError(f"WikiDocs {args[:2]} failed: {error.strip()}")


def save(state):
    temporary = STATE.with_suffix(".tmp")
    temporary.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary.replace(STATE)


def render(path, state):
    content = path.read_text(encoding="utf-8")
    for name, page in state["pages"].items():
        content = content.replace(f"]({name})", f"](https://wikidocs.net/{page['id']})")
    for relative, url in state["pages"][path.name].get("images", {}).items():
        content = content.replace(f"]({relative})", f"]({url})")
    return content


def image_url(reply):
    for url in re.findall(r'https://[^\s"<>\\)]+', json.dumps(reply, ensure_ascii=False)):
        if urlsplit(url).hostname in {"wikidocs.net", "static.wikidocs.net"}:
            return url
    raise ValueError("WikiDocs upload did not return an image URL")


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
        print(f"Book: {state['book_id']}", flush=True)
    # Reserve all page IDs before resolving internal cross-references.
    for path in PAGES:
        if path.name in state["pages"]:
            continue
        heading = path.read_text(encoding="utf-8").splitlines()[0].removeprefix("# ").strip()
        page = call(args.cli, "pages", "create", "--book-id", state["book_id"],
                    "--subject", heading, "--content", heading, "--open-yn", "N")
        state["pages"][path.name] = {"id": identifier(page, "id", "page_id"), "images": {}}
        save(state)
        print(f"Reserved {path.name}: {state['pages'][path.name]['id']}", flush=True)
    for path in PAGES:
        old = state["pages"][path.name]
        page_id = old["id"]
        images = old.setdefault("images", {})
        for relative in re.findall(r"!\[[^\]\n]*\]\((\.\./assets/[^)]+)\)", path.read_text(encoding="utf-8")):
            if relative not in images:
                reply = call(args.cli, "pages", "upload-image", page_id, "--file", (path.parent / relative).resolve())
                images[relative] = image_url(reply)
                save(state)
                time.sleep(2.65)
        content = render(path, state)
        digest = hashlib.sha256(content.encode()).hexdigest()
        heading = content.splitlines()[0].removeprefix("# ").strip()
        if old.get("sha256") == digest:
            continue
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", suffix=".md") as temp:
            temp.write(content)
            temp.flush()
            call(args.cli, "pages", "update", page_id, "--subject", heading,
                 "--content-file", temp.name, "--open-yn", "Y")
        old["sha256"] = digest
        save(state)
        print(f"{path.name}: {page_id}", flush=True)
    live = call(args.cli, "books", "get", state["book_id"])
    live_pages = {int(item["id"]): item for item in live.get("pages", []) if isinstance(item, dict) and "id" in item}
    expected = {item["id"] for item in state["pages"].values()}
    if len(expected) != 20 or set(live_pages) != expected:
        raise RuntimeError("WikiDocs book tree does not contain all 20 published pages")
    for path in PAGES:
        item = live_pages[state["pages"][path.name]["id"]]
        if item.get("open_yn") != "Y" or item.get("content", "").strip() != render(path, state).strip():
            raise RuntimeError(f"Published content mismatch: {path.name}")
    state['desired_book_title'] = TITLE
    state['observed_book_title'] = live.get('subject')
    state['book_title_update_status'] = 'verified' if state['observed_book_title'] == TITLE else 'pending_authenticated_book_settings'
    save(state)
    if state['book_title_update_status'] != 'verified':
        print('Book title metadata requires the authenticated book settings editor.', flush=True)
    print(f"Verified https://wikidocs.net/book/{state['book_id']} ({len(expected)} pages)")


if __name__ == "__main__":
    main()
