# © Cyber_Lord. All rights reserved, see LICENSE. https://github.com/vladimir120307-droid
"""Commits by hour as a total eclipse, commits by weekday as seven lights on a horizon.

The corona is a 24 hour dial with midnight on top: a ray is as long as the commits of its hour.
The diamond on the ring marks the busiest one, and a light goes round the ring like the hand of a clock.
"""
import math

from .galaxy import Room, clouds, hide, radial
from .kit import Panel, n, width

DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


class Dial:
    """The black disc of radius R; rays are up to `long`. Hours go clockwise from the top."""

    def __init__(self, cx, cy, R, long):
        self.cx, self.cy, self.R, self.long = cx, cy, R, long

    def at(self, r, h):
        a = h * math.pi / 12
        return self.cx + r * math.sin(a), self.cy - r * math.cos(a)

    def arc(self, r, h0, h1):
        (x0, y0), (x1, y1) = self.at(r, h0), self.at(r, h1)
        return f"M{n(x0)} {n(y0)}A{n(r)} {n(r)} 0 0 1 {n(x1)} {n(y1)}"


def corona(p, e, hours):
    """24 streamers behind the disc: soft lights as long as the hour is busy, and the threads that run through them."""
    rnd, peak, k, steps = p.rnd, max(1, *hours), e.R / 74, 14
    radial(p, "so", (0, "#fff", .5), (.18, "#f6f8ff", .4), (.4, "#e8eeff", .2), (.65, "#dbe5ff", .06), (1, "#d6e2ff", 0))
    for c in range(1, steps + 1):                              # threads fade out at their own tips
        tip = e.R + e.long * c / steps
        lit = e.R / tip
        radial(p, f"t{c}", *((lit + (1 - lit) * q, "#eef3ff", o) for q, o in ((0, .5), (.35, .26), (.75, .09), (1, 0))), at=(e.cx, e.cy, tip))
    soft, threads = ["", "", ""], [{}, {}, {}]
    for h, v in enumerate(hours):
        if not v:
            continue
        s, mid = v / peak, h + .5
        L = e.long * s
        x, y = e.at(e.R - 2, mid)
        for across, along, o in ((58, .95 * L + 26, .3), (34, .62 * L + 20, .62), (19, .9 * L + 8, .55), (8, 1.12 * L + 5, .55), (3, 1.3 * L + 3, .5)):
            soft[h % 3] += f'<ellipse rx="{n(across * k * (.55 + .45 * s))}" ry="{n(along)}" transform="translate({n(x)} {n(y)})rotate({15 * mid:g})" opacity="{o * (.35 + .65 * s):.2g}"/>'
        for j in range(10 + round(32 * s)):                    # the first thread is the axis and has the true length
            a = 0 if j == 0 else max(-1.1, min(1.1, rnd.gauss(0, .4)))
            q = L * (1 if j == 0 else (1 - .55 * abs(a)) * rnd.uniform(.55, 1))
            b = a * rnd.uniform(.2, .7)
            (x0, y0), *rest = e.at(e.R - 1, mid + a), e.at(e.R + q * .34, mid + a * .98), e.at(e.R + q * .64, mid + b * 1.1), e.at(e.R + q, mid + b * .75)
            threads[rnd.randrange(3)].setdefault(max(1, min(steps, math.ceil(q / e.long * steps))), []).append(f"M{n(x0)} {n(y0)}c" + " ".join(f"{n(u - x0)} {n(w - y0)}" for u, w in rest))
    radial(p, "ha", (0, "#e8efff", 1), (.5, "#dbe5ff", .3), (1, "#d6e2ff", 0))
    p += f'<circle cx="{n(e.cx)}" cy="{n(e.cy)}" r="{n(e.R * 3.6)}" fill="url(#ha)" opacity=".11"/>'
    p.rule("@keyframes wa{0%,100%{opacity:1}50%{opacity:.5}}.wa{animation:wa ease-in-out infinite}")
    for i in range(3):
        p += f'<g class="wa" fill="url(#so)" style="animation-duration:{(9, 11, 13)[i]}s;animation-delay:-{(0, 4, 8)[i]}s">{soft[i]}</g>'
        p += f'<g class="wa" fill="none" stroke-width="{(.55, .75, .65)[i]}" style="animation-duration:{(7, 8, 10)[i]}s;animation-delay:-{(2, 5, 1)[i]}s">' + "".join(f'<path d="{"".join(t)}" stroke="url(#t{c})"/>' for c, t in sorted(threads[i].items())) + "</g>"


