from pathlib import Path

from atlas.check import check
from atlas.text import keep_contents_together, label_display_equations, links_to_anchors, links_to_refs, shift_headings, style_vocabulary, unnumber_headings


def note(root: Path, nid: str, body: str = "", **front) -> None:
    lines = [f"id: {front.pop('id', nid)}", f"title: {front.pop('title', nid.title())}", f"type: {front.pop('type', 'concept')}"]
    for key, value in front.items():
        lines.append(f"{key}: {value}")
    (root / "notes").mkdir(exist_ok=True)
    (root / "notes" / f"{nid}.qmd").write_text("---\n" + "\n".join(lines) + "\n---\n\n" + body, encoding="utf-8")


def test_sound_sources_pass(tmp_path):
    note(tmp_path, "loss", "A loss.")
    note(tmp_path, "descent", "Lowers the [loss](loss.qmd).", links="[{to: loss, rel: depends-on}]")
    assert check(tmp_path) == []


def test_broken_links_and_bad_fields_are_reported(tmp_path):
    note(tmp_path, "descent", "See [missing](nowhere.qmd).", type="idea", links="[{to: gone, rel: likes}]")
    note(tmp_path, "renamed", "", id="other")
    problems = "\n".join(check(tmp_path))
    assert "type 'idea'" in problems
    assert "relation 'likes'" in problems
    assert "'gone'" in problems and "'nowhere'" in problems
    assert "named after its id" in problems


def test_volume_must_list_known_notes_once(tmp_path):
    note(tmp_path, "loss")
    (tmp_path / "volumes").mkdir()
    (tmp_path / "volumes" / "v.yml").write_text(
        "title: V\nchapters:\n  - title: One\n    notes: [loss, loss, ghost]\n", encoding="utf-8")
    problems = "\n".join(check(tmp_path))
    assert "appears twice" in problems and "'ghost'" in problems


def test_text_rewrites():
    assert links_to_anchors("see [loss](loss.qmd) and [x](x.qmd#part)") == "see [loss](#sec-loss) and [x](#sec-x)"
    titles = {"loss": "Loss function"}
    assert links_to_refs("[Loss function](loss.qmd), [the loss](loss.qmd), [x](x.qmd)", titles) == "@sec-loss, [the loss](#sec-loss), x"
    assert shift_headings("## A\n```\n## not a heading\n```\n", 1) == "### A\n```\n## not a heading\n```\n"


def test_note_headings_are_unnumbered_in_tomes():
    assert unnumber_headings("### Names\n```\n## code\n```\n### Kept {#x}\n") == "### Names {.unnumbered}\n```\n## code\n```\n### Kept {#x}\n"


def test_every_display_equation_gets_an_id():
    source = "$$\nx\n$$\n\n$$\ny\n$$ {#eq-y}\n\n```\n$$\nz\n$$\n```\n"
    labelled = label_display_equations(source, "demo")
    assert "$$ {#eq-display-demo-1}" in labelled
    assert "$$ {#eq-y}" in labelled
    assert labelled.count("eq-display-demo-") == 1
    assert labelled.endswith("$$\n```\n")


def test_opening_contents_stays_on_one_print_page():
    source = "::: {.atlas-section-contents}\n**Contents**\n\n1. [One](#one)\n2. [Two](#two)\n:::\n"
    converted = keep_contents_together(source)
    assert converted.startswith("\\Needspace{12\\baselineskip}\n\n::: {.atlas-section-contents}")
    assert "1. [One](#one)" in converted
    assert "Needspace" not in source


def test_vocabulary_rows_have_spacing_and_dotted_leaders():
    source = "| Term | Formal definition |\n|:--|:--|\n| **Vector** | An ordered tuple. |\n\n: Chapter vocabulary. {#tbl-vocabulary}\n"
    converted = style_vocabulary(source)
    assert "\\renewcommand{\\arraystretch}{1.2}" in converted
    assert "\\hbox to 0.08\\textwidth{\\dotfill}" in converted
    assert "\\textbf{Vector} & An ordered tuple. \\\\" in converted
    assert "\\caption{Chapter vocabulary.}\\label{tbl-vocabulary}" in converted
