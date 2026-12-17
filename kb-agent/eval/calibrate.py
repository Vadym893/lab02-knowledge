"""Калібрування порогу KB_MAX_DISTANCE за результатами eval.eval_retrieval.

Поріг = середина проміжку між найбільшою найкращою відстанню правильних
результатів і найменшою найкращою відстанню запитів поза базою знань.
Запуск: uv run python -m eval.calibrate [--write]  (--write оновлює .env)
"""

import argparse
import json
import re
from pathlib import Path


def calibrate(rows: list[dict]) -> dict:
    in_scope = [r["best_distance"] for r in rows if r["expected"] and r["rank"] == 1]
    out_scope = [r["best_distance"] for r in rows if not r["expected"]]
    hi, lo = max(in_scope), min(out_scope)
    threshold = round((hi + lo) / 2, 3) if hi < lo else round(lo - 0.005, 3)
    return {"max_in_scope": hi, "min_out_of_scope": lo, "separable": hi < lo,
            "threshold": threshold}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    report = json.loads(Path("eval/results.json").read_text(encoding="utf-8"))
    print("query | тип | ранг | найкраща відстань")
    for r in report["rows"]:
        kind = "у базі" if r["expected"] else "поза базою"
        print(f"{r['query']} | {kind} | {r['rank'] or '—'} | {r['best_distance']}")
    result = calibrate(report["rows"])
    print(f"\nmax відстань правильних (ранг 1): {result['max_in_scope']}")
    print(f"min відстань запитів поза базою: {result['min_out_of_scope']}")
    print(f"діапазони {'не перетинаються' if result['separable'] else 'ПЕРЕТИНАЮТЬСЯ'}; "
          f"поріг KB_MAX_DISTANCE = {result['threshold']}")
    if args.write:
        env = Path(".env")
        text = env.read_text(encoding="utf-8")
        text = re.sub(r'KB_MAX_DISTANCE="?[\d.]+"?', f'KB_MAX_DISTANCE="{result["threshold"]}"', text)
        env.write_text(text, encoding="utf-8")
        print("записано в .env")


if __name__ == "__main__":
    main()
