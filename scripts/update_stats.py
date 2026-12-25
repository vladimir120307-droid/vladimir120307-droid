#!/usr/bin/env python3
"""
Daily numbers for the profile page.

Collects languages, traffic, stars, release downloads, contributions and commit
times across every repository I own, keeps the history GitHub throws away after
14 days, and refreshes the generated blocks of README.md. Only totals are saved
for private repositories, never their names.

Run locally:  GH_TOKEN=<token> python scripts/update_stats.py
Then:         python scripts/draw.py
"""
from __future__ import annotations

import http.client
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HISTORY_FILE = ROOT / "data" / "traffic_history.json"
PROFILE_FILE = ROOT / "data" / "profile.json"
README_FILE = ROOT / "README.md"
USER = os.environ.get("GH_USER", "vladimir120307-droid")
NAMES = {"cyber_lord", "vladimir120307-droid"}
TOKEN = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
UTC_OFFSET = 5
API = "https://api.github.com"

# Average bytes per line, used to turn GitHub's byte counts into rough line counts.
BYTES_PER_LINE = {
    "Python": 35, "JavaScript": 30, "TypeScript": 32, "Rust": 35, "Go": 30, "C": 28, "C++": 30, "Java": 35,
    "Dart": 32, "C#": 35, "HTML": 50, "CSS": 35, "SCSS": 35, "Shell": 28, "Ruby": 28, "PHP": 35, "Swift": 35,
    "Kotlin": 35, "Vue": 35, "Svelte": 35, "Dockerfile": 30, "Makefile": 30, "Solidity": 35, "Lua": 28,
    "PowerShell": 35,
}


def call(url: str, body: dict | None = None) -> object:
    req = urllib.request.Request(
        url,
        data=json.dumps(body).encode() if body else None,
        headers={
            "Authorization": f"Bearer {TOKEN}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "profile-stats-bot",
        },
    )
    for attempt in range(4):
        wait = 2 ** attempt
        try:
            with urllib.request.urlopen(req, timeout=40) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            limited = e.code == 429 or e.code == 403 and b"rate limit" in e.read().lower()
            if e.code in (403, 404, 409, 451) and not limited:
                return None
            if attempt == 3 or e.code < 500 and not limited:
                raise
            if limited:  # an empty answer here would publish totals that are too small
                wait = min(int(e.headers.get("Retry-After") or 60), 300)
        except (OSError, http.client.HTTPException, json.JSONDecodeError):
            if attempt == 3:
                raise
        time.sleep(wait)
    return None


def api(path: str, **params) -> object:
    return call(API + path + ("?" + urllib.parse.urlencode(params) if params else ""))


def pages(path: str, limit: int = 10, **params) -> list:
    out = []
    for page in range(1, limit + 1):
        chunk = api(path, per_page=100, page=page, **params)
        if not chunk:
            break
        out += chunk
        if len(chunk) < 100:
            break
    return out


def mine(commit: dict) -> bool:
    login = ((commit.get("author") or {}).get("login") or "").lower()
    name = (commit["commit"]["author"].get("name") or "").lower()
    return login in NAMES or name in NAMES


def facts(repo: dict) -> dict:
    base = f"/repos/{repo['full_name']}"
    f = {
        "repo": repo,
        "languages": api(base + "/languages") or {},
        "times": [c["commit"]["author"]["date"] for c in pages(base + "/commits", 6) if mine(c)],
        "views": None, "clones": None, "downloads": 0,
    }
    if not repo["private"]:
        f["views"] = api(base + "/traffic/views")
        f["clones"] = api(base + "/traffic/clones")
        f["downloads"] = sum(a["download_count"] for r in pages(base + "/releases", 3) for a in r.get("assets", []))
    return f


def calendar() -> dict[str, int]:
    q = "query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}"
    r = call(API + "/graphql", {"query": q, "variables": {"u": USER}}) or {}
    user = (r.get("data") or {}).get("user")
    if not user:
        return {}
    weeks = user["contributionsCollection"]["contributionCalendar"]["weeks"]
    return {d["date"]: d["contributionCount"] for w in weeks for d in w["contributionDays"]}


def add_traffic(history: dict, repo: str, kind: str, payload: dict | None) -> None:
    if payload:
        bucket = history.setdefault(repo, {}).setdefault(kind, {})
        for row in payload.get(kind, []):
            bucket[row["timestamp"][:10]] = {"count": row.get("count", 0), "uniques": row.get("uniques", 0)}


def total(history: dict, kind: str, days: int | None = None) -> tuple[int, int]:
    since = (date.today() - timedelta(days=days)).isoformat() if days else ""
    rows = [v for kinds in history.values() for d, v in kinds.get(kind, {}).items() if d >= since]
    return sum(r["count"] for r in rows), sum(r["uniques"] for r in rows)


def short(n: int) -> str:
    return f"{n / 1e6:.1f}M" if n >= 1e6 else f"{n / 1e3:.1f}k" if n >= 1e3 else str(n)


def block(text: str, name: str, body: str) -> str:
    a, b = f"<!-- {name}:START -->", f"<!-- {name}:END -->"
    if a not in text or b not in text:
        return text
    return text.partition(a)[0] + f"{a}\n{body}\n{b}" + text.partition(b)[2]


