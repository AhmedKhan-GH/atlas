"""Rewriting a note's Markdown for where it ends up: links, figure paths and heading levels."""

from __future__ import annotations

import re

from .notes import NOTE_LINK

FIGURE = re.compile(r"\]\(/figures/")
FENCE = re.compile(r"^(```|~~~)")


def label_display_equations(body: str, note_id: str) -> str:
    """Give every display equation a stable id, preserving explicit labels and code blocks."""
    out, in_code, in_math, count = [], False, False, 0
    for line in body.splitlines():
        if FENCE.match(line):
            in_code = not in_code
        elif not in_code and re.match(r"^\s*\$\$", line):
            if not in_math:
                in_math = True
            else:
                count += 1
                if not re.search(r"\{#eq-[^}]+\}", line):
                    line = line.rstrip() + f" {{#eq-display-{note_id}-{count}}}"
                in_math = False
        out.append(line)
    return "\n".join(out) + ("\n" if body.endswith("\n") else "")


def keep_contents_together(body: str) -> str:
    """Keep an opening contents heading and its links on one print page."""
    return body.replace(
        "::: {.atlas-section-contents}",
        "\\Needspace{12\\baselineskip}\n\n::: {.atlas-section-contents}",
        1,
    )


def style_vocabulary(body: str) -> str:
    """Give a chapter vocabulary table spaced rows and dotted leaders in the tome."""
    marker = "| Term | Formal definition |"
    if marker not in body:
        return body
    start = body.index(marker)
    caption_start = body.index("\n: ", start)
    table_end = body.rfind("\n\n", start, caption_start)
    caption_end = body.index("\n", caption_start + 1)
    caption = body[caption_start + 3:caption_end]
    label = re.search(r"\{(#[^}]+)\}", caption)
    if not label:
        return body
    caption_text = caption[:caption.index(" {#")].strip()
    rows = []
    for line in body[start:table_end].splitlines()[2:]:
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) == 2:
            rows.append(" & ".join(re.sub(r"\*\*([^*]+)\*\*", r"\\textbf{\1}", cell) for cell in cells) + r" \\")
    table = "\n".join([
        r"\begingroup",
        r"\renewcommand{\arraystretch}{1.2}",
        r"\begin{longtable}{@{}>{\raggedright\arraybackslash}p{0.27\textwidth}@{\hbox to 0.08\textwidth{\dotfill}}>{\raggedright\arraybackslash}p{0.62\textwidth}@{}}",
        f"\\caption{{{caption_text}}}\\label{{{label.group(1).lstrip('#')}}}\\\\",
        r"\toprule",
        r"\textbf{Term} & \textbf{Formal definition} \\",
        r"\midrule",
        *rows,
        r"\bottomrule",
        r"\end{longtable}",
        r"\endgroup",
    ])
    return body[:start] + table + body[caption_end:]


def figures_relative_to(body: str, prefix: str) -> str:
    """Notes refer to figures as /figures/out/name; a generated file one folder down needs ../figures/."""
    return FIGURE.sub(f"]({prefix}figures/", body)


def links_to_anchors(body: str) -> str:
    """In a tome every note is a section, so [text](id.qmd) becomes [text](#sec-id)."""
    return NOTE_LINK.sub(lambda m: f"](#sec-{m.group(1)})", body)


FULL_LINK = re.compile(r"\[([^\]]+)\]\(([a-z0-9][a-z0-9-]*)\.qmd(#[^)\s]*)?\)")


def links_to_refs(body: str, titles: dict[str, str]) -> str:
    """Links to other notes, for a tome. A link whose text is the target note's title becomes a numbered
    cross-reference (`@sec-id`, printed "Section 1.4"); other links point at the section; a link to a note
    that isn't in the volume keeps only its text."""
    def one(m: re.Match) -> str:
        text, target = m.group(1), m.group(2)
        if target not in titles:
            return text
        if text.strip() == titles[target]:
            return f"@sec-{target}"
        return f"[{text}](#sec-{target})"
    return FULL_LINK.sub(one, body)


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


def unnumber_headings(body: str) -> str:
    """Headings inside a note are signposts, not numbered divisions: in a tome numbers like 1.2.1 belong to
    the numbered blocks of Section 1.2 (Definition 1.2.1, Example 1.2.1), as in Knuth."""
    out, in_code = [], False
    for line in body.splitlines():
        if FENCE.match(line):
            in_code = not in_code
        elif not in_code and re.match(r"^#{1,6} ", line) and not line.rstrip().endswith("}"):
            line = line.rstrip() + " {.unnumbered}"
        out.append(line)
    return "\n".join(out) + ("\n" if body.endswith("\n") else "")
