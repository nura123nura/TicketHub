"""Export daily throughput (merged pull requests) from a git repository history."""

import argparse
import csv
import re
import subprocess
from collections import Counter
from datetime import date, timedelta

PR_PATTERN = re.compile(r"\(#\d+\)\s*$")


def merged_prs_per_day(repo: str, since: date, until: date) -> Counter:
    log = subprocess.run(
        ["git", "-C", repo, "log", f"--since={since}", f"--until={until}", "--pretty=%cs|%s"],
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    counts: Counter = Counter()
    for line in log.splitlines():
        day, _, subject = line.partition("|")
        if PR_PATTERN.search(subject):
            counts[day] += 1
    return counts


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("repo", help="path to a cloned git repository")
    parser.add_argument("--days", type=int, default=182)
    parser.add_argument("--until", default=str(date.today()))
    parser.add_argument("--out", default="data/throughput.csv")
    args = parser.parse_args()

    until = date.fromisoformat(args.until)
    since = until - timedelta(days=args.days)
    counts = merged_prs_per_day(args.repo, since, until)

    with open(args.out, "w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(["date", "items_done"])
        day = since
        while day < until:
            writer.writerow([day.isoformat(), counts.get(day.isoformat(), 0)])
            day += timedelta(days=1)
    print(f"{sum(counts.values())} items over {args.days} days -> {args.out}")


if __name__ == "__main__":
    main()