def moon(p, e, best):
    """The black disc, its burning rim, the diamond, and the light that goes round the ring in 24 seconds."""
    rim, mid, r = e.R + 26, best + .5, e.R + .5
    q = lambda r: r / rim
    radial(p, "ri", (q(e.R - 1.3), "#fff", 0), (q(e.R - .3), "#fff", 1), (q(e.R + .8), "#fff", 1), (q(e.R + 2), "#f4f7ff", .55), (q(e.R + 6), "#e2eaff", .19), (q(e.R + 13), "#dbe5ff", .055), (1, "#d6e2ff", 0))
    radial(p, "di", (0, "#fff", 1), (.1, "#fff", 1), (.17, "#fbfcff", .66), (.3, "#eef3ff", .3), (.55, "#dbe5ff", .08), (1, "#d6e2ff", 0))
    x, y = e.at(e.R + .6, mid)
    # the diamond flares up when the hand, an hour a second, comes by
    p.rule(f"@keyframes di{{0%{{opacity:.8}}2.5%{{opacity:1}}16%,93%{{opacity:.66}}100%{{opacity:.8}}}}.di{{animation:di 24s ease-in-out -{24 - mid:g}s infinite}}")
    p.rule("@keyframes go{from{opacity:1;transform:none}to{opacity:1;transform:rotate(360deg)}}.go{opacity:0;animation:go 24s linear infinite}")
    p += f'<g class="di" fill="url(#di)" transform="translate({n(x)} {n(y)})rotate({15 * mid:g})"><circle r="{n(e.R * 1.15)}"/><ellipse rx="3.2" ry="{n(e.long * 1.15)}"/></g>'
    hand = Dial(0, 0, e.R, 0)
    glow = "".join(f'<circle cx="{n(hand.at(e.R, -a)[0])}" cy="{n(hand.at(e.R, -a)[1])}" r="{n(e.R * s)}" opacity="{o}"/>' for a, s, o in ((.1, .46, .85), (.8, .38, .5), (1.6, .3, .3)))
    p += f'<g transform="translate({n(e.cx)} {n(e.cy)})"><g class="go" fill="url(#so)">{glow}</g></g>'
    p += f'<circle cx="{n(e.cx)}" cy="{n(e.cy)}" r="{n(e.R)}" fill="#000"/><circle cx="{n(e.cx)}" cy="{n(e.cy)}" r="{n(rim)}" fill="url(#ri)"/>'
    trail = "".join(f'<path d="{hand.arc(r, -a, 0)}" stroke-width="{w}" stroke-opacity="{o}"/>' for a, w, o in ((3.2, 1.6, .2), (2.3, 1.9, .24), (1.5, 2.2, .3), (.8, 2.6, .4), (.3, 3, .7)))
    swell = "".join(f'<path d="{e.arc(r, mid - a, mid + a)}" stroke-width="{w}" stroke-opacity="{o}"/>' for a, w, o in ((3.4, 1.6, .3), (2.5, 2.2, .3), (1.7, 2.8, .35), (1, 3.6, .45), (.5, 4.6, .6)))
    p += f'<g fill="none" stroke="#fff" stroke-linecap="round">{swell}<g transform="translate({n(e.cx)} {n(e.cy)})"><g class="go">{trail}</g></g></g>'
    p += f'<circle class="di" cx="{n(x)}" cy="{n(y)}" r="{n(e.R * .42)}" fill="url(#di)"/><circle cx="{n(x)}" cy="{n(y)}" r="{n(e.R * .043)}" fill="#fff"/>'


def pointers(x, y, a, b, w, h):
    """Places for a label past the point (x, y) of a ray that runs in the direction (a, b)."""
    for far in range(20, 92, 4):
        for turn in range(-120, 121, 15):
            c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
            u, v = a * c - b * s, a * s + b * c
            mx, my = x + u * far + math.copysign(w / 2, u) * min(1, abs(u) * 1.6), y + v * far + math.copysign(h / 2, v) * min(1, abs(v) * 1.6)
            yield far * .1 + abs(turn) * .02, (mx - w / 2, my - h / 2, mx + w / 2, my + h / 2), (mx, my, u, v, far)


def week(p, days, x0, step, base, tall, cap):
    """Seven lights on a horizon. One after another a spark climbs them."""
    top, day = max(1, *days), days.index(max(days))
    p.define('<linearGradient id="wl" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#fff" stop-opacity=".12"/><stop offset="1" stop-color="#fff"/></linearGradient>'
             '<linearGradient id="wr" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".3"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
             '<linearGradient id="wh"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".12" stop-color="#fff" stop-opacity=".22"/><stop offset=".88" stop-color="#fff" stop-opacity=".22"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>')
    p += f'<rect x="{n(x0 - step * .6)}" y="{base}" width="{n(7.2 * step)}" height="1" fill="url(#wh)"/>'
    p.rule("@keyframes up{0%{stroke-dashoffset:0;opacity:0}1.4%{opacity:1}18%,100%{stroke-dashoffset:-150;opacity:1}}.up{stroke:#fff;stroke-dashoffset:-150;animation:up 21s linear infinite}@keyframes fl{0%,11%{opacity:0}13%{opacity:1}27%,100%{opacity:0}}.fl{opacity:0;animation:fl 21s ease-out infinite}")
    for i, v in enumerate(days):
        x, h, lit = x0 + i * step, max(1, tall * v / top), i == day
        for w, o in ((10, .04), (5, .09), (1.2, 1)):
            p += (f'<rect x="{n(x - w / 2)}" y="{n(base - h)}" width="{w}" height="{n(h)}" fill="url(#wl)" opacity="{o * (1 if lit else .62):.2g}"/>'
                  f'<rect x="{n(x - w / 2)}" y="{base + 1}" width="{w}" height="15" fill="url(#wr)" opacity="{o * (1 if lit else .6):.2g}"/>')
        at = f'style="animation-delay:-{21 - 3 * i}s"'
        line = f'd="M{n(x)} {base}V{n(base - h)}" pathLength="100"'
        p += (f'<g class="up" {at}>' + "".join(f'<path {line} stroke-width="{w}" stroke-opacity="{o}" stroke-dasharray="0 {500 - q} {q} 0"/>' for q, w, o in ((44, 1.4, .25), (28, 1.5, .3), (13, 1.6, .5)))
              + "".join(f'<path {line} stroke-width="{w}" stroke-opacity="{o}" stroke-dasharray="0 500" stroke-linecap="round"/>' for w, o in ((10, .08), (6, .16), (2.8, 1))) + "</g>")
        p += f'<circle class="fl" {at} cx="{n(x)}" cy="{n(base - h)}" r="17" fill="url(#so)"/>'
        p.dot(x, base - h, "white", 2.4 if lit else 1.5, 1 if lit else .75)
        p.text(x, base - h - 11, f"{v:,}", 15, "ink" if lit else "ink2", "l", at="middle")
        p.caps(x, base + 33, DAYS[i][:3], cap, "ink" if lit else "ink3", at="middle")


