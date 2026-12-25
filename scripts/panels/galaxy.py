# © Cyber_Lord. All rights reserved, see LICENSE. https://github.com/vladimir120307-droid
"""A year of contributions as a spiral galaxy seen at an angle.

One star is one day, on a single spiral that leaves the core a year ago and ends today. The
specks round a star are its contributions. The faint arms behind the days only turn.
"""
import math
from datetime import date

from .kit import C, MARK, Panel, n, width

TAU = 2 * math.pi
SIGNED = {False: (.80, 1.02), True: (.80, 1.05)}              # where the name lies on the empty arm, as shares of the radius


class Disc:
    """A logarithmic spiral on a tilted disc. t runs from 0 at the core to 1 at the rim."""

    def __init__(self, cx, cy, R, r0, turns, tilt, lean, end):
        self.cx, self.cy, self.R, self.r0, self.tilt, self.lean, self.end = cx, cy, R, r0, tilt, lean, math.radians(end)
        self.b = math.log(R / r0) / (TAU * turns)
        self.c, self.s = math.cos(math.radians(lean)), math.sin(math.radians(lean))

    def screen(self, u, v, z=0):
        y = v * self.tilt - z
        return self.cx + u * self.c - y * self.s, self.cy + u * self.s + y * self.c

    def radius(self, x, y):
        """How far a point of the picture is from the core in the plane, 1 at the rim."""
        x, y = x - self.cx, y - self.cy
        return math.hypot(x * self.c + y * self.s, (y * self.c - x * self.s) / self.tilt) / self.R

    def angle(self, r):
        return self.end - math.log(self.R / r) / self.b

    def at(self, t, k=1.0, z=0):
        """The point of the spiral at t; k moves it off the line, as a share of its radius."""
        r = self.r0 + (self.R - self.r0) * t
        a = self.angle(r)
        return self.screen(r * k * math.cos(a), r * k * math.sin(a), z)


class Room:
    """Finds a dark, free place for a label. lights: (x, y, brightness)."""

    def __init__(self, w, h, lights, side=16, foot=26):
        self.w, self.h, self.side, self.lights, self.taken, self.words = w - side, h - foot, side, lights, [], []

    def cost(self, x0, y0, x1, y1):
        if x0 < self.side or y0 < 16 or x1 > self.w or y1 > self.h or any(x0 < c and a < x1 and y0 < d and b < y1 for a, b, c, d in self.taken):
            return math.inf
        return sum(q for x, y, q in self.lights if x0 - 4 < x < x1 + 4 and y0 - 4 < y < y1 + 4)

    def best(self, options, limit=math.inf):
        """options: (extra cost, box, answer). Takes the box of the cheapest one and returns its answer, or None if all are too bright."""
        cost, _, box, answer = min(((extra + self.cost(*box), i, box, answer) for i, (extra, box, answer) in enumerate(options)), default=(math.inf, 0, 0, 0))
        if cost >= limit:
            return None
        self.words.append(box)
        self.taken.append((box[0] - 8, box[1] - 7, box[2] + 8, box[3] + 7))
        return answer


def specks(points, k=1):
    """Many round dots as one short path: relative whole numbers, in 1/k of a unit."""
    out, px, py = [], 0, 0
    for x, y in points:
        x, y = round(x * k), round(y * k)
        out.append(f"m{x - px}{'' if y < py else ' '}{y - py}h0")
        px, py = x, y
    return "".join(out)


def smooth(pts):
    """A smooth curve through the points."""
    d = f"M{n(pts[0][0])} {n(pts[0][1])}"
    for i in range(len(pts) - 1):
        a, b, c, e = pts[max(0, i - 1)], pts[i], pts[i + 1], pts[min(len(pts) - 1, i + 2)]
        d += "C" + " ".join(f"{n(x)} {n(y)}" for x, y in ((b[0] + (c[0] - a[0]) / 6, b[1] + (c[1] - a[1]) / 6), (c[0] - (e[0] - b[0]) / 6, c[1] - (e[1] - b[1]) / 6), c))
    return d


