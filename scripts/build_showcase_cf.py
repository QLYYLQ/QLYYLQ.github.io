#!/usr/bin/env python3
"""Build a standalone, Cloudflare-Pages-ready export of the Omnifex showcase.

Reads `omnifex/showcase/` and `omnifex/glider-routing/` from this repository,
strips internal drafts and parent/dashboard links, bundles only files actually
needed by the showcase, adds `/showcase -> /` redirects, and verifies all local
HTML references and Cloudflare Pages limits.

Stdlib only so it runs identically on macOS, Linux, and GitHub Actions.
"""

from __future__ import annotations

import argparse
import os
import re
import shutil
import sys
import zipfile
from html.parser import HTMLParser
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
CF_MAX_FILE_BYTES = 25 * 1024 * 1024  # 25 MiB per-file limit
CF_MAX_FILES = 20_000
SKIP_NAMES = {".DS_Store", "__pycache__"}
SKIP_SUFFIXES = {".md", ".pyc", ".pyo"}


class LocalRefParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.refs: list[tuple[str, str, str]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        for k, v in attrs:
            if k in {"href", "src", "poster"} and v is not None:
                self.refs.append((tag, k, v.strip()))


def copy_clean_tree(src: Path, dst: Path) -> None:
    for root, dirs, files in os.walk(src):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_NAMES)
        rel = Path(root).relative_to(src)
        out_dir = dst / rel
        out_dir.mkdir(parents=True, exist_ok=True)
        out_dir.chmod(0o755)
        for name in sorted(files):
            if name in SKIP_NAMES or Path(name).suffix.lower() in SKIP_SUFFIXES:
                continue
            sp = Path(root) / name
            dp = out_dir / name
            shutil.copy2(sp, dp)
            dp.chmod(0o644)


def rewrite_showcase_html(name: str, text: str) -> str:
    # 1. Re-point bundled glider-routing dependency from sibling to local subdir.
    text = text.replace("../glider-routing/", "glider-routing/")

    # 2. On index.html, replace the left pager-prev ("../") with an empty grid slot
    #    so the right-aligned pager-next link keeps its alignment.
    if name == "index.html":
        text = re.sub(
            r'<a class="pager-prev" href="\.\./">.*?</a>',
            '<span class="pager-prev" aria-hidden="true"></span>',
            text,
            flags=re.DOTALL,
        )

    # 3. Remove standalone footer links to parent index and old 45-task cases archive.
    text = re.sub(
        r'^[ \t]*<a href="\.\./(?:cases/)?">[^<]*</a>[ \t]*\r?\n',
        "",
        text,
        flags=re.MULTILINE,
    )

    # 4. Remove inline sentence/links referencing the separate v3-factory dashboard.
    text = re.sub(
        r'复判记录见<a href="\.\./v3-factory-20261210/">[^<]*</a>[^。<]*。',
        "",
        text,
    )
    text = re.sub(
        r'(?:[　 ]| · )?<a\b[^>]*href="\.\./v3-factory-20261210/"[^>]*>[^<]*</a>',
        "",
        text,
    )

    # 5. Collapse any duplicate middle-dot left after removing a middle link.
    text = text.replace(" ·  · ", " · ")
    return text


def rewrite_glider_html(text: str) -> str:
    return text.replace(
        '<a href="../routing/">更多布线案例 ↗</a>',
        '<a href="../case-glider.html">返回案例 05 →</a>',
    )


def build_zip(out_dir: Path, zip_path: Path) -> None:
    if zip_path.exists():
        zip_path.unlink()
    zip_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for p in sorted(out_dir.rglob("*")):
            if p.is_file():
                zf.write(p, p.relative_to(out_dir).as_posix())


