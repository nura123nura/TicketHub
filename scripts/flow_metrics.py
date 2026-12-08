"""Flow metrics per sprint from GitHub issues labelled sprint-1, sprint-2, ..."""

import argparse
import csv
import os
from datetime import datetime

import httpx

API = "https://api.github.com"


def fetch_issues(repo: str, token: str | None) -> list[dict]:
    headers = {"Accept": "application/vnd.github+json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    issues, page = [], 1
    with httpx.Client(headers=headers, timeout=30) as client:
        while True:
            response = client.get(f"{API}/repos/{repo}/issues", params={"state": "all", "per_page": 100, "page": page})
            response.raise_for_status()
            batch = [i for i in response.json() if "pull_request" not in i]
            issues.extend(batch)
            if len(response.json()) < 100:
                break
            page += 1
    return issues


def hours_between(start: str, end: str) -> float:
    fmt = "%Y-%m-%dT%H:%M:%SZ"
    return (datetime.strptime(end, fmt) - datetime.strptime(start, fmt)).total_seconds() / 3600


def percentile(values: list[float], pct: float) -> float:
    ordered = sorted(values)
    index = min(len(ordered) - 1, max(0, round(pct / 100 * (len(ordered) - 1))))
    return ordered[index]


def sprint_rows(issues: list[dict], wip_limits: dict[str, int]) -> list[dict]:
    sprints: dict[str, list[dict]] = {}
    for issue in issues:
        for label in issue["labels"]:
            if label["name"].startswith("sprint-"):
                sprints.setdefault(label["name"], []).append(issue)
    rows = []
    for name in sorted(sprints):
        closed = [i for i in sprints[name] if i["state"] == "closed" and i["closed_at"]]
        cycle = [hours_between(i["created_at"], i["closed_at"]) / 24 for i in closed]
        rows.append(
            {
                "sprint": name.replace("sprint-", "Sprint "),
                "throughput": len(closed),
                "cycle_time_avg": round(sum(cycle) / len(cycle), 2) if cycle else 0,
                "cycle_time_p85": round(percentile(cycle, 85), 2) if cycle else 0,
                "wip_limit": wip_limits.get(name, 0),
            }
        )
    return rows


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", default=os.getenv("GITHUB_REPOSITORY"))
    parser.add_argument("--out", default="data/sprint_flow.csv")
    args = parser.parse_args()
    rows = sprint_rows(fetch_issues(args.repo, os.getenv("GITHUB_TOKEN")), {"sprint-1": 3, "sprint-2": 2})
    with open(args.out, "w", newline="", encoding="utf-8") as fh:
        fields = ["sprint", "throughput", "cycle_time_avg", "cycle_time_p85", "wip_limit"]
        writer = csv.DictWriter(fh, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    for row in rows:
        print(row)


if __name__ == "__main__":
    main()