def radial(p, name, *stops, at=None):
    """A radial gradient of (offset, color, opacity). at: (x, y, r) in units of the picture."""
    where = f' gradientUnits="userSpaceOnUse" cx="{n(at[0])}" cy="{n(at[1])}" r="{n(at[2])}"' if at else ""
    p.define(f'<radialGradient id="{name}"{where}>' + "".join(f'<stop offset="{o:.3g}" stop-color="{c}"' + (f' stop-opacity="{a:g}"' if a < 1 else "") + "/>" for o, c, a in stops) + "</radialGradient>")


def hide(p, boxes):
    """Takes the stars away behind words. For right after space(clouds=False)."""
    p += '<path d="' + "".join(f"M{n(max(3, a))} {n(max(3, b))}H{n(min(p.w - 3, c))}V{n(min(p.h - 3, d))}H{n(max(3, a))}Z" for a, b, c, d in boxes) + f'" fill="{C["bg"]}"/>'


def clouds(p, spots):
    """The faint clouds of space(), at chosen places (shares of the picture)."""
    radial(p, "cl", (0, "#b9c8e6", .085), (.55, "#b9c8e6", .03), (1, "#b9c8e6", 0))
    p += '<g fill="url(#cl)" clip-path="url(#fr)">' + "".join(f'<ellipse cx="{n(x * p.w)}" cy="{n(y * p.h)}" rx="{n(.42 * p.w)}" ry="{n(.4 * p.h)}"/>' for x, y in spots) + "</g>"


# ---- the arms that turn --------------------------------------------------------------
def lane(g, r0, r1, k, w):
    """A dark band along the inner side of an arm, pointed at both ends. w is its half width as a share of the radius."""
    sides = [], []
    for j in range(41):
        r = g.R * (r0 + (r1 - r0) * j / 40)
        a, h = g.angle(r), w * math.sin(math.pi * j / 40) ** .7
        for side, q in zip(sides, (r * (k + h), r * (k - h))):
            side.append(f"{round(q * math.cos(a))} {round(q * math.sin(a))}")
    return "M" + "L".join(sides[0] + sides[1][::-1]) + "Z"


def dust(g, rnd, count):
    """Dust of one arm and half of the thin disc round it; the other half is the same path turned by 180 degrees."""
    dots = []
    while len(dots) < count:
        kind, r = rnd.random(), g.R * rnd.gammavariate(2.3, .2)
        if not .03 * g.R < r < 1.2 * g.R:
            continue
        if kind < .42:                                       # the arm itself
            q, a = r * (1 + rnd.gauss(0, .07)), g.angle(r)
            dots.append((q * math.cos(a), q * math.sin(a)))
        elif kind < .47:                                     # a feather that leaves the arm at a steeper angle
            a, slope, long = g.angle(r) + rnd.gauss(0, .2), rnd.uniform(.35, .8), rnd.uniform(.12, .3)
            for _ in range(rnd.randint(9, 20)):
                s = rnd.gauss(.1, long)
                q = r * math.exp(s * slope) * (1 + rnd.gauss(0, .012))
                if q < 1.25 * g.R:
                    dots.append((q * math.cos(a + s), q * math.sin(a + s)))
        else:                                                # between the arms
            a = rnd.uniform(0, math.pi)
            dots.append((r * math.cos(a), r * math.sin(a)))
    rnd.shuffle(dots)
    return dots


