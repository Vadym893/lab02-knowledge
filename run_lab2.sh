#!/usr/bin/env bash
# Усі справжні запуски ЛР 2. Запуск з кореня lab02-knowledge (WSL Ubuntu):  bash run_lab2.sh
# Перед запуском: kb-agent/.env заповнено (OBSIDIAN_VAULT, GEMINI_API_KEY), сховище kb-vault відкрите в Obsidian.
set -u
cd "$(dirname "$0")/kb-agent"
R="../results"; mkdir -p "$R"
PAUSE=5
# лише читаємо шлях до сховища; змінні .env не експортуємо, щоб python брав їх з файла
V="$(grep -E '^OBSIDIAN_VAULT=' .env | cut -d= -f2- | tr -d '"')"

echo "== 1. Тести (без API)" | tee "$R/01_pytest.txt"
uv run pytest -v 2>&1 | tee -a "$R/01_pytest.txt"

echo "== 2. Інкрементна індексація" > "$R/02_indexing.txt"
echo "--- 2.1 первинна (--rebuild)" | tee -a "$R/02_indexing.txt"
uv run python -m kb.indexer --rebuild 2>&1 | tee -a "$R/02_indexing.txt"
echo "--- 2.2 повторна без змін" | tee -a "$R/02_indexing.txt"
uv run python -m kb.indexer 2>&1 | tee -a "$R/02_indexing.txt"
EDIT="$V/Індекси/Складений індекс.md"
cp "$EDIT" /tmp/edit_backup.md
printf '\n## Перевірка використання\nЧи використовує запит складений індекс, перевіряють через [[EXPLAIN ANALYZE]]: у плані має бути Index Scan using ...\n' >> "$EDIT"
echo "--- 2.3 після редагування нотатки «Складений індекс»" | tee -a "$R/02_indexing.txt"
uv run python -m kb.indexer 2>&1 | tee -a "$R/02_indexing.txt"
DEL="$V/Нормалізація/Денормалізація.md"
mv "$DEL" /tmp/deleted_note.md
echo "--- 2.4 після видалення нотатки «Денормалізація»" | tee -a "$R/02_indexing.txt"
uv run python -m kb.indexer 2>&1 | tee -a "$R/02_indexing.txt"
# повертаємо сховище у вихідний стан
mv /tmp/deleted_note.md "$DEL"; cp /tmp/edit_backup.md "$EDIT"
echo "--- 2.5 відновлення сховища" | tee -a "$R/02_indexing.txt"
uv run python -m kb.indexer 2>&1 | tee -a "$R/02_indexing.txt"

echo "== 3. Оцінювання пошуку (hit@4, MRR)" > "$R/03_retrieval_eval.txt"
uv run python -m eval.eval_retrieval -k 4 2>&1 | tee -a "$R/03_retrieval_eval.txt"
cp eval/results.json "$R/03_retrieval_results.json"
echo "== 3a. Калібрування порогу" > "$R/03a_calibration.txt"
uv run python -m eval.calibrate --write 2>&1 | tee -a "$R/03a_calibration.txt"
echo "--- повторне оцінювання з новим порогом" | tee -a "$R/03a_calibration.txt"
uv run python -m eval.eval_retrieval -k 4 2>&1 | tail -2 | tee -a "$R/03a_calibration.txt"

echo "== 4. Налагоджувальний пошук" > "$R/04_search.txt"
uv run python -m kb.search "Чому індекс не прискорив запит з LIKE?" 2>&1 | tee -a "$R/04_search.txt"
uv run python -m kb.search "аномалії" --tag транзакції 2>&1 | tee -a "$R/04_search.txt"

A="Який рівень ізоляції транзакцій використовує PostgreSQL за замовчуванням?"
B="Чому індекс не прискорив запит з LIKE і як це виправити?"
C="Перелічи всі аномалії паралельного доступу з бази знань і поясни кожну"
D="Як працює шардинг у MongoDB?"
E="Скільки разів наш сервіс повторює оплату після помилки серіалізації і з якими затримками?"
echo "== 5. Експеримент: oneshot / rag / agent" > "$R/05_experiment.txt"
for T in A B C D E; do
  Q="${!T}"
  for MODE in oneshot rag agent; do
    echo -e "\n########## $T | $MODE | $Q" | tee -a "$R/05_experiment.txt"
    uv run python main.py "$Q" --mode $MODE 2>&1 | tee -a "$R/05_experiment.txt"
    sleep $PAUSE
  done
done

echo "== 6. Перевірка посилань eval.citations для всіх трасувань" > "$R/06_citations.txt"
for f in traces/*.json; do
  echo "--- $f" | tee -a "$R/06_citations.txt"
  uv run python -m eval.citations "$f" 2>&1 | tee -a "$R/06_citations.txt"
done
mkdir -p "$R/traces" && cp traces/*.json "$R/traces/"

cd .. && git status 2>&1 | tee "$R/07_git_status.txt"
echo -e "\nГотово. Надішліть папку results/."
