"""Validate local Markdown links without network access."""

from __future__ import annotations

import re
from pathlib import Path
from urllib.parse import unquote


ROOT = Path(__file__).resolve().parents[1]
MARKDOWN_LINK = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")


def local_target(source: Path, raw_target: str) -> Path | None:
    target = raw_target.strip().split(maxsplit=1)[0].strip("<>")
    if not target or target.startswith(("#", "http://", "https://", "mailto:")):
        return None
    path_text = unquote(target.split("#", 1)[0])
    if not path_text:
        return None
    return (source.parent / path_text).resolve()


def main() -> int:
    failures: list[str] = []
    markdown_files = sorted(ROOT.glob("*.md")) + sorted((ROOT / "docs").glob("*.md"))
    for source in markdown_files:
        content = source.read_text(encoding="utf-8")
        for match in MARKDOWN_LINK.finditer(content):
            target = local_target(source, match.group(1))
            if target is not None and not target.exists():
                failures.append(f"{source.relative_to(ROOT)} -> {match.group(1)}")

    if failures:
        print("Broken local documentation links:")
        for failure in failures:
            print(f"- {failure}")
        return 1

    print(f"Checked {len(markdown_files)} Markdown files; local links are valid.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