def arms(p, g, k):
    """Defines one arm twice: its dust (du) and its glow with a dark lane (gl)."""
    rnd = p.rnd
    p.rule(".d{fill:none;stroke:#e6edff;stroke-linecap:round;vector-effect:non-scaling-stroke}")
    dots = dust(g, rnd, 1900 if p.small else 3000)
    cut, paths = [0, int(len(dots) * .6), int(len(dots) * .91), len(dots)], ""
    for (i, j), w, o in zip(zip(cut, cut[1:]), (.75, 1.05, 1.5), (.38, .56, .85)):
        part = sorted(dots[i:j], key=lambda s: (int((math.atan2(s[1], s[0]) + math.pi) * 9), math.hypot(*s)))   # neighbors follow each other: short numbers
        paths += f'<path class="d" d="{specks(part)}" stroke-width="{w * (.8 if p.small else 1):.3g}" stroke-opacity="{o}"/>'
    p.define(f'<g id="du">{paths}</g>')
    radial(p, "bl", (0, "#e2eaff", .135), (.25, "#dce5ff", .1), (.5, "#d6e0fd", .043), (.75, "#d0dcfa", .01), (1, "#d0dcfa", 0))
    soft, r = "", g.R * .1
    while r < g.R * 1.16:
        a = g.angle(r)
        soft += f'<circle cx="{round(r * math.cos(a))}" cy="{round(r * math.sin(a))}" r="{round(k * 14 + r * .21)}" opacity="{min(1, (1.2 - r / g.R) * 1.9) * rnd.uniform(.8, 1):.2g}"/>'
        r *= 1.026
    lanes = "".join(f'<path d="{lane(g, a, b, .86, w)}" fill="{C["bg"]}" fill-opacity="{o}"/>' for a, b, w, o in ((.2, 1, .1, .09), (.24, .97, .075, .1), (.28, .93, .052, .11), (.33, .88, .03, .12)))
    p.define(f'<g id="gl"><g fill="url(#bl)">{soft}</g>{lanes}</g>')


def disc(p, g, k, words):
    """Dust, glow and core. No speck is left behind the words."""
    plane = f'<g transform="translate({g.cx} {g.cy})rotate({g.lean})scale(1 {g.tilt})">'
    turning = lambda name: f'{plane}<g class="turn"><use href="#{name}"/><use href="#{name}" transform="rotate(180)"/></g></g>'
    p.rule("@keyframes turn{to{transform:rotate(-360deg)}}.turn{animation:turn 480s linear infinite}")
    radial(p, "ha", (0, "#dfe8ff", .32), (.25, "#d3defa", .12), (.6, "#c3d0ee", .036), (1, "#c3d0ee", 0))
    radial(p, "co", (0, "#fff", 1), (.09, "#fbfcff", .74), (.22, "#edf2ff", .38), (.48, "#dbe5ff", .12), (1, "#d0dcfa", 0))
    radial(p, "bk", (0, C["bg"], 1), (.72, C["bg"], .92), (1, C["bg"], 0))
    p += turning("du")
    p += '<g fill="url(#bk)">' + "".join(f'<ellipse cx="{n((a + c) / 2)}" cy="{n((b + e) / 2)}" rx="{n((c - a) * .62 + 8)}" ry="{n((e - b) * .62 + 8)}"/>' for a, b, c, e in words) + "</g>"
    clouds(p, ((.16, .3), (.95, .12), (.72, 1)))
    p += f'{plane}<circle r="{n(g.R * 1.2)}" fill="url(#ha)"/></g>' + turning("gl")
    p += f'<g transform="translate({g.cx} {g.cy})rotate({g.lean})" fill="url(#co)"><ellipse rx="{n(150 * k)}" ry="{n(94 * k)}"/><ellipse rx="{n(38 * k)}" ry="{n(28 * k)}"/></g>'


# ---- places for labels -----------------------------------------------------------------
def beside(x, y, w, h, far):
    """Boxes round a point: below, above, at the corners and at the sides."""
    for i, (a, b) in enumerate(((0, 1), (0, -1), (1, -1), (-1, -1), (1, 1), (-1, 1), (1, 0), (-1, 0))):
        for e in (0, 5, 10, 16):
            u, v = x + a * (far + e + w / 2 if not b else 6 + e + w / 2), y + b * (far + e + h / 2 if not a else 6 + e + h / 2)
            yield i * .2 + e * .1, (u - w / 2, v - h / 2, u + w / 2, v + h / 2), (u - w / 2, v + h / 2)