def draw(d):
    hours, days = d["hours"], d["weekdays"]
    peak = max(1, *hours)
    best = max(range(24), key=lambda h: (hours[h], hours[h - 1] + hours[(h + 1) % 24]))      # of two equal hours the one in busier company
    title = f"{DAYS[days.index(max(days))]}, {({0: 'midnight', 12: 'noon'}).get(best, f'{best:02d}:00')}."
    sub = f"{sum(hours):,} commits, my time (UTC+5). A longer ray is a busier hour, a taller line is a busier day."
    desc = "Commits by hour from midnight: " + ", ".join(map(str, hours)) + ". Commits by weekday from Monday: " + ", ".join(map(str, days))
    name, count = f"{best:02d}:00", f"{hours[best]:,} commits"
    out = []
    for small in (False, True):
        W, H = (440, 648) if small else (880, 420)
        p = Panel("hours-s" if small else "hours", W, H, f"Busiest day, busiest hour: {title}", desc)
        e = Dial(220, 318, 62, 92) if small else Dial(636, 213, 74, 108)
        cap, size, row = (14, 22, (41, 59.7, 595, 56)) if small else (11, 20, (47, 50, 352, 112))
        up = cap * .72

        # places first: the dial, then the busiest hour, in the dark near the tip of its ray
        room = Room(W, H, [(*e.at(e.R + e.long * v / peak * q / 8, h + .5 + a), 3) for h, v in enumerate(hours) for q in range(9) for a in (-.3, 0, .3)], side=24, foot=10)
        x0, step, base, tall = row
        room.taken += [(0, 0, W if small else 420, 138), (0, base - tall - 32, x0 + 6 * step + 32, H)]
        dial = []
        for h in (0, 6, 12, 18):
            (x, y), w = e.at(e.R + e.long + (15 if small else 12), h), width("00", cap, "m", 90)
            y += up / 2
            dial.append((x, y, f"{h:02d}"))
            room.taken.append((x - w / 2 - 6, y - up - 6, x + w / 2 + 6, y + 6))
        w, h = max(width(name, size, "l"), width(count.upper(), cap, "m", 90)), size * .72 + 8 + up
        (x, y), (u, v) = e.at(e.R + e.long, best + .5), Dial(0, 0, 0, 0).at(1, best + .5)
        spot = room.best(pointers(x, y, u, v, w, h))

        p.space(clouds=False)
        hide(p, [(20, 24, W - 20 if small else 416, 134), (x0 - 18, base - tall - 30, x0 + 6 * step + 18, base + 38)] + [(a - 3, b - 3, c + 3, f + 3) for a, b, c, f in room.words + room.taken[2:6]])
        clouds(p, ((.1, .9), (.75, .1), (.9, .95)))
        p += '<g clip-path="url(#fr)">'
        corona(p, e, hours)
        moon(p, e, best)
        p += "</g>"
        for a, b, t in dial:
            p.caps(a, b, t, cap, "ink2", at="middle")
        if spot:
            mx, my, u, v, far = spot
            p.hair(f"M{n(x + u * 2)} {n(y + v * 2)}L{n(x + u * (far - 5))} {n(y + v * (far - 5))}", .5)
            at, x = ("end", mx + w / 2) if u < -.3 else ("start", mx - w / 2) if u > .3 else ("middle", mx)
            p.text(x, my - h / 2 + size * .72, name, size, "ink", "l", at=at)
            p.caps(x, my + h / 2, count, cap, "ink2", at=at)
        week(p, days, *row, cap)
        p.head("Busiest day, busiest hour", title, sub, room=None if small else 360, sign=False)
        p.caps(e.cx, e.cy - e.R * .26, "\u00a9 Cyber_Lord", 11.5 if small else 11, "ink2", at="middle")            # signed like the dial of a watch
        out.append(p.save())
    return out
