"""Part 2a — Chunking.

Two strategies so you can *measure* the difference in the benchmark:

  fixed    - sliding window of N characters (the naive baseline, provided)
  heading  - one chunk per markdown section, prefixed with a breadcrumb
             "Page title > H2 > H3" so a chunk still makes sense out of context (you write it)

Every chunk is a dict:
    {"id": "graph-nexus-features-pdf-export#3", "slug": ..., "title": ..., "section": ...,
     "breadcrumb": "PDF Export > Dependencies", "text": "PDF Export > Dependencies\n\nNone. ..."}
"""
from __future__ import annotations

import re

from .crawl import load_pages

_HEADING = re.compile(r"^(#{1,6})\s+(.*)$")
_FENCE = re.compile(r"^```")


def fixed_chunks(page: dict, size: int = 1200, overlap: int = 200) -> list[dict]:
    """Naive baseline: cut the page body every `size` characters with `overlap`."""
    body = page["markdown"]
    out, start, i = [], 0, 0
    while start < len(body):
        text = body[start:start + size]
        out.append(_chunk(page, i, page["title"], text))
        i += 1
        start += size - overlap
    return out


def heading_chunks(page: dict, max_chars: int = 2000) -> list[dict]:
    """One chunk per section, text prefixed with its breadcrumb."""
    in_code = False
    path: list[tuple[int, str]] = []
    buf: list[str] = []
    chunks: list[dict] = []

    def flush() -> None:
        body = "\n".join(buf).strip()
        if not body:
            return

        breadcrumb = " > ".join([page["title"]] + [t for _, t in path])

        if len(body) <= max_chars:
            pieces = [body]
        else:
            pieces = []
            cur: list[str] = []
            cur_len = 0
            for para in body.split("\n\n"):
                # Tính độ dài nếu nối thêm đoạn văn này (cộng 2 ký tự cho "\n\n" nếu cur đã có phần tử)
                added_len = len(para) + (2 if cur else 0)
                if cur and cur_len + added_len > max_chars:
                    pieces.append("\n\n".join(cur))
                    cur = [para]
                    cur_len = len(para)
                else:
                    cur.append(para)
                    cur_len += added_len
            if cur:
                pieces.append("\n\n".join(cur))

        for piece in pieces:
            chunks.append(_chunk(page, len(chunks), breadcrumb, f"{breadcrumb}\n\n{piece}"))

    for line in page["markdown"].splitlines():
        if _FENCE.match(line):
            in_code = not in_code
            buf.append(line)
            continue

        if not in_code:
            m = _HEADING.match(line)
            if m:
                flush()
                buf = []
                level = len(m.group(1))
                heading = m.group(2).strip()
                if level >= 2:
                    while path and path[-1][0] >= level:
                        path.pop()
                    path.append((level, heading))
                continue

        buf.append(line)

    flush()
    return chunks


def _chunk(page: dict, i: int, breadcrumb: str, text: str) -> dict:
    return {"id": f"{page['slug']}#{i}", "slug": page["slug"], "title": page["title"],
            "section": page.get("section", ""), "breadcrumb": breadcrumb, "text": text}


def build_chunks(strategy: str = "heading", pages: list[dict] | None = None) -> list[dict]:
    pages = pages if pages is not None else load_pages()
    fn = heading_chunks if strategy == "heading" else fixed_chunks
    return [c for p in pages for c in fn(p)]


if __name__ == "__main__":
    for strategy in ("fixed", "heading"):
        chunks = build_chunks(strategy)
        sizes = sorted(len(c["text"]) for c in chunks)
        print(f"{strategy:8s} {len(chunks):5d} chunks, median {sizes[len(sizes) // 2]} chars, max {sizes[-1]}")
    sample = [c for c in build_chunks("heading") if c["slug"].endswith("pdf-export")][:3]
    for c in sample:
        print("\n---", c["id"], "|", c["breadcrumb"], "\n", c["text"][:300])
