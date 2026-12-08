"""Count prompt tokens for the assistant with an open tokenizer (tiktoken)."""

import csv
import sys
from pathlib import Path

import tiktoken

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.assistant import PROMPT  # noqa: E402

enc = tiktoken.get_encoding("o200k_base")
rows = list(csv.DictReader(open(Path(__file__).parents[1] / "evals" / "dataset.csv", encoding="utf-8")))
lengths = [len(enc.encode(PROMPT.format(question=r["question"]))) for r in rows]
print(f"prompt tokens: min={min(lengths)} avg={sum(lengths) / len(lengths):.0f} max={max(lengths)}")
