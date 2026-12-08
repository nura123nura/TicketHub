"""Weekly status report from GitHub issues and CI runs, optionally summarized by an LLM."""

import argparse
import os
from datetime import datetime, timedelta
from pathlib import Path

import httpx

API = "https://api.github.com"
STALE_DAYS = 5

FORBIDDEN_IN_PROMPT = ("email", "phone", "password", "token")

PROMPT = """You are a project manager assistant. Write a short weekly status report in Kazakh
for the TicketHub project sponsor. Use only the facts below. Do not invent numbers.
Structure: 1) Overall status (green/amber/red with one reason) 2) Done this week
3) Risks and blocked items 4) Next week focus. Max 180 words.

Facts:
{facts}
"""


def get(client: httpx.Client, path: str, **params):
    response = client.get(f"{API}{path}", params=params)
    response.raise_for_status()
    return response.json()


def collect(client: httpx.Client, repo: str, now: datetime) -> dict:
    week_ago = now - timedelta(days=7)
    issues = [i for i in get(client, f"/repos/{repo}/issues", state="all", per_page=100) if "pull_request" not in i]
    closed = [i for i in issues if i["closed_at"] and datetime.fromisoformat(i["closed_at"][:19]) >= week_ago]
    opened = [i for i in issues if datetime.fromisoformat(i["created_at"][:19]) >= week_ago]
    open_items = [i for i in issues if i["state"] == "open"]
    stale = [i for i in open_items if (now - datetime.fromisoformat(i["updated_at"][:19])).days >= STALE_DAYS]
    blocked = [i for i in open_items if any(lbl["name"] == "blocked" for lbl in i["labels"])]
    runs = get(client, f"/repos/{repo}/actions/runs", branch="main", per_page=50)["workflow_runs"]
    week_runs = [r for r in runs if datetime.fromisoformat(r["created_at"][:19]) >= week_ago]
    failed = [r for r in week_runs if r["conclusion"] == "failure"]
    return {
        "closed": closed,
        "opened": opened,
        "open": open_items,
        "stale": stale,
        "blocked": blocked,
        "runs": len(week_runs),
        "failed_runs": len(failed),
    }


def facts_text(data: dict) -> str:
    def titles(items):
        return "; ".join(f"#{i['number']} {i['title']}" for i in items[:10]) or "none"

    return "\n".join(
        [
            f"Closed this week: {len(data['closed'])} ({titles(data['closed'])})",
            f"Opened this week: {len(data['opened'])}",
            f"Open total: {len(data['open'])}",
            f"Stale (no update {STALE_DAYS}+ days): {len(data['stale'])} ({titles(data['stale'])})",
            f"Blocked: {len(data['blocked'])} ({titles(data['blocked'])})",
            f"CI runs on main: {data['runs']}, failed: {data['failed_runs']}",
        ]
    )


def bullets(items: list[dict]) -> list[str]:
    return [f"- #{i['number']} {i['title']}" for i in items] or ["- жоқ"]


def template_report(data: dict, now: datetime) -> str:
    status = "🔴" if data["blocked"] else "🟡" if data["stale"] or data["failed_runs"] else "🟢"
    lines = [
        f"# TicketHub — апталық статус ({now:%d.%m.%Y})",
        "",
        f"**Жалпы мәртебе:** {status}",
        "",
        f"- Аптада жабылды: **{len(data['closed'])}**, жаңа: {len(data['opened'])}, ашық: {len(data['open'])}",
        f"- CI main: {data['runs']} іске қосу, сәтсіз: {data['failed_runs']}",
        "",
        "## Жабылған тапсырмалар",
        *bullets(data["closed"]),
        "",
        f"## Қатып қалған тапсырмалар ({STALE_DAYS}+ күн)",
        *bullets(data["stale"]),
        "",
        "## Бөгелген тапсырмалар",
        *bullets(data["blocked"]),
    ]
    return "\n".join(lines)


def llm_report(facts: str, api_key: str, model: str) -> str:
    lowered = facts.lower()
    if any(word in lowered for word in FORBIDDEN_IN_PROMPT):
        raise ValueError("facts contain data that must not be sent to an external model")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    payload = {
        "contents": [{"parts": [{"text": PROMPT.format(facts=facts)}]}],
        "generationConfig": {"temperature": 0.2, "maxOutputTokens": 600},
    }
    response = httpx.post(url, params={"key": api_key}, json=payload, timeout=30)
    response.raise_for_status()
    return response.json()["candidates"][0]["content"]["parts"][0]["text"]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", default=os.getenv("GITHUB_REPOSITORY"))
    parser.add_argument("--out", default="reports/status.md")
    args = parser.parse_args()

    headers = {"Accept": "application/vnd.github+json"}
    if token := os.getenv("GITHUB_TOKEN"):
        headers["Authorization"] = f"Bearer {token}"
    now = datetime.utcnow()
    with httpx.Client(headers=headers, timeout=30) as client:
        data = collect(client, args.repo, now)

    report = template_report(data, now)
    api_key = os.getenv("GEMINI_API_KEY")
    if api_key:
        try:
            summary = llm_report(facts_text(data), api_key, os.getenv("GEMINI_MODEL", "gemini-2.5-flash-lite"))
            report += "\n\n## AI-түйіндеме (тексерілуі керек)\n\n" + summary
        except (httpx.HTTPError, KeyError, ValueError) as err:
            report += f"\n\n_AI-түйіндеме жасалмады: {err}_"

    path = Path(args.out)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(report, encoding="utf-8")
    print(report)


if __name__ == "__main__":
    main()
