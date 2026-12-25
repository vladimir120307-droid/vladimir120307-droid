"""Commits by hour on a 24 hour dial, with office hours of the cities my clients work in."""
import math

from .kit import C, Panel, n, width

HOME = 5
CITIES = [("New York", -5, "gold", "NY", 21), ("San Francisco", -8, "#ef5fa6", "SF", 3.2), ("London", 0, "#e9e0ff", "LDN", 18.6), ("Berlin", 1, "#3f8ff5", "BER", 16.5)]


def draw(d):
    hours, total = d["hours"], sum(d["hours"])
    share = []
    for name, off, c, tag, at in CITIES:
        start = (9 - off + HOME) % 24
        share.append((name, start, round(100 * sum(hours[(start + k) % 24] for k in range(8)) / total), c))
    best = max(share, key=lambda s: s[2])
    title = f"{best[2]}% of my commits land in {best[0]} office hours"
    sub = f"{total:,} commits by hour, my time (UTC+5). Arcs are 9:00 to 17:00 in each city, winter time."
    desc = "Commits by hour from midnight: " + ", ".join(map(str, hours)) + ". " + "; ".join(f"{a}: {s}% in office hours" for a, _, s, _ in share)
    out = []
    for small in (False, True):
        W, H = (440, 760) if small else (880, 392)
        p = Panel("clock-s" if small else "clock", W, H, title, desc)
        p.board()
        if small:
            y = p.head(title, sub)
            cx, cy, k = 220, y + 192, 1.08
        else:
            y = p.head(title, sub, room=400)
            cx, cy, k = 676, 196, 1.0
        r0, r1 = 46 * k, 112 * k
        pt = lambda r, h: (cx + r * math.sin(h * math.pi / 12), cy - r * math.cos(h * math.pi / 12))
        def arc(r, h0, h1):
            (a, b), (e, f) = pt(r, h0), pt(r, h1)
            return f"M{n(a)} {n(b)}A{n(r)} {n(r)} 0 {int(h1 - h0 > 12)} 1 {n(e)} {n(f)}"
        p += f'<circle cx="{cx}" cy="{n(cy)}" r="{n(178 * k)}" fill="{C["cell"]}" stroke="{C["trace"]}" stroke-width="1.5"/>'
        p.defs.append(f'<radialGradient id="sw" gradientUnits="userSpaceOnUse" cx="{cx}" cy="{n(cy)}" r="{n(140 * k)}"><stop offset=".3" stop-color="{C["data"]}" stop-opacity="0"/><stop offset="1" stop-color="{C["data"]}" stop-opacity=".34"/></radialGradient>')
        p.rule(f"@keyframes sweep{{to{{transform:rotate(360deg)}}}}.sweep{{transform-origin:{cx}px {n(cy)}px;animation:sweep 24s linear infinite}}")
        (ax, ay), (bx, by) = pt(140 * k, -2.2), pt(140 * k, 0)
        p += f'<g class="sweep"><path d="M{cx} {n(cy)}L{n(ax)} {n(ay)}A{n(140 * k)} {n(140 * k)} 0 0 1 {n(bx)} {n(by)}Z" fill="url(#sw)"/><path d="M{n(pt(r0, 0)[0])} {n(pt(r0, 0)[1])}L{n(bx)} {n(by)}" stroke="{C["data2"]}" stroke-width="1.6"/></g>'
        p += f'<circle cx="{cx}" cy="{n(cy)}" r="{n(r0 - 4)}" fill="none" stroke="{C["trace2"]}" stroke-width="1.5"/>'
        peak, d_all, d_top = max(hours), "", ""
        for h, v in enumerate(hours):
            if not v:
                continue
            r = r0 + (r1 - r0) * v / peak
            a, b = h + .12, h + .88
            (x0, y0), (x1, y1), (x2, y2), (x3, y3) = pt(r0, a), pt(r, a), pt(r, b), pt(r0, b)
            seg = f"M{n(x0)} {n(y0)}L{n(x1)} {n(y1)}A{n(r)} {n(r)} 0 0 1 {n(x2)} {n(y2)}L{n(x3)} {n(y3)}A{n(r0)} {n(r0)} 0 0 0 {n(x0)} {n(y0)}Z"
            d_all += seg
        p += f'<path d="{d_all}" fill="{C["data"]}"/>'
        for h in range(24):
            big = h % 3 == 0
            (a, b), (e, f) = pt(118 * k, h), pt((124 if big else 121) * k, h)
            p += f'<path d="M{n(a)} {n(b)}L{n(e)} {n(f)}" stroke="{C["silk3"]}" stroke-width="1.2"/>'
            if big:
                x, y1 = pt(133 * k, h)
                p.text(x, y1 + 4, str(h), 11.5 * (1.12 if small else 1), "silk2", at="middle")
        for i, (name, start, s, c) in enumerate(share):
            p += f'<path d="{arc((171 - i * 7.5) * k, start, start + 8)}" fill="none" stroke="{C.get(c, c)}" stroke-width="{n(4.4 * k)}" stroke-linecap="round"/>'
        for i, (_, _, c, tag, at) in enumerate(CITIES):
            x, y1 = pt((171 - i * 7.5) * k, at)
            w = width(tag, 10.5, "b") + 9
            p += f'<rect x="{n(x - w / 2)}" y="{n(y1 - 7.5)}" width="{n(w)}" height="15" rx="4" fill="{C.get(c, c)}"/>'
            p.text(x, y1 + 3.8, tag, 10.5, "mask0", "b", at="middle")
        p.text(cx, cy + 1, "my time", 11.5, "silk2", at="middle")
        p.text(cx, cy + 18, "UTC+5", 13, "silk", "b", at="middle")
        x, y, bw = (32, cy + 178 * k + 34, 376) if small else (40, y + 32, 380)
        for i, (name, start, s, c) in enumerate(share):
            yy = y + i * (60 if small else 58)
            p += f'<rect x="{x}" y="{n(yy - 10)}" width="12" height="12" rx="3" fill="{C.get(c, c)}"/>'
            p.text(x + 21, yy, name, 14.5, "silk", "b")
            p.text(x + 21 + 8.7 * len(name) + 10, yy, f"{start}:00 to {(start + 8) % 24}:00 here", 12, "silk2")
            p.text(x + bw, yy, f"{s}%", 15, "silk", "b", at="end")
            p += f'<rect x="{x}" y="{n(yy + 10)}" width="{bw}" height="8" rx="4" fill="{C["off"]}"/><rect x="{x}" y="{n(yy + 10)}" width="{n(bw * s / 100)}" height="8" rx="4" fill="{C["data"]}"/>'
        out.append(p.save())
    return out
