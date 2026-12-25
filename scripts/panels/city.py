"""A year of contributions as a night city: one building a week, one lit window for each contribution.

The stars in the sky are the stars on my repositories, one for one.
"""
import random
from datetime import date, timedelta

from .kit import C, Panel, n, width

SHADES = ["#2f1a68", "#281558", "#35206f", "#241250"]


def weeks(days):
    out = {}
    for d, k in days.items():
        day = date.fromisoformat(d)
        start = day - timedelta(days=(day.weekday() + 1) % 7)
        out[start] = out.get(start, 0) + k
    rows = sorted(out.items())
    while rows and not rows[0][1]:
        rows.pop(0)
    return rows


def street(p, rows, x0, ground, pitch, rng, groups, room):
    """One row of buildings. Returns roof heights for placing stars."""
    roofs, bodies, lots, detail = [], ["", "", "", ""], "", ""
    floor = min(4.05, (room - 5) / max(1, -(-max(k for _, k in rows) // 4)))  # a very busy week gets lower floors, not a roof in the text
    ww, wh, gx, gy = min(2.5, (pitch - 7.1) / 4), floor * 2 / 3, 1.1, floor / 3
    bw = 4 * ww + 3 * gx + 2.6
    for i, (start, k) in enumerate(rows):
        x = x0 + i * pitch
        floors = -(-k // 4)
        h = floors * (wh + gy) + (5 if k else 0)
        roofs.append((x, ground - h))
        if not k:
            lots += f"M{n(x + bw / 2)} {ground}v-5"
            continue
        bodies[(i * 7 + k) % 4] += f"M{n(x)} {ground}v{n(-h)}h{n(bw)}v{n(h)}z"
        for w in range(k):
            fx, fy = w % 4, w // 4
            groups[rng.randrange(len(groups))].append(f"M{n(x + 1.3 + fx * (ww + gx))} {n(ground - 2.2 - fy * (wh + gy))}h{n(ww)}v-{n(wh)}h-{n(ww)}z")
        if k > 60:
            detail += f"M{n(x + bw / 2)} {n(ground - h)}v-10"
            p.rule("@keyframes bcn{0%,42%,100%{opacity:.15}8%,30%{opacity:1}}.bcn{animation:bcn 2.6s linear infinite}")
            p.beacons.append((x + bw / 2, ground - h - 10, i))
    for s, d in zip(SHADES, bodies):
        if d:
            p += f'<path d="{d}" fill="{s}"/>'
    p += f'<path d="{detail}" stroke="{C["silk3"]}" stroke-width="1.4"/><path d="{lots}" stroke="#2f7d5a" stroke-width="5" stroke-linecap="round"/>'
    return roofs, bw


def road(p, x0, x1, y, car, secs, back):
    p += f'<path d="M{x0} {y + 9}H{x1}" stroke="#0a0418" stroke-width="16"/><path d="M{x0 + 6} {y + 9}H{x1}" stroke="{C["silk3"]}" stroke-opacity=".55" stroke-width="1.3" stroke-dasharray="9 9"/><path d="M{x0} {y + .5}H{x1}" stroke="{C["trace2"]}" stroke-width="1.6"/>'
    a, b = (x1 + 30, x0 - 60) if back else (x0 - 60, x1 + 30)
    p.rule(f"@keyframes {car}{{from{{transform:translateX({a}px)}}to{{transform:translateX({b}px)}}}}.{car}{{animation:{car} {secs}s linear infinite}}")
    flip = "scale(-1 1)" if back else ""
    cy = y + (6.2 if back else 14.2)
    p += (f'<g class="{car}" style="transform:translateX({(x0 + x1) // 2}px)"><g transform="translate(0 {n(cy)}){flip}"><path d="M11-3L46-8V3.4L11 0Z" fill="#ffe9b0" fill-opacity=".28"/>'
          f'<path d="M-11 1.6V-1.8L-8-3.2L-5-6H2.4L6-3L11-1.8V1.6Z" fill="{C["gold"] if not back else C["data2"]}"/><path d="M-4.2-5.2H-.4V-3.1H-6.4ZM.8-5.2H2.1L4.6-3.1H.8Z" fill="{C["mask0"]}"/>'
          f'<circle cx="-6.2" cy="1.8" r="2" fill="#000"/><circle cx="6.2" cy="1.8" r="2" fill="#000"/><path d="M-11-1.2v1.6" stroke="#ff5a5a" stroke-width="1.8"/></g></g>')


def draw(d):
    rows = weeks(d["days"])
    total = sum(k for _, k in rows)
    big = max(rows, key=lambda r: r[1])
    title = f"{total:,} contributions in a year. Every lit window is one."
    sub = f"One building a week. The {d['stars']} stars in the sky are the stars on my repositories."
    desc = "Contributions by week: " + ", ".join(f"{s:%b %d} {k}" for s, k in rows)
    out = []
    for small in (False, True):
        W, H = (440, 640) if small else (880, 396)
        p = Panel("city-s" if small else "city", W, H, title, desc)
        p.beacons = []
        p.board(pour=False)
        p.defs.append('<radialGradient id="glow" cx=".5" cy="1" r=".8"><stop offset="0" stop-color="#7a3fd6" stop-opacity=".55"/><stop offset="1" stop-color="#7a3fd6" stop-opacity="0"/></radialGradient>'
                      f'<clipPath id="in"><rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="13"/></clipPath>')
        p += '<g clip-path="url(#in)">'
        rng = random.Random(7)
        groups = [[] for _ in range(7)]
        half = -(-len(rows) // 2)
        parts = [(rows[:half], 346), (rows[half:], 566)] if small else [(rows, 336)]
        pitch = (W - 68) / max(len(r) for r, _ in parts)
        skyline, labels = [], []
        for part, ground in parts:
            p += f'<rect x="0" y="{ground - 190}" width="{W}" height="190" fill="url(#glow)"/>'
            roofs, bw = street(p, part, 34, ground, pitch, rng, groups, {336: 246, 346: 210, 566: 166}[ground])
            skyline.append((roofs, ground))
            month = None
            for i, (s, k) in enumerate(part):
                m = s + timedelta(days=3)
                if m.month != month:
                    month = m.month
                    x = 34 + i * pitch
                    if x < W - 60 and not any(y == ground + 37 and x - a < 34 for a, y, _ in labels):
                        labels.append((x, ground + 37, f"{m:%b}"))
                if (s, k) == big:
                    note, x = f"{k} in one week", 34 + i * pitch + bw + 7
                    long = width(note, 13 if small else 12, "b")
                    labels.append((x if x + long < W - 10 else x - bw - 14 - long, roofs[i][1] + 9, note))
        p.rule("@keyframes tw{0%,86%,100%{opacity:1}92%{opacity:.35}}.w{animation:tw linear infinite}")
        for i, g in enumerate(groups):
            p += f'<path class="w" d="{"".join(g)}" fill="{C["gold"] if i % 3 else C["gold2"]}" style="animation-duration:{5 + i * 1.3:.1f}s;animation-delay:{-i * 2.1:.1f}s"/>'
        for x, y, i in p.beacons:
            p += f'<circle class="bcn" cx="{n(x)}" cy="{n(y)}" r="2.4" fill="#ff5a5a" style="animation-delay:{-i % 5 * .5}s"/>'
        for j, (part, ground) in enumerate(parts):
            road(p, 0, W, ground, f"ca{j}", 17 + 4 * j, False)
            road_back = Panel("x", 1, 1, "")  # only the oncoming car is added, the road is already there
            road_back.css = p.css
            road(road_back, 0, W, ground, f"cb{j}", 23 + 3 * j, True)
            p += road_back.out[-1]
        # Stars keep clear of the text and the roofs.
        roofs, ground = skyline[0]
        top = 96 if not small else 128
        sky, tries = [], 0
        while len(sky) < d["stars"] and tries < 20000:
            tries += 1
            x, y = rng.uniform(14, W - 14), rng.uniform(16, top + 128)
            text_right, text_low = (640, 74) if not small else (W, 122)
            if y < text_low and x < text_right or (x - (W - 78)) ** 2 + (y - 60) ** 2 < 900 and not small:
                continue
            if any(rx - 5 < x < rx + pitch + 4 and y > ry - 16 for rx, ry in roofs) or any((x - a) ** 2 + (y - b) ** 2 < 110 for a, b, _ in sky):
                continue
            if any(lx - 6 < x < lx + 128 and abs(y - ly) < 14 for lx, ly, s in labels if "week" in s) or y > ground - 60:
                continue
            sky.append((x, y, rng.choice([1, 1, 1.3, 1.7])))
        p.rule("@keyframes st{0%,100%{opacity:1}50%{opacity:.3}}.st{animation:st ease-in-out infinite}")
        for g in range(4):
            dots = "".join(f'<circle cx="{n(x)}" cy="{n(y)}" r="{r}"/>' for x, y, r in sky[g::4])
            p += f'<g class="st" fill="#fff" style="animation-duration:{3 + g * .9:.1f}s;animation-delay:{-g * 1.1:.1f}s">{dots}</g>'
        if not small:
            p += f'<path d="M{W - 86} 42a20 20 0 1 0 22 28a17 17 0 1 1-22-28z" fill="{C["gold2"]}"/>'
        p += "</g>"
        for x, y, s in labels:
            p.text(x, y, s, 13 if small else 12, "silk" if "week" in s else "silk2", "b" if "week" in s else "m")
        p.head(title, sub)
        if len(sky) < d["stars"]:
            print("city: room for only", len(sky), "stars")
        out.append(p.save())
    return out
