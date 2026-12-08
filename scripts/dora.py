"""DORA metrics from GitHub Actions history of the CI workflow on main."""

import argparse
import json
import os
import statistics
from datetime import datetime, timedelta
from pathlib import Path

import httpx

API = "https://api.github.com"


def gh_get(client: httpx.Client, url: str, **params) -> dict:
    response = client.get(url, params=params)
    response.raise_for_status()
    return response.json()


def fetch_runs(client: httpx.Client, repo: str, workflow: str, days: int) -> list[dict]:
    since = (datetime.utcnow() - timedelta(days=days)).strftime("%Y-%m-%d")
    runs, page = [], 1
    while True:
        data = gh_get(
            client,
            f"{API}/repos/{repo}/actions/workflows/{workflow}/runs",
            branch="main",
            per_page=100,
            page=page,
            created=f">={since}",
        )
        runs.extend(data["workflow_runs"])
        if len(data["workflow_runs"]) < 100:
            break
        page += 1
    return [r for r in runs if r["status"] == "completed" and r["event"] in ("push", "workflow_dispatch")]


def parse(ts: str) -> datetime:
    return datetime.strptime(ts, "%Y-%m-%dT%H:%M:%SZ")


def compute(runs: list[dict], days: int) -> dict:
    runs = sorted(runs, key=lambda r: r["created_at"])
    ok = [r for r in runs if r["conclusion"] == "success"]
    failed = [r for r in runs if r["conclusion"] == "failure"]

    lead_times = []
    for run in ok:
        commit_time = parse(run["head_commit"]["timestamp"].replace("+00:00", "Z")[:19] + "Z")
        lead_times.append((parse(run["updated_at"]) - commit_time).total_seconds() / 3600)

    restore_times = []
    for run in failed:
        later = [r for r in ok if r["created_at"] > run["created_at"]]
        if later:
            restore_times.append((parse(later[0]["updated_at"]) - parse(run["updated_at"])).total_seconds() / 3600)

    return {
        "period_days": days,
        "runs": len(runs),
        "deployments": len(ok),
        "deployment_frequency_per_week": round(len(ok) / (days / 7), 2),
        "lead_time_hours_median": round(statistics.median(lead_times), 2) if lead_times else None,
        "change_failure_rate": round(len(failed) / len(runs), 3) if runs else None,
        "time_to_restore_hours_median": round(statistics.median(restore_times), 2) if restore_times else None,
        "daily": daily_series(runs),
    }


def daily_series(runs: list[dict]) -> list[dict]:
    days: dict[str, dict] = {}
    for run in runs:
        day = run["created_at"][:10]
        entry = days.setdefault(day, {"date": day, "success": 0, "failure": 0})
        if run["conclusion"] in ("success", "failure"):
            entry[run["conclusion"]] += 1
    return sorted(days.values(), key=lambda d: d["date"])


def level(metrics: dict) -> dict:
    freq = metrics["deployment_frequency_per_week"]
    lead = metrics["lead_time_hours_median"]
    cfr = metrics["change_failure_rate"]
    mttr = metrics["time_to_restore_hours_median"]
    return {
        "deployment_frequency": "elite" if freq >= 7 else "high" if freq >= 1 else "medium" if freq >= 0.25 else "low",
        "lead_time": "n/a" if lead is None else "elite" if lead < 24 else "high" if lead < 168 else "medium",
        "change_failure_rate": "n/a" if cfr is None else "elite" if cfr <= 0.05 else "high" if cfr <= 0.15 else "low",
        "time_to_restore": "n/a" if mttr is None else "elite" if mttr < 1 else "high" if mttr < 24 else "medium",
    }


def plot(metrics: dict, path: Path) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    daily = metrics["daily"]
    labels = [d["date"][5:] for d in daily]
    fig, ax = plt.subplots(figsize=(9, 3.2))
    ax.bar(labels, [d["success"] for d in daily], color="#2a9d8f", label="success")
    bottom = [d["success"] for d in daily]
    ax.bar(labels, [d["failure"] for d in daily], bottom=bottom, color="#d1495b", label="failure")
    ax.set_title(
        f"CI/CD on main · {metrics['deployment_frequency_per_week']}/week · "
        f"CFR {metrics['change_failure_rate']} · lead {metrics['lead_time_hours_median']} h"
    )
    ax.legend()
    plt.xticks(rotation=45)
    plt.tight_layout()
    fig.savefig(path, dpi=120)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", default=os.getenv("GITHUB_REPOSITORY"))
    parser.add_argument("--workflow", default="ci.yml")
    parser.add_argument("--days", type=int, default=30)
    parser.add_argument("--out", default="reports")
    args = parser.parse_args()

    headers = {"Accept": "application/vnd.github+json"}
    if token := os.getenv("GITHUB_TOKEN"):
        headers["Authorization"] = f"Bearer {token}"
    with httpx.Client(headers=headers, timeout=30) as client:
        runs = fetch_runs(client, args.repo, args.workflow, args.days)

    metrics = compute(runs, args.days)
    metrics["levels"] = level(metrics)
    out = Path(args.out)
    out.mkdir(exist_ok=True)
    (out / "dora.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    plot(metrics, out / "dora.png")
    summary = {k: v for k, v in metrics.items() if k != "daily"}
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
