"""Audit Markdown/HTML trees for missing, unused, and oversized assets."""

from __future__ import annotations

import re
from pathlib import Path
from urllib.parse import unquote, urlparse

MD_IMAGE_RE = re.compile(r"!\[[^\]]*\]\(([^)\s]+)[^)]*\)")
MD_LINK_RE = re.compile(r"(?<!!)\[[^\]]*\]\(([^)\s]+)[^)]*\)")
HTML_SRC_RE = re.compile(r'(?:src|href)\s*=\s*"([^"]+)"', re.I)
ASSET_SUFFIXES = {
    ".png",
    ".jpg",
    ".jpeg",
    ".gif",
    ".svg",
    ".webp",
    ".ico",
    ".pdf",
    ".mp4",
    ".mp3",
    ".wav",
    ".woff",
    ".woff2",
    ".ttf",
}


def _is_external(ref):
    parsed = urlparse(ref)
    return bool(parsed.scheme or parsed.netloc)


def extract_references(text):
    refs = []
    refs += MD_IMAGE_RE.findall(str(text))
    refs += MD_LINK_RE.findall(str(text))
    refs += HTML_SRC_RE.findall(str(text))
    cleaned = []
    for ref in refs:
        ref = ref.strip().strip("<>")
        if ref and not ref.startswith("#"):
            cleaned.append(ref)
    return cleaned


def audit_tree(root, max_asset_mb=10):
    base = Path(root)
    referenced = set()
    missing = []
    references_count = 0
    for doc_path in sorted(base.rglob("*")):
        if doc_path.suffix.lower() not in {".md", ".html", ".htm"} or not doc_path.is_file():
            continue
        text = doc_path.read_text(encoding="utf-8", errors="ignore")
        for ref in extract_references(text):
            if _is_external(ref):
                continue
            local = ref.split("#", 1)[0].split("?", 1)[0]
            if not local:
                continue
            references_count += 1
            target = (doc_path.parent / unquote(local)).resolve()
            try:
                rel = str(target.relative_to(base.resolve()))
            except ValueError:
                rel = str(target)
            referenced.add(rel)
            if not target.exists():
                missing.append(
                    {"from": str(doc_path.relative_to(base)), "reference": ref, "resolved": rel}
                )
    assets = []
    oversized = []
    for path in sorted(base.rglob("*")):
        if path.is_file() and path.suffix.lower() in ASSET_SUFFIXES:
            rel = str(path.relative_to(base))
            size_mb = path.stat().st_size / (1024 * 1024)
            assets.append(
                {"path": rel, "size_mb": round(size_mb, 4), "referenced": rel in referenced}
            )
            if size_mb > max_asset_mb:
                oversized.append({"path": rel, "size_mb": round(size_mb, 4)})
    unused = [a["path"] for a in assets if not a["referenced"]]
    return {
        "missing": missing,
        "unused": unused,
        "oversized": oversized,
        "references": references_count,
        "assets": len(assets),
        "ok": not missing,
    }
