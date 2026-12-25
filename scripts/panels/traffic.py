"""Daily views and visitors of all public repositories on one scope screen."""
import json
from collections import Counter
from datetime import date, datetime, timedelta, timezone

from .kit import C, ROOT, Panel, n, width


def step_for(v):
    return next((s for s in (50, 100, 200, 250, 500, 1000, 2000, 2500, 5000, 10000, 20000, 50000) if v / s <= 4.2), 100000)


def draw(d):
    hist = json.loads((ROOT / "data" / "traffic_history.json").read_text(encoding="utf-8"))
    views, people = Counter(), Counter()
    for kinds in hist.values():
        for day, row in kinds.get("views", {}).items():
            views[day] += row["count"]
            people[day] += row["uniques"]
    first = date.fromisoformat(min(views))
    last = min(date.fromisoformat(max(views)), datetime.now(timezone.utc).date() - timedelta(days=1))  # today is not over yet
    span = [first + timedelta(days=i) for i in range((last - first).days + 1)]
    title = f"{sum(views.values()):,} repository views since {first:%B %Y}"
    sub = "A day at a time across my public repositories, collected by a daily job."
    out = []
    for small in (False, True):
        W, H = (440, 430) if small else (880, 348)
        p = Panel("traffic-s" if small else "traffic", W, H, title, f"Views {sum(views.values())}, visitors counted per day {sum(people.values())}, {first} to {last}")
        p.board()
        y = p.head(title, sub) + 22
        x0, x1, h = 60 if small else 78, W - (24 if small else 40), H - y - 48
        X = lambda i: x0 + (x1 - x0) * i / (len(span) - 1)
        rows = [("views", [views.get(s.isoformat(), 0) for s in span], C["data"]), ("visitors", [people.get(s.isoformat(), 0) for s in span], "#4bc98d")]
        peak = max(rows[0][1])
        step = step_for(peak)
        lim = -(-peak // step) * step
        Y = lambda v: y + h - h * v / lim
        p += f'<rect x="{x0}" y="{n(y)}" width="{n(x1 - x0)}" height="{n(h)}" rx="4" fill="{C["cell"]}"/>'
        for t in range(0, lim + 1, step):
            p += f'<path d="M{x0} {n(Y(t))}H{n(x1)}" stroke="{C["trace"]}"/>'
            p.text(x0 - 9, Y(t) + 4, f"{t:,}", 11.5, "silk2", at="end")
        lines = ["".join(f"{'ML'[i > 0]}{n(X(i))} {n(Y(v))}" for i, v in enumerate(vals)) for _, vals, _ in rows]
        p += f'<path d="{lines[0]}L{n(x1)} {n(y + h)}L{x0} {n(y + h)}Z" fill="{C["data"]}" fill-opacity=".12"/>'
        for (_, _, c), line in zip(rows, lines):
            p += f'<path d="{line}" fill="none" stroke="{c}" stroke-width="1.9" stroke-linejoin="round"/>'
        p.pulse(lines[0], 15, -4, w=2, dash=3)
        i = rows[0][1].index(peak)
        p += f'<circle cx="{n(X(i))}" cy="{n(Y(peak))}" r="4.5" fill="{C["gold"]}" stroke="{C["cell"]}" stroke-width="2"/>'
        left = X(i) > x1 - 150
        p.text(X(i) + (-11 if left else 11), Y(peak) + 5, f"{peak} on {span[i]:%b} {span[i].day}", 12.5, "silk", "b", at="end" if left else "start")
        lx = x1
        for name, _, c in rows[::-1]:
            lx -= width(name, 12.5)
            p.text(lx, y - 9, name, 12.5, "silk")
            p += f'<path d="M{n(lx - 24)} {n(y - 13)}h16" stroke="{c}" stroke-width="3" stroke-linecap="round"/>'
            lx -= 44
        month, free = None, 0
        for i, s in enumerate(span):
            if s.month != month:
                month = s.month
                if i and free < X(i) < x1 - 20:
                    p.text(X(i), y + h + 21, f"{s:%b}", 12, "silk2")
                    free = X(i) + 25
        out.append(p.save())
    return out
