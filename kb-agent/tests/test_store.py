import chromadb
import pytest

from kb.embedder import HashEmbedder
from kb.indexer import index_vault
from kb.store import EmbedderMismatch, KnowledgeStore


def test_index_then_search(vault, store):
    report = index_vault(vault, store)
    assert report.added == 17 and store.count() == report.chunks
    hits = store.search("VACUUM старі версії рядків", k=3)
    assert hits[0].path == "Транзакції/MVCC у PostgreSQL.md"


def test_incremental_reindex(vault, store):
    index_vault(vault, store)
    assert index_vault(vault, store).unchanged == 17  # нічого не змінилося
    note = vault / "Індекси" / "Складений індекс.md"
    note.write_text(note.read_text(encoding="utf-8") + "\nНовий абзац.\n", encoding="utf-8")
    (vault / "Оптимізація запитів" / "Проблема N+1.md").unlink()
    report = index_vault(vault, store)
    assert (report.updated, report.deleted, report.unchanged) == (1, 1, 15)
    assert "Оптимізація запитів/Проблема N+1.md" not in store.indexed_hashes()


def test_tag_filter(vault, store):
    index_vault(vault, store)
    hits = store.search("рівні аномалії", k=5, tag="транзакції")
    assert hits and all(h.path.startswith("Транзакції/") for h in hits)


def test_embedder_mismatch_is_detected(tmp_path):
    client = chromadb.PersistentClient(path=str(tmp_path / "db"))
    KnowledgeStore(HashEmbedder(dim=256), "kb_one", client=client)
    with pytest.raises(EmbedderMismatch):
        KnowledgeStore(HashEmbedder(dim=128), "kb_one", client=client)
