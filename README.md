# lab02-knowledge — ЛР 2, варіант 8 «Реляційні бази даних»

База знань Obsidian (17 нотаток у 5 папках: Нормалізація, Індекси, Транзакції, Оптимізація запитів, Проєкт) → індекс Chroma (gemini-embedding-001, 768, cosine) → агент з діями `search_knowledge`, `read_note`, `finish` (`MAX_STEPS = 8`).

| Каталог | Вміст |
|---|---|
| `kb-agent/kb/` | config, vault, chunker, embedder (Gemini + HashEmbedder), store, indexer, tools, search |
| `kb-agent/agent/` | цикл з ЛР 1, новий валідатор і інструкція |
| `kb-agent/eval/` | `retrieval_set.json` (15 запитів у базі + 3 поза базою), `eval_retrieval.py`, `citations.py` |
| `kb-agent/tests/` | 28 тестів без звернень до API, тестова копія сховища `tests/vault` |
| `kb-vault.zip` | сховище Obsidian (окремий архів) |

## ⚠ Нотатки
Нотатки — чернетки з джерелами в полі `source`. За вимогами ЛР нотатки мають бути написані **власними словами**: перепишіть їх в Obsidian, зберігаючи заголовки розділів, вікі-посилання і факти. Після цього оновіть тестову копію: `rm -rf kb-agent/tests/vault && cp -r <шлях до kb-vault> kb-agent/tests/vault && rm -rf kb-agent/tests/vault/_templates kb-agent/tests/vault/.obsidian` і запустіть `uv run pytest` (кілька тестів перевіряють назви розділів і посилання).

## Запуск (WSL Ubuntu)
```bash
# 1. Розпакувати kb-vault.zip у C:\Users\<користувач>\Documents\kb-vault і відкрити в Obsidian (Open folder as vault)
#    Settings → Files and links: Use [[Wikilinks]] увімкнено; Core plugins → Templates, папка _templates
# 2. Репозиторій у ~/ai-agents/lab02-knowledge
cd ~/ai-agents/lab02-knowledge && git init && git add -A && git commit -m "Lab 02: skeleton"
cp kb-agent/.env.example kb-agent/.env && nano kb-agent/.env   # OBSIDIAN_VAULT і GEMINI_API_KEY
(cd kb-agent && uv sync)
# 3. Усі запуски (≈15 хв)
bash run_lab2.sh
# 4. Вручну: uv run chroma browse obsidian_kb --path ./chroma_data  (знімок екрана)
```
Після запуску подивіться `results/03_retrieval_eval.txt`: якщо запити поза базою мають відстань ≤ 0.45 або правильні результати > 0.45 — надішліть мені результати, я підберу поріг KB_MAX_DISTANCE і перезапуск буде коротким.

## Знімки екрана
Граф Obsidian (Ctrl+G) без ізольованих вершин; нотатка з властивостями; `chroma browse`; індексація (4 запуски); оцінювання пошуку; багатокроковий запуск агента; pytest; git status.

## Фінальний коміт
```bash
git status   # без .env і chroma_data/
git add -A && git commit -m "Lab 02: Obsidian knowledge base, Chroma index, agent tools"
```
