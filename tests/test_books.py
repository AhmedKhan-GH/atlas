from pathlib import Path

from atlas.books import book_card, book_page, books_index, read_shelves, section_line, size_label, tome_volume, written_sections
from atlas.check import check
from atlas.notes import read_volume

BOOK = """\
title: Book
preface: Why.
sources:
  - {code: CV, reference: "Chu, *FPGA* (2008)"}
parts:
  - number: I
    title: Basics
    chapters:
      - number: 1
        title: First
        sources: CV 1
        sections:
          - {id: hdl-one, number: "1.1", title: One, sources: "CV 1, CS 1", compass: [Words, Selection], status: planned}
          - {id: hdl-two, number: "1.2", title: Two, sources: CV 1, sv_only: true, status: planned}
"""


def setup(tmp_path: Path, text: str = BOOK, name: str = "book") -> Path:
    (tmp_path / "volumes").mkdir(exist_ok=True)
    (tmp_path / "notes").mkdir(exist_ok=True)
    path = tmp_path / "volumes" / f"{name}.yml"
    path.write_text(text, encoding="utf-8")
    return path


def note(root: Path, nid: str) -> None:
    (root / "notes" / f"{nid}.qmd").write_text(f"---\nid: {nid}\ntitle: T\ntype: concept\n---\n\nBody.\n", encoding="utf-8")


def test_parts_and_planned_sections_are_read(tmp_path):
    volume = read_volume(setup(tmp_path))
    assert [p.number for p in volume.parts] == ["I"]
    chapter = volume.all_chapters[0]
    assert chapter.number == 1 and chapter.sources == "CV 1"
    one, two = chapter.sections
    assert one.planned and one.compass == ["Words", "Selection"] and one.number == "1.1"
    assert two.sv_only and not one.sv_only
    assert volume.sources[0].code == "CV"


def test_planned_sections_may_lack_notes(tmp_path):
    setup(tmp_path)
    assert check(tmp_path) == []


def test_section_rules(tmp_path):
    setup(tmp_path, BOOK.replace("hdl-two", "Bad_Id").replace("status: planned}\n", "status: planned}\n", 1))
    assert "Bad_Id" in "\n".join(check(tmp_path))
    setup(tmp_path, BOOK.replace("hdl-two", "hdl-one"))
    assert "also used" in "\n".join(check(tmp_path))
    setup(tmp_path, BOOK.replace("hdl-two", "hdl-three").replace("sv_only: true, status: planned", "status: written"))
    assert "no note has that id" in "\n".join(check(tmp_path))
    note(tmp_path, "hdl-three")
    assert check(tmp_path) == []


def test_ids_are_unique_across_volumes(tmp_path):
    setup(tmp_path)
    setup(tmp_path, BOOK, name="other")
    assert "also used" in "\n".join(check(tmp_path))


def test_old_format_is_checked_as_before(tmp_path):
    setup(tmp_path, "title: V\nchapters:\n  - title: One\n    notes: [loss, loss, ghost]\n")
    note(tmp_path, "loss")
    problems = "\n".join(check(tmp_path))
    assert "appears twice" in problems and "'ghost'" in problems
    setup(tmp_path, "title: V\n")
    assert "has no chapters" in "\n".join(check(tmp_path))


def test_book_page_structure(tmp_path):
    volume = read_volume(setup(tmp_path, "languages: true\n" + BOOK))
    note(tmp_path, "hdl-two")
    front, body = book_page(volume, {"hdl-two": __import__("atlas.notes", fromlist=["x"]).read_note(tmp_path / "notes" / "hdl-two.qmd")})
    assert front["format"]["html"]["css"] == "../books.css"
    assert body.index("## Sources") < body.index("## Part I. Basics") < body.index("### 1. First")
    assert "| CV | Chu, *FPGA* (2008) |" in body
    lines = [l for l in body.splitlines() if l.startswith("- ")]
    assert "[One]" not in lines[0] and "[planned]{.sec-planned}" in lines[0]
    assert "[Words]{.sec-tag}" in lines[0] and "[Selection]{.sec-tag}" in lines[0]
    assert "(../notes/hdl-two.qmd)" in lines[1] and "[SV]{.lang .lang-sv}" in lines[1] and "[V]{.lang .lang-v}" not in lines[1] and "planned" not in lines[1]


SHELVES = """\
shelves:
  - title: Hardware
    books:
      - name: book
        description: A   short
          description.
      - other
  - title: Maths
    books: [old]
"""


def test_shelves_are_read_in_order(tmp_path):
    path = tmp_path / "shelves.yml"
    path.write_text(SHELVES, encoding="utf-8")
    shelves = read_shelves(path)
    assert [s.title for s in shelves] == ["Hardware", "Maths"]
    assert [(b.name, b.description) for b in shelves[0].books] == [("book", "A short description."), ("other", "")]
    assert read_shelves(tmp_path / "missing.yml") == []