def verify_output(out_dir: Path) -> tuple[int, int, tuple[int, str], list[str]]:
    errors: list[str] = []
    file_count = 0
    total_bytes = 0
    largest = (0, "")

    for p in sorted(out_dir.rglob("*")):
        if not p.is_file():
            continue
        file_count += 1
        sz = p.stat().st_size
        total_bytes += sz
        rel = p.relative_to(out_dir).as_posix()
        if sz > largest[0]:
            largest = (sz, rel)
        if sz > CF_MAX_FILE_BYTES:
            errors.append(f"file exceeds 25 MiB Cloudflare Pages limit: {rel} ({sz} bytes)")

    if file_count > CF_MAX_FILES:
        errors.append(f"file count exceeds Cloudflare Pages limit: {file_count} > {CF_MAX_FILES}")

    out_resolved = out_dir.resolve()
    for html_path in sorted(out_dir.rglob("*.html")):
        parser = LocalRefParser()
        parser.feed(html_path.read_text(encoding="utf-8"))
        for _tag, attr, raw in parser.refs:
            if not raw or raw.startswith(("#", "http://", "https://", "mailto:", "data:", "javascript:", "tel:")):
                continue
            target_part = raw.split("#", 1)[0].split("?", 1)[0]
            if not target_part:
                continue
            if target_part.startswith("/"):
                errors.append(f"{html_path.relative_to(out_dir)}: unexpected root-absolute {attr}={raw!r}")
                continue
            resolved = (html_path.parent / target_part).resolve()
            if out_resolved not in (resolved, *resolved.parents):
                errors.append(f"{html_path.relative_to(out_dir)}: escapes output root: {attr}={raw!r}")
                continue
            if resolved.is_dir():
                if not (resolved / "index.html").is_file():
                    errors.append(f"{html_path.relative_to(out_dir)}: missing index.html for {attr}={raw!r}")
            elif not resolved.is_file():
                errors.append(f"{html_path.relative_to(out_dir)}: missing target {attr}={raw!r}")

    return file_count, total_bytes, largest, errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--omnifex-dir",
        type=Path,
        default=REPO_ROOT / "omnifex",
        help="Path to the `omnifex/` directory containing `showcase/` and `glider-routing/`.",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=REPO_ROOT / "_cf_dist",
        help="Output directory for the standalone Cloudflare Pages bundle.",
    )
    parser.add_argument(
        "--zip",
        dest="zip_path",
        type=Path,
        default=None,
        help="Optional zip output path (with index.html at archive root for CF Direct Upload).",
    )
    args = parser.parse_args()

    showcase_src = args.omnifex_dir / "showcase"
    glider_src = args.omnifex_dir / "glider-routing"
    if not (showcase_src / "index.html").is_file():
        print(f"error: missing {showcase_src / 'index.html'}", file=sys.stderr)
        return 2
    if not (glider_src / "maps.js").is_file():
        print(f"error: missing {glider_src / 'maps.js'}", file=sys.stderr)
        return 2

    out_dir: Path = args.out
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    out_dir.chmod(0o755)

    # 1. Copy and rewrite public showcase HTML files (skip _template.html, _kitchen-sink.html).
    html_files = sorted(p for p in showcase_src.glob("*.html") if not p.name.startswith("_"))
    referenced_render: set[str] = set()
    for sp in html_files:
        rewritten = rewrite_showcase_html(sp.name, sp.read_text(encoding="utf-8"))
        dp = out_dir / sp.name
        dp.write_text(rewritten, encoding="utf-8")
        dp.chmod(0o644)

        ref_parser = LocalRefParser()
        ref_parser.feed(rewritten)
        for _tag, _attr, raw in ref_parser.refs:
            clean = raw.split("#", 1)[0].split("?", 1)[0]
            if clean.startswith("render/"):
                referenced_render.add(clean)

    # 2. Copy showcase assets (excluding markdown notes and hidden/cache files).
    copy_clean_tree(showcase_src / "assets", out_dir / "assets")
    glider_json = out_dir / "assets" / "case-glider.json"
    if glider_json.is_file():
        glider_json.write_text(
            glider_json.read_text(encoding="utf-8").replace(
                "../../glider-routing/evidence.json",
                "../glider-routing/evidence.json",
            ),
            encoding="utf-8",
        )
        glider_json.chmod(0o644)

    # 3. Copy only the render/ files actually linked by HTML (e.g. sankey.svg and linked scripts).
    for rel_str in sorted(referenced_render):
        sp = showcase_src / rel_str
        if not sp.is_file():
            print(f"error: HTML references missing file {rel_str}", file=sys.stderr)
            return 1
        dp = out_dir / rel_str
        dp.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(sp, dp)
        dp.chmod(0o644)

    # 4. Bundle glider-routing (required by case-glider.html maps.js / evidence.json).
    copy_clean_tree(glider_src, out_dir / "glider-routing")
    glider_index = out_dir / "glider-routing" / "index.html"
    glider_index.write_text(rewrite_glider_html(glider_index.read_text(encoding="utf-8")), encoding="utf-8")
    glider_index.chmod(0o644)

    # 5. Add Cloudflare Pages redirect so legacy /showcase visits land on /.
    redirects = out_dir / "_redirects"
    redirects.write_text("/showcase / 301\n/showcase/ / 301\n/showcase/* /:splat 301\n", encoding="utf-8")
    redirects.chmod(0o644)

    # 6. Verify output integrity and Cloudflare Pages limits.
    file_count, total_bytes, (max_bytes, max_rel), errors = verify_output(out_dir)
    if errors:
        for err in errors:
            print(f"error: {err}", file=sys.stderr)
        return 1

    if args.zip_path is not None:
        build_zip(out_dir, args.zip_path)
        zip_mb = args.zip_path.stat().st_size / (1024 * 1024)
        print(f"zip: {args.zip_path} ({zip_mb:.2f} MiB)")

    print(
        f"ok: {out_dir} | html={len(html_files)} (+glider-routing/index.html) "
        f"| render_refs={len(referenced_render)} | files={file_count} "
        f"| total={total_bytes / (1024 * 1024):.2f} MiB "
        f"| largest={max_rel} ({max_bytes / (1024 * 1024):.2f} MiB)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