def main() -> None:
    if not TOKEN:
        sys.exit("GH_TOKEN or GITHUB_TOKEN is required")
    history = json.loads(HISTORY_FILE.read_text(encoding="utf-8")) if HISTORY_FILE.exists() else {}
    old = json.loads(PROFILE_FILE.read_text(encoding="utf-8")) if PROFILE_FILE.exists() else {}

    repos = [r for r in pages("/user/repos", affiliation="owner") if not r["fork"] and not r["archived"]]
    if not repos:
        repos = [r for r in pages(f"/users/{USER}/repos") if not r["fork"] and not r["archived"]]
    with ThreadPoolExecutor(8) as ex:
        rows = list(ex.map(facts, repos))
    public = [f for f in rows if not f["repo"]["private"]]
    sees_private = len(public) < len(rows)

    known = {kinds["id"]: name for name, kinds in history.items() if "id" in kinds}
    for f in rows:
        repo = f["repo"]
        name = f"private/{repo['id']}" if repo["private"] else repo["full_name"]
        was = known.get(repo["id"], repo["full_name"])
        if was != name and was in history and name not in history:  # renamed or made private: move the numbers
            history[name] = history.pop(was)
        for kind in ("views", "clones"):
            add_traffic(history, name, kind, f[kind])
        if name in history:
            history[name]["id"] = repo["id"]
    HISTORY_FILE.write_text(json.dumps(history, indent=2, sort_keys=True, ensure_ascii=False), encoding="utf-8", newline="\n")

    size, used = Counter(), Counter()
    for f in rows:
        size.update(f["languages"])
        used.update(f["languages"].keys())
    hours, weekdays = [0] * 24, [0] * 7
    for f in rows:
        for t in f["times"]:
            d = datetime.fromisoformat(t.replace("Z", "+00:00")) + timedelta(hours=UTC_OFFSET)
            hours[d.hour] += 1
            weekdays[d.weekday()] += 1

    fresh = calendar()
    first = min(fresh, default=(date.today() - timedelta(days=370)).isoformat())
    days = {d: n for d, n in (old.get("days") or {}).items() if d >= first}
    for d, n in fresh.items():
        days[d] = max(n, days.get(d, 0))

    views, clones = total(history, "views"), total(history, "clones")
    p = {
        "updated": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M"),
        "repos": len(rows), "public": len(public),
        "lines": sum(round(b / BYTES_PER_LINE.get(k, 33)) for k, b in size.items()),
        "languages": [[k, b, used[k]] for k, b in size.most_common()],
        "stars": sum(f["repo"]["stargazers_count"] for f in rows),
        "forks": sum(f["repo"]["forks_count"] for f in rows),
        "downloads": sum(f["downloads"] for f in public),
        "views": views[0], "visitors": views[1], "clones": clones[0], "cloners": clones[1],
        "hours": hours, "weekdays": weekdays,
        "days": dict(sorted(days.items())),
        "projects": {
            f["repo"]["name"]: {"stars": f["repo"]["stargazers_count"], "language": f["repo"]["language"], "downloads": f["downloads"]}
            for f in sorted(public, key=lambda f: f["repo"]["name"].lower())
        },
    }
    if old and not sees_private:  # a token without access to private repositories must not shrink the totals
        for k in ("repos", "lines", "languages", "hours", "weekdays"):
            p[k] = old[k]
    PROFILE_FILE.write_text(json.dumps(p, indent=1, ensure_ascii=False), encoding="utf-8", newline="\n")

    recent = {k: total(history, k, 14) for k in ("views", "clones")}
    since = min(d for kinds in history.values() for d in kinds.get("views", {}))
    top = sorted(((sum(r["count"] for r in f["views"]["views"]), sum(r["uniques"] for r in f["views"]["views"]), f["repo"]["name"])
                  for f in public if f["views"] and f["views"].get("views")), reverse=True)[:5]
    table = [
        "<details>", "<summary><b>The same numbers as a table</b></summary>", "",
        "| Window | Views | Unique | Clones | Unique cloners |", "|---|---:|---:|---:|---:|",
        f"| Last 14 days | {recent['views'][0]:,} | {recent['views'][1]:,} | {recent['clones'][0]:,} | {recent['clones'][1]:,} |",
        f"| Since {since} | {views[0]:,} | {views[1]:,} | {clones[0]:,} | {clones[1]:,} |", "",
        "| Most viewed, last 14 days | Views | Unique |", "|---|---:|---:|",
        *[f"| [`{n}`](https://github.com/{USER}/{n}) | {c:,} | {u:,} |" for c, u, n in top if c], "",
        f"<sub>GitHub keeps traffic for 14 days only, so a daily job adds it up in <a href=\"data/traffic_history.json\"><code>data/traffic_history.json</code></a>. Unique visitors are counted per day. Updated {p['updated']} UTC.</sub>", "",
        "</details>",
    ]
    alt = (f"{p['repos']} projects on GitHub, about {short(p['lines'])} lines of code, {len(p['languages'])} languages, {p['stars']} stars, "
           f"{short(p['downloads'])} release downloads, {short(p['views'])} repository views, {short(p['clones'])} clones")
    text = README_FILE.read_text(encoding="utf-8")
    new = block(text, "STATS", "\n".join(table))
    new = re.sub(r'(src="img/panels/counters\.svg"[^>]*? alt=")[^"]*', lambda m: m.group(1) + alt, new)
    if new != text:
        README_FILE.write_text(new, encoding="utf-8", newline="\n")
    print(f"{p['repos']} repositories ({p['public']} public), {short(p['lines'])} lines, {len(p['languages'])} languages, "
          f"{p['stars']} stars, {sum(p['days'].values())} contributions, {sum(hours)} commits by hour")
    if public and not any(f["views"] for f in public):
        sys.exit("The token can't read traffic, nothing was added to the history today")


if __name__ == "__main__":
    main()
