"""The contribution calendar as an instrument cluster: active days, the streak now, the longest one."""
import math
from datetime import date

from .kit import C, Panel, n


def runs(days):
    """(length, first day, last day) of the current run and of the longest one."""
    items = sorted(days.items())
    if items and not items[-1][1]:
        items = items[:-1]  # today is not over yet
    best, cur, start = (0, "", ""), 0, ""
    for d, v in items:
        start = start if cur and v else d
        cur = cur + 1 if v else 0
        if cur > best[0]:
            best = (cur, start, d)
    return (cur, start, items[-1][0] if items else ""), best


def day(s):
    d = date.fromisoformat(s)
    return f"{d:%b} {d.day}"


def gauge(p, i, cx, cy, r, v, top, marks, big, label, note):
    ang = lambda x: -135 + 270 * min(x, top) / top
    pt = lambda q, a: (cx + q * math.sin(math.radians(a)), cy - q * math.cos(math.radians(a)))
    def arc(q, a, b):
        (x0, y0), (x1, y1) = pt(q, a), pt(q, b)
        return f"M{n(x0)} {n(y0)}A{n(q)} {n(q)} 0 {int(b - a > 180)} 1 {n(x1)} {n(y1)}"
    p += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{C["cell"]}" stroke="{C["trace"]}" stroke-width="1.5"/>'
    for a, b, c in ((-135, 135, C["off"]), (-135, ang(v), C["data"])):
        p += f'<path d="{arc(r - 10, a, b)}" fill="none" stroke="{c}" stroke-width="7" stroke-linecap="round"/>'
    for k in range(25):
        a = -135 + 270 * k / 24
        (x0, y0), (x1, y1) = pt(r - 18, a), pt(r - (24 if k % 6 == 0 else 21), a)
        p += f'<path d="M{n(x0)} {n(y0)}L{n(x1)} {n(y1)}" stroke="{C["silk3"]}" stroke-width="1.3"/>'
    for m in marks:
        x, y = pt(r - 35, ang(m))
        p.text(x, y + 4, str(m), 10.5, "silk2", at="middle")
    p.rule(f"@keyframes g{i}{{0%{{transform:rotate(-135deg)}}5%{{transform:rotate(135deg)}}11%,97%{{transform:rotate({n(ang(v))}deg)}}100%{{transform:rotate(-135deg)}}}}"
           f".g{i}{{transform-origin:{cx}px {cy}px;transform:rotate({n(ang(v))}deg);animation:g{i} 14s ease-in-out infinite}}")
    p += f'<path class="g{i}" d="M{cx - 3} {cy + 9}L{cx - .8} {cy - r + 24}H{cx + .8}L{cx + 3} {cy + 9}Z" fill="{C["gold"]}"/><circle cx="{cx}" cy="{cy}" r="7" fill="{C["mask2"]}" stroke="{C["gold"]}" stroke-width="2.4"/>'
    p.text(cx, cy + r * .6, big, 27, "silk", "d", at="middle")
    p.text(cx, cy + r * .6 + 17, label, 11.5, "silk2", at="middle")
    p.text(cx, cy + r + 21, note, 12, "silk2", at="middle")


def draw(d):
    days = d["days"]
    active = sum(1 for v in days.values() if v)
    (cur, since, _), (best, a, b) = runs(days)
    title = f"{active} active days in a year, {best} of them in a row"
    sub = "The contribution calendar again, read like a dashboard."
    desc = f"Current streak {cur} days, longest streak {best} days from {a} to {b}, {active} active days in the last year"
    top = max(30, math.ceil(max(best, 1) * 1.2 / 15) * 15)
    out = []
    for small in (False, True):
        W, H = (440, 566) if small else (880, 342)
        p = Panel("cluster-s" if small else "cluster", W, H, title, desc)
        p.board()
        y = p.head(title, sub)
        (cx, cy, r), left, right = ((220, 222, 104), (118, 442, 84), (322, 442, 84)) if small else ((440, 200, 106), (168, 210, 88), (712, 210, 88))
        gauge(p, 1, *left, active, 365, (0, 90, 180, 270, 365), str(active), "active days", "of the last 365")
        gauge(p, 2, *right, best, top, (0, top // 3, top * 2 // 3, top), str(best), "longest run", f"{day(a)} to {day(b)}" if best else "")
        p += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{C["cell"]}" stroke="{C["trace2"]}" stroke-width="1.5"/>'
        share = 100 * cur / max(best, 1)
        p.rule("@keyframes ring{0%{stroke-dashoffset:var(--s)}12%,97%{stroke-dashoffset:0}100%{stroke-dashoffset:var(--s)}}.ring{animation:ring 14s ease-in-out infinite}")
        p += f'<circle cx="{cx}" cy="{cy}" r="{r - 12}" fill="none" stroke="{C["off"]}" stroke-width="9"/>'
        if cur:
            p += (f'<circle class="ring" cx="{cx}" cy="{cy}" r="{r - 12}" fill="none" stroke="{C["gold"]}" stroke-width="9" stroke-linecap="round" pathLength="100" '
                  f'stroke-dasharray="{n(share)} 200" transform="rotate(-90 {cx} {cy})" style="--s:{n(share)}"/>')
        p.rule(f"@keyframes fl{{0%,100%{{transform:scale(1)}}30%{{transform:scale(.94,1.08)}}60%{{transform:scale(1.05,.94)}}}}.fl{{transform-origin:{cx}px {cy - 22}px;animation:fl .9s ease-in-out infinite}}.f2{{animation-duration:.7s}}")
        p += f'<g transform="translate({cx} {cy - 22})"><g transform="translate({-cx} {-(cy - 22)})">'
        for cls, k, c in (("fl", 1, "#ff7a3c"), ("fl f2", .56, C["gold2"])):
            p += f'<g class="{cls}"><path transform="translate({cx} {cy - 22})scale({k})" d="M0 0C-17 0-23-13-19-25C-17-19-13-17-10-18C-13-31-5-43 5-50C4-41 9-37 14-30C21-20 20 0 0 0Z" fill="{c}"/></g>'
        p += "</g></g>"
        p.text(cx, cy + 27, str(cur), 48, "silk", "d", at="middle")
        p.text(cx, cy + 47, "day so far" if cur == 1 else "days in a row now", 11.5, "silk2", at="middle")
        p.text(cx, cy + r + 21, f"since {day(since)}" if cur else "the next one starts here", 12, "silk2", at="middle")
        out.append(p.save())
    return out