def test_shelves_file_is_not_a_volume_and_is_checked(tmp_path):
    from atlas.notes import volume_paths
    setup(tmp_path)
    (tmp_path / "volumes" / "shelves.yml").write_text(SHELVES, encoding="utf-8")
    assert [p.stem for p in volume_paths(tmp_path)] == ["book"]
    problems = "\n".join(check(tmp_path))
    assert "'other', which is not a volume" in problems and "'old'" in problems


def test_progress_counts_sections_with_notes(tmp_path):
    from atlas.notes import read_note
    volume = read_volume(setup(tmp_path))
    assert written_sections(volume, {}) == 0
    note(tmp_path, "hdl-two")
    notes = {"hdl-two": read_note(tmp_path / "notes" / "hdl-two.qmd")}
    assert written_sections(volume, notes) == 1
    card = book_card(volume, notes)
    assert "1 of 2 sections written" in card and "width: 50.0%" in card
    assert size_label(volume) == "1 chapter \u00b7 2 sections"


def test_card_for_a_volume_without_sections_shows_notes(tmp_path):
    volume = read_volume(setup(tmp_path, "title: V\nchapters:\n  - title: A\n    notes: [x, y]\n", name="old"))
    card = book_card(volume, {})
    assert "2 notes" in card and "book-progress" not in card


def test_shelf_page_shows_listed_volumes_only(tmp_path):
    book = read_volume(setup(tmp_path))
    hidden = read_volume(setup(tmp_path, "title: Hidden\nchapters:\n  - title: A\n    notes: [x]\n", name="hidden"))
    (tmp_path / "volumes" / "shelves.yml").write_text(SHELVES, encoding="utf-8")
    front, body = books_index([book, hidden], read_shelves(tmp_path / "volumes" / "shelves.yml"), {})
    assert front["format"]["html"]["css"] == "../books.css"
    assert body.index("## Hardware") < body.index("[Book](book.qmd){.book-title}")
    assert "A short description." in body and "0 of 2 sections written" in body
    assert "Hidden" not in body and "## Maths" not in body
    assert "No books yet" in books_index([book])[1]


def test_section_line_escapes_markdown():
    from atlas.notes import Section
    assert "always\\_comb" in section_line(Section(id="x", title="always_comb", number="1.1"), {})


def test_tome_view_skips_planned_only_volumes(tmp_path):
    volume = read_volume(setup(tmp_path))
    assert tome_volume(volume) is None
    volume.parts[0].chapters[0].sections[0].status = "written"
    view = tome_volume(volume)
    assert view.chapters[0].notes == ["hdl-one"] and not view.parts
    old = read_volume(setup(tmp_path, "title: V\nchapters:\n  - title: A\n    notes: [x]\n", name="old"))
    assert tome_volume(old) is old


PART_PURPOSE = BOOK.replace("    title: Basics\n", "    title: Basics\n    purpose:   Calculate\n      exactly.\n")


def test_part_purpose_is_read_and_shown(tmp_path):
    assert read_volume(setup(tmp_path)).parts[0].purpose == ""
    volume = read_volume(setup(tmp_path, PART_PURPOSE))
    assert volume.parts[0].purpose == "Calculate exactly."
    _, body = book_page(volume, {})
    assert body.index("## Part I. Basics") < body.index("[Calculate exactly.]{.part-purpose}") < body.index("### 1. First")
    assert "part-purpose" not in book_page(read_volume(setup(tmp_path)), {})[1]


def test_language_badges_are_opt_in(tmp_path):
    plain = read_volume(setup(tmp_path))
    assert not plain.languages
    assert "{.lang" not in book_page(plain, {})[1]
    marked = read_volume(setup(tmp_path, "languages: true\n" + BOOK))
    assert marked.languages
    body = book_page(marked, {})[1]
    assert "[V]{.lang .lang-v}" in body and "[SV]{.lang .lang-sv}" in body


def test_hardware_book_declares_languages_and_maths_shelf_exists():
    root = Path(__file__).resolve().parent.parent
    assert read_volume(root / "volumes" / "verilog-systemverilog.yml").languages
    maths = read_volume(root / "volumes" / "arithmetic-to-tensors.yml")
    assert not maths.languages and all(p.purpose for p in maths.parts)
    shelves = read_shelves(root / "volumes" / "shelves.yml")
    assert [s.title for s in shelves][:2] == ["Hardware", "Mathematics"]
    book = shelves[1].books[0]
    assert book.name == "arithmetic-to-tensors"
    assert book.description == "The mathematics behind engineering and machine learning, from whole numbers to tensors, in one linear path."
