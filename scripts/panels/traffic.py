# © Cyber_Lord. All rights reserved, see LICENSE. https://github.com/vladimir120307-droid
"""Daily views and visitors of all public repositories: one bright line, a cursor that reads it."""
import json
from collections import Counter
from datetime import date, datetime, timedelta, timezone

from .kit import C, ROOT, Panel, n, width


def step_for(v):
    return next((s for s in (50, 100, 200, 250, 500, 1000, 2000, 2500, 5000, 10000, 20000, 50000) if v / s <= 4.2), 100000)


def peaks(vals, k, gap):
    """The k highest days that are at least `gap` days apart."""
    got = []
    for i in sorted(range(len(vals)), key=lambda i: -vals[i]):
        if all(abs(i - j) >= gap for j in got):
            got.append(i)
        if len(got) == k:
            break
    return sorted(got)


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
    total = sum(views.values())
    out = []
    for small in (False, True):
        W, H = (440, 512) if small else (880, 440)
        p = Panel("traffic-s" if small else "traffic", W, H, f"{total:,} repository views since {first:%B %Y}", f"Visitors counted per day: {sum(people.values()):,}. {first} to {last}")
        p.space()
        y = p.head("Repository views", f"{total:,} views since {first:%B}.", "Every day across my public repositories, collected by a daily job.") + 44
        x0, x1, h = (52, W - 24, H - y - 76) if small else (70, W - 36, H - y - 46)
        X = lambda i: x0 + (x1 - x0) * i / (len(span) - 1)
        a, b = ([c.get(s.isoformat(), 0) for s in span] for c in (views, people))
        step = step_for(max(a))
        lim = max(a) * 1.06
        Y = lambda v: y + h - h * v / lim
        for t in range(0, int(lim) + 1, step):
            p.hair(f"M{x0} {n(Y(t))}H{n(x1)}", .16 if t == 0 else .07)
            p.text(x0 - 10, Y(t) + 4, f"{t:,}", 12 if small else 11, "ink3", "m", at="end")
        month = None
        for i, s in enumerate(span):
            if s.month != month:
                month = s.month
                if i:
                    p.hair(f"M{n(X(i))} {n(y)}V{n(y + h + 7)}", .09)
                if X(i) < x1 - 30:
                    p.caps(X(i) + (6 if i else 0), y + h + 22, f"{s:%b}", 12 if small else 11)
        la, lb = ("".join(f"{'ML'[i > 0]}{n(X(i))} {n(Y(v))}" for i, v in enumerate(q)) for q in (a, b))
        p.define('<linearGradient id="ar" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#cfdfff" stop-opacity=".20"/><stop offset="1" stop-color="#cfdfff" stop-opacity="0"/></linearGradient>')
        p += f'<path d="{la}L{n(x1)} {n(y + h)}L{x0} {n(y + h)}Z" fill="url(#ar)"/>'
        p.glow(lb, "green", 1.2, .85)
        p.glow(la, "white", 1.5)
        for i in peaks(a, 2 if small else 3, len(span) // (4 if small else 6)):
            x, top = X(i), Y(a[i])
            end = x > x1 - 90
            p.hair(f"M{n(x)} {n(top - 7)}V{n(top - 20)}", .5)
            p.dot(x, top, "white", 2.3)
            p.text(x + (4 if end else -4), top - 38, f"{a[i]:,}", 17, "ink", "l", at="end" if end else "start")
            p.caps(x + (4 if end else -4), top - 25, f"{span[i]:%b} {span[i].day}", 10.5 if small else 9.8, "ink2", at="end" if end else "start")
        # the cursor: one clock for the line and the two points that ride on the curves
        secs, keys = 18, ";".join(f"{i / (len(span) - 1):.4f}" for i in range(len(span)))
        p.define('<linearGradient id="cu" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".3" stop-color="#fff" stop-opacity=".55"/><stop offset="1" stop-color="#fff" stop-opacity=".1"/></linearGradient>')
        p += f'<rect x="-.5" y="{n(y - 6)}" width="1" height="{n(h + 6)}" fill="url(#cu)"><animate attributeName="x" from="{x0 - .5}" to="{n(x1 - .5)}" dur="{secs}s" repeatCount="indefinite"/></rect>'
        for q, c in ((b, "green"), (a, "white")):
            p += f'<g transform="translate({x0} {n(Y(q[0]))})">{p.star(0, 0, c, 2.6)}<animateTransform attributeName="transform" type="translate" values="{";".join(f"{n(X(i))} {n(Y(v))}" for i, v in enumerate(q))}" keyTimes="{keys}" dur="{secs}s" repeatCount="indefinite"/></g>'
        lx, ly = (x0, y + h + 52) if small else (x1, 61)
        for name, c in (("views", "white"), ("visitors", "green")) if small else (("visitors", "green"), ("views", "white")):
            wd = width(name.upper(), 11, "m", 90)
            if small:
                p.dot(lx + 3, ly - 4, c, 2.4)
                p.caps(lx + 14, ly, name, 11, "ink2")
                lx += wd + 40
            else:
                p.caps(lx, ly, name, 11, "ink2", at="end")
                p.dot(lx - wd - 11, ly - 4, c, 2.4)
                lx -= wd + 40
        out.append(p.save())
    return out