def flags(g, x, y, w, h, lim):
    """A hairline straight up or down from a star, long enough to leave the galaxy, with the words at its end."""
    for way in (-1, 1):
        across = 0                                             # how much of the bright inner disc the line has to cross
        for long in range(40, lim, 6):
            end = y + way * long
            across += max(0, .62 - g.radius(x, end)) * 6
            y0 = end if way < 0 else end - h
            inside = max(0, 1.04 - min(g.radius(x, y0 + h * q) for q in (0, .5, 1)))
            for side in (1, -1):
                x0 = x + 9 if side > 0 else x - 9 - w
                yield long * .04 + across + inside * 60 + (side < 0) * 2, (x0, y0, x0 + w, y0 + h), (x0, y0, end, side)


def meridians(g, t, w, h, gap):
    """A hairline across the arm at t, with a name at its outer or inner end."""
    (x, y), (x1, y1) = g.at(t), g.at(t, 1.05)
    q = math.hypot(x1 - x, y1 - y)
    a, b = (x1 - x) / q, (y1 - y) / q
    for way in (1, -1):
        for e in range(0, 34, 3):
            far = gap + e + abs(a) * w / 2 + abs(b) * h / 2
            edge = far - 5 - min(w / 2 / max(abs(a), .01), h / 2 / max(abs(b), .01))
            for side in (0, -.35, .35, -.7, .7, -1.1, 1.1):        # the name may slide along the arm a little
                slide = side * (abs(b) * w + abs(a) * h) / 2
                u, v = x + way * a * far - b * slide, y + way * b * far + a * slide
                yield (e * .1 + (way < 0) * 2 + abs(side) * 1.5, (u - w / 2, v - h / 2, u + w / 2, v + h / 2),
                       (u - w / 2, v + h / 2, x - way * a * 10, y - way * b * 10, x + way * a * edge, y + way * b * edge))


