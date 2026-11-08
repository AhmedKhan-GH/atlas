"""Rewriting a note's Markdown for where it ends up: links, figure paths and heading levels."""

from __future__ import annotations

import re

from .notes import NOTE_LINK

FIGURE = re.compile(r"\]\(/figures/")
FENCE = re.compile(r"^(```|~~~)")


def figures_relative_to(body: str, prefix: str) -> str:
    """Notes refer to figures as /figures/out/name; a generated file one folder down needs ../figures/."""
    return FIGURE.sub(f"]({prefix}figures/", body)


def links_to_anchors(body: str) -> str:
    """In a tome every note is a section, so [text](id.qmd) becomes [text](#id)."""
    return NOTE_LINK.sub(lambda m: f"](#{m.group(1)})", body)


def shift_headings(body: str, by: int) -> str:
    """Push headings down `by` levels, leaving code blocks alone."""
    out, in_code = [], False
    for line in body.splitlines():
        if FENCE.match(line):
            in_code = not in_code
        elif not in_code and re.match(r"^#{1,6} ", line):
            line = "#" * by + line
        out.append(line)
    return "\n".join(out) + ("\n" if body.endswith("\n") else "")
