from pathlib import Path

import pytest

from atlas.check import check, check_concepts
from atlas.concepts import load_concepts, read_concept
from atlas.notes import SourceError
from atlas.site import concept_page


def concept(root: Path, nid: str, *, depends: str = "[]", related: str = "[]", broader: str = "", root_flag: str = "false") -> None:
    (root / "concepts").mkdir(exist_ok=True)
    (root / "concepts" / f"{nid}.qmd").write_text(
        f"---\nid: {nid}\ntitle: {nid.title()}\nsummary: A concept.\n"
        f"depends_on: {depends}\nrelated: {related}\nbroader: {broader}\nroot: {root_flag}\n---\n",
        encoding="utf-8",
    )


def test_repository_concept_pages_pass(tmp_path):
    root = Path(__file__).resolve().parent.parent
    assert check_concepts(root) == []
    concepts = load_concepts(root)
    assert set(concepts) == {
        "set", "function", "equivalence-relation", "natural-number", "addition",
        "multiplication", "integer", "rational", "field", "vector", "linear-combination", "span", "linear-independence", "basis", "dimension", "coordinate-vector",
    }
    assert concepts["set"].root
    assert concepts["field"].related == ["rational", "integer"]


def test_concept_page_uses_canonical_metadata_and_body(tmp_path):
    concept(tmp_path, "set", root_flag="true")
    path = tmp_path / "concepts" / "set.qmd"
    path.write_text(path.read_text(encoding="utf-8") + "\n![Sets.](/figures/out/sets)\n", encoding="utf-8")
    front, body = concept_page(read_concept(path))
    assert front == {"title": "Set", "subtitle": "Canonical Concept", "description": "A concept."}
    assert "![Sets.](../figures/out/sets)" in body


def test_concept_ids_are_unique_and_match_file_names(tmp_path):
    concept(tmp_path, "one", root_flag="true")
    concept(tmp_path, "two", root_flag="true")
    path = tmp_path / "concepts" / "two.qmd"
    path.write_text(path.read_text(encoding="utf-8").replace("id: two", "id: one"), encoding="utf-8")
    problems = "\n".join(check_concepts(tmp_path))
    assert "id 'one' is also used by" in problems
    assert "named after its id" in problems


def test_every_relationship_target_must_exist(tmp_path):
    concept(tmp_path, "set", root_flag="true")
    concept(tmp_path, "one", depends="[set, missing]", related="[ghost]", broader="nowhere")
    problems = "\n".join(check_concepts(tmp_path))
    assert "depends_on target 'missing'" in problems
    assert "related target 'ghost'" in problems
    assert "broader target 'nowhere'" in problems


def test_depends_on_cycles_are_rejected(tmp_path):
    concept(tmp_path, "one", depends="[two]")
    concept(tmp_path, "two", depends="[one]")
    problems = "\n".join(check_concepts(tmp_path))
    assert "depends_on cycle" in problems
    assert "no root is reachable" in problems


def test_every_concept_must_reach_a_root(tmp_path):
    concept(tmp_path, "set", root_flag="true")
    concept(tmp_path, "connected", depends="[set]")
    concept(tmp_path, "isolated")
    problems = "\n".join(check_concepts(tmp_path))
    assert "isolated.qmd: no root is reachable through depends_on" in problems
    assert "connected.qmd: no root" not in problems


def test_roots_have_no_prerequisites(tmp_path):
    concept(tmp_path, "base", root_flag="true")
    concept(tmp_path, "set", depends="[base]", root_flag="true")
    assert "roots have no depends_on entries" in "\n".join(check_concepts(tmp_path))


def test_related_and_broader_links_do_not_create_dependency_cycles(tmp_path):
    concept(tmp_path, "set", root_flag="true")
    concept(tmp_path, "one", depends="[set]", related="[two]", broader="two")
    concept(tmp_path, "two", depends="[set]", related="[one]", broader="one")
    assert check_concepts(tmp_path) == []


def test_concept_metadata_must_have_the_right_shape(tmp_path):
    concept(tmp_path, "set", depends="set", root_flag='"yes"')
    with pytest.raises(SourceError, match="root must be true or false"):
        read_concept(tmp_path / "concepts" / "set.qmd")
    path = tmp_path / "concepts" / "set.qmd"
    path.write_text(path.read_text(encoding="utf-8").replace('root: "yes"', "root: true"), encoding="utf-8")
    with pytest.raises(SourceError, match="depends_on must be a list"):
        read_concept(path)
    assert any("depends_on must be a list" in problem for problem in check(tmp_path))