# ---- the picture ---------------------------------------------------------------------
def draw(d):
    days = [(date.fromisoformat(k), v) for k, v in sorted(d["days"].items())]
    last, total = len(days) - 1, sum(v for _, v in days)
    top = max(range(len(days)), key=lambda i: days[i][1])
    active = sorted(v for _, v in days if v) or [1]
    full = max(4, active[int(len(active) * .93)])               # a strong day; one record must not dim the rest
    share = min(1, 2400 / max(1, total))                        # a speck is a contribution until there are too many for one file
    title, sub = f"{total:,} contributions.", "A bright star is a busy day. The green one is today."
    out = []
    for small in (False, True):
        W, H = (440, 620) if small else (880, 600)
        g = Disc(222, 384, 268, 9, 3, .5, -56, 6) if small else Disc(452, 352, 412, 13, 3, .46, -19, 4)
        k = g.R / 412
        p = Panel("galaxy-s" if small else "galaxy", W, H, f"{total:,} contributions in the last year, one star a day",
                  f"{days[0][0]} to {days[-1][0]}. Busiest day: {days[top][0]} with {days[top][1]}")
        rnd = p.rnd
        head = (20, 24, 420, 116) if small else (24, 28, 50 + max(width(title, 30, "u", -18), width(sub, 13.5)), 118)
        p.space(stars=1.2, clouds=False)
        hide(p, [head])
        arms(p, g, k)

        # where the days are, then the labels, which look for a dark place between them
        motes, quiet, stars, now = [], [], [], g.at(1)
        for i, (day, v) in enumerate(days):
            t = i / last
            x, y = g.at(t, 1 + rnd.gauss(0, .032), rnd.gauss(0, 1.4 * k)) if i < last else now
            if v:
                stars.append((x, y, min(1.5, math.sqrt(v / full)), i))
                motes += [g.at(min(1, max(0, t + rnd.gauss(0, .007))), 1 + rnd.gauss(0, .055), rnd.gauss(0, 2)) for _ in range(math.ceil(v * share))]
            else:
                quiet.append((x, y))
        best = sorted(stars, key=lambda s: -days[s[3]][1])[:4]
        rays = [(x + a * q + b * e, y + b * q + a * e, 3) for x, y in [now] + [s[:2] for s in best] for q in range(4, 27, 2) for e in (-4, 0, 4) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))]
        core = [(*g.screen(g.R * r * math.cos(a), g.R * r * math.sin(a)), 5 - 19 * r) for r in (0, .04, .08, .12, .16, .2, .24) for a in (TAU * j / 16 for j in range(16))]
        room = Room(W, H, core + [(x, y, .5) for x, y in motes] + [(x, y, 1.5 + 3 * s) for x, y, s, _ in stars] + [(x, y, .3) for x, y in quiet] + rays)
        room.taken.append((0, 0, 440, 132) if small else (0, 0, head[2] + 12, 122))
        lo, hi = SIGNED[small]
        arm = [g.screen(r * math.cos(g.angle(r) + math.pi), r * math.sin(g.angle(r) + math.pi)) for r in (g.R * (hi - (hi - lo) * j / 60) for j in range(61))]
        room.taken += [(x - 8, y - 12, x + 8, y + 6) for x, y in arm[8:54:2]]             # no label over the name
        cap, ns = (14, 34) if small else (11, 32)
        up = cap * .72
        today = room.best(beside(*now, width("TODAY", cap, "m", 90), up, 15))
        num, when = f"{days[top][1]:,}", f"{days[top][0]:%b} {days[top][0].day}".upper()
        fw, fh = max(width(num, ns, "u", -20), width(when, cap, "m", 90)), ns * .72 + 8 + up
        tx, ty = next((s[:2] for s in best if s[3] == top), now)
        clear = lambda end: not any(abs(x - tx) < 10 and min(ty, end) < y + 6 and y - 12 < max(ty, end) for x, y in arm[8:54:2])      # nor the line of the flag
        flag = room.best(f for f in flags(g, tx, ty, fw, fh, H) if clear(f[2][2])) if best else None
        if flag:
            room.taken.append((tx - 5, min(ty, flag[2]), tx + 5, max(ty, flag[2])))
        months = []
        for i, (day, _) in enumerate(days):
            if day.day == 1 and last - i > 5 and g.r0 + (g.R - g.r0) * i / last > g.R * .17:      # the first weeks are inside the core
                name = f"{day:%b}".upper()
                got = room.best(meridians(g, i / last, width(name, cap, "m", 90), up, 15), 12)
                if got:
                    months.append((name, *got))
        motes = [(x, y) for x, y in motes if not any(a - 3 < x < c + 3 and b - 3 < y < e + 3 for a, b, c, e in room.words)]

        p += '<g clip-path="url(#fr)">'
        disc(p, g, k, room.words)

        # the days
        p.define(f'<path id="ln" d="{smooth([g.at(j / 72) for j in range(73)])}" pathLength="100"/>')
        p += '<g fill="none" stroke="#dfe8ff">' + "".join(f'<use href="#ln" stroke-width="{n(w * k)}" stroke-opacity="{o}"/>' for w, o in ((34, .014), (20, .018), (9, .022))) + "</g>"
        radial(p, "dy", (0, "#eef3ff", .6), (.2, "#e4ecff", .2), (.55, "#d6e2ff", .055), (1, "#d6e2ff", 0))
        p += '<g fill="url(#dy)">' + "".join(f'<circle cx="{n(x)}" cy="{n(y)}" r="{n((4 + 20 * s) * (.8 if small else 1))}" opacity="{min(1, .35 + .6 * s):.2g}"/>' for x, y, s, _ in stars) + "</g>"
        sizes = {}
        for x, y, s, i in stars:
            if i < last:
                sizes.setdefault(min(5, int(s * 4)), []).append((x, y))
        p += f'<g fill="none" stroke="#fff" stroke-linecap="round" transform="scale(.1)"><path d="{specks(motes, 10)}" stroke-width="7.5" stroke-opacity=".5"/><path d="{specks(quiet, 10)}" stroke-width="9" stroke-opacity=".3"/>'
        for q in sorted(sizes):
            p += f'<path d="{specks(sizes[q], 10)}" stroke-width="{n(11 + q * 5)}"/>'
        p += "</g>"
        p.define('<g id="sp" fill="none" stroke-width=".7"><path d="M-26 0h52M0-26v52" stroke-opacity=".16"/><path d="M-15 0h30M0-15v30" stroke-opacity=".3"/><path d="M-7 0h14M0-7v14" stroke-opacity=".5"/></g>')
        p += '<g stroke="#fff">' + "".join(f'<use href="#sp" x="{n(x)}" y="{n(y)}"/>' for x, y, _, i in best if i < last) + "</g>"

        # a light leaves the core and travels the year; when it reaches today, the green star answers
        cyc, hit = 26, 68                                      # seconds, and the percentage of them at which it arrives
        p.rule(f"@keyframes run{{0%{{stroke-dashoffset:0}}{hit}%{{stroke-dashoffset:-100}}{hit * 1.12:.1f}%,100%{{stroke-dashoffset:-112}}}}.run{{fill:none;stroke:#fff;stroke-dashoffset:1;animation:run {cyc}s linear infinite}}")
        tail = "".join(f'<use href="#ln" stroke-width="{w}" stroke-opacity="{o}" stroke-dasharray="0 {500 - q:g} {q:g} 0"/>' for q, w, o in
                       ((10, 1.3, .07), (8.4, 1.3, .08), (6.8, 1.4, .1), (5.3, 1.4, .12), (3.9, 1.5, .14), (2.7, 1.6, .17), (1.6, 1.7, .22), (.8, 1.8, .3), (4.6, 5, .035), (2.6, 6, .05), (1.2, 7, .06)))
        tip = "".join(f'<use href="#ln" stroke-width="{w}" stroke-opacity="{o}" stroke-dasharray="0 500" stroke-linecap="round"/>' for w, o in ((20, .035), (12, .08), (7, .16), (2.8, 1)))
        p += f'<g class="run">{tail}{tip}</g></g>'
        p.rule(f"@keyframes hi{{0%,{hit - .8}%{{opacity:0}}{hit + 1}%{{opacity:1}}{hit + 24}%,100%{{opacity:0}}}}.hi{{opacity:0;animation:hi {cyc}s ease-out infinite}}@keyframes br{{0%,100%{{opacity:1}}50%{{opacity:.6}}}}.br{{animation:br 5s ease-in-out infinite}}")
        radial(p, "gn", (0, "#fff", 1), (.07, "#e9fff6", 1), (.13, C["green"], .95), (.24, C["green"], .42), (.5, C["green"], .12), (1, C["green"], 0))
        x, y = n(now[0]), n(now[1])
        p += f'<use href="#sp" x="{x}" y="{y}" stroke="{C["green"]}"/><g fill="url(#gn)"><circle class="hi" cx="{x}" cy="{y}" r="58"/><circle cx="{x}" cy="{y}" r="20"/><circle class="br" cx="{x}" cy="{y}" r="32"/></g>'

        # the words
        for name, x, y, a, b, u, v in months:
            p.hair(f"M{n(a)} {n(b)}L{n(u)} {n(v)}", .3)
            p.caps(x, y, name, cap, "ink2")
        if flag:
            x0, y0, end, side = flag
            at, x0 = ("start", x0) if side > 0 else ("end", x0 + fw)
            p.hair(f"M{n(tx)} {n(ty + math.copysign(6, end - ty))}V{n(end)}", .45)
            p.text(x0 - (1.5 if side > 0 else 0), y0 + ns * .72, num, ns, "ink", "u", at=at, track=-20)
            p.caps(x0, y0 + fh, when, cap, "ink2", at=at)
        if today:
            p.caps(*today, "TODAY", cap, "ink")
        p.head("The last year", title, sub, sign=False)
        p.along(arm, MARK, 12.5 if small else 12, "ink2", .75)
        out.append(p.save())
    return out
