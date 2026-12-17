import pytest

from kb.chunker import chunk_note, split_sections
from kb.vault import iter_notes, parse_note, resolve_note_path, strip_wikilinks


def test_properties_and_links(vault):
    note = parse_note(vault, vault / "Індекси" / "Індекс і LIKE.md")
    assert note.tags == ["індекси", "postgresql", "оптимізація"]
    assert note.aliases == ["LIKE", "pg_trgm"]
    assert note.links == ["B-tree індекс", "EXPLAIN ANALYZE"]
    assert len(note.content_hash) == 64


def test_templates_and_hidden_are_skipped(vault):
    (vault / "_templates").mkdir()
    (vault / "_templates" / "Нотатка.md").write_text("# T\n", encoding="utf-8")
    assert all(not n.path.startswith("_") for n in iter_notes(vault))
    assert len(list(iter_notes(vault))) == 17


def test_strip_wikilinks():
    assert strip_wikilinks("див. [[Друга нормальна форма|2НФ]] і [[НФБК]]") == "див. 2НФ і НФБК"


@pytest.mark.parametrize("bad", ["../../etc/passwd", "/etc/passwd", "../outside"])
def test_path_outside_vault_is_rejected(vault, bad):
    with pytest.raises(ValueError):
        resolve_note_path(vault, bad)


def test_resolve_by_title(vault):
    assert resolve_note_path(vault, "НФБК").name == "НФБК.md"


def test_split_by_headings():
    body = "# A\nвступ\n## B\nтекст b\n```\n# не заголовок\n```\n## C\nтекст c"
    sections = split_sections(body)
    assert [h for h, _ in sections] == ["A", "A > B", "A > C"]
    assert "# не заголовок" in sections[1][1]


def test_chunk_context_and_ids(vault):
    note = parse_note(vault, vault / "Транзакції" / "ACID.md")
    chunks = chunk_note(note, 1000)
    assert chunks[0].id == "Транзакції/ACID.md::0"
    assert chunks[1].embed_text.startswith("Нотатка: ACID\nРозділ: ACID > Що означає кожна властивість")
    assert "[[" not in chunks[1].embed_text


def test_long_section_is_split():
    from kb.vault import Note
    note = Note(path="x.md", title="X", body="# X\n" + ("слово " * 400))
    assert all(len(c.text) <= 300 for c in chunk_note(note, 300))
