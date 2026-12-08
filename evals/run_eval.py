"""Measure assistant intent accuracy on the reference set."""

import argparse
import csv
import json
import os
import sys
import time
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.assistant import classify_keywords, classify_llm  # noqa: E402

HERE = Path(__file__).parent


def run(mode: str) -> dict:
    rows = list(csv.DictReader(open(HERE / "dataset.csv", encoding="utf-8")))
    api_key = os.getenv("GEMINI_API_KEY", "")
    model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash-lite")
    results, errors = [], Counter()
    started = time.perf_counter()
    for row in rows:
        if mode == "llm":
            predicted = classify_llm(row["question"], api_key, model)
            time.sleep(4.5)
        else:
            predicted = classify_keywords(row["question"])
        ok = predicted == row["expected"]
        if not ok:
            errors[f"{row['expected']}->{predicted}"] += 1
        results.append({**row, "predicted": predicted, "ok": ok})
    accuracy = sum(r["ok"] for r in results) / len(results)
    by_lang = {
        lang: round(sum(r["ok"] for r in results if r["lang"] == lang) / sum(r["lang"] == lang for r in results), 3)
        for lang in ("kk", "ru", "en")
    }
    return {
        "mode": mode,
        "model": model if mode == "llm" else "keywords",
        "n": len(results),
        "accuracy": round(accuracy, 3),
        "accuracy_by_lang": by_lang,
        "seconds": round(time.perf_counter() - started, 1),
        "confusions": dict(errors.most_common()),
        "failures": [r for r in results if not r["ok"]],
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["rules", "llm"], default="rules")
    args = parser.parse_args()
    report = run(args.mode)
    out = HERE / f"results_{args.mode}.json"
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"{report['mode']}: accuracy={report['accuracy']} by_lang={report['accuracy_by_lang']} -> {out.name}")


if __name__ == "__main__":
    main()
