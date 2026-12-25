# © Cyber_Lord. All rights reserved, see LICENSE. https://github.com/vladimir120307-droid
"""Measured times from my projects on one logarithmic axis: a ray of light that runs into the depth, a gate at every power of ten."""
import math

from .kit import Panel, n, width, wrap
from .titles import clear, core, fade, halo, line, stops

ITEMS = [
    (3.9e-9, "3.9 ns", "push and pop on a lock-free queue", "Rust"),
    (21e-9, "21 ns", "decode one binary message", "Rust"),
    (275e-9, "275 ns", "cancel an order in the book", "Rust"),
    (505e-9, "505 ns", "match a limit order", "Rust"),
    (800e-9, "800 ns", "parse a live market data frame", "C++20"),
    (6e-6, "6 µs", "from socket to trading decision", "C++20"),
    (31e-3, "31 ms", "copy a trade to a follower", "Python"),
    (.5, "0.5 s", "from two pictures to the cuts", "Python"),
    (1.7, "1.7 s", "a killed kiosk page is back on screen", "C#"),
    (2.5, "2.5 s", "open a CAN log with 10 million frames", "Rust, WASM"),
]
GATES = {0: "1 ns", 3: "1 µs", 6: "1 ms", 9: "1 s"}
TITLE = "Nine orders of magnitude, all measured."
SUB = "Times from my own projects, from one queue operation to planning a sawmill cut."
T, FLY = 13, .80                 # seconds per flight, the part of them the light is on its way
# side (-1 above, 1 below), distance of the text from the ray, how it hangs on its line, where the explanation breaks
WIDE = [(-1, 90, "start", "push and pop on|a lock-free queue"), (1, 102, "start", "decode one|binary message"), (-1, 90, "end", "cancel an order|in the book"),
        (1, 97, "middle", "match a|limit order"), (-1, 104, "start", "parse a live market|data frame"), (1, 90, "start", "from socket to|trading decision"),
        (-1, 72, "end", "copy a trade|to a follower"), (1, 81, "end", "from two pictures|to the cuts"), (-1, 112, "middle", "a killed kiosk page|is back on screen"),
        (1, 181, "middle", "open a CAN log with|10 million frames")]


def tunnel(p, a, v, c, R, squash, end=10.35):
    """The ray from a towards the vanishing point v; returns where decade z is and how big things are there."""
    k = lambda z: c / (z + c)
    at = lambda z: (v[0] + (a[0] - v[0]) * k(z), v[1] + (a[1] - v[1]) * k(z))
    dx, dy = v[0] - a[0], v[1] - a[1]
    ln = math.hypot(dx, dy)
    ux, uy = dx / ln, dy / ln                                                         # along the ray; (uy, -ux) goes across it
    flat = abs(dx) > abs(dy)
    e = at(end)
    F = lambda key, *S, **q: fade(p, key, a[0] if flat else a[1], e[0] if flat else e[1], *S, up=not flat, **q)
    rail = F("rl", (0, .34), (1, .05))
    for g in (0, 50, 110, 180, 230, 290):                                             # the walls
        q = math.radians(g)
        s, t = R * squash * math.sin(q), R * math.cos(q)
        P = [(x + (ux * s + uy * t) * k(z), y + (uy * s - ux * t) * k(z)) for z in (0, end) for x, y in [at(z)]]
        p += line(f"M{n(P[0][0])} {n(P[0][1])}L{n(P[1][0])} {n(P[1][1])}", rail, .8)
    turn = math.degrees(math.atan2(uy, ux))
    p.define(f'<linearGradient id="gt" x1="0" y1="0" x2=".9" y2="1">{stops([(0, 1), (.5, .42), (1, .8)], "white")}</linearGradient>')
    for z in range(10, -1, -1):                                                       # the gates
        x, y = at(z)
        p += (f'<ellipse cx="{n(x)}" cy="{n(y)}" rx="{n(R * k(z) * squash)}" ry="{n(R * k(z))}" transform="rotate({turn:.2f} {n(x)} {n(y)})" fill="none" stroke="url(#gt)" '
              f'stroke-opacity="{(.95 if z in GATES else .36) * (.55 + .45 * k(z)):.2f}" stroke-width="{1.4 if z in GATES else .9}"/>')
    minor = ""
    for z in range(10):                                                               # 2 to 9 inside every decade
        for m in range(2, 10):
            x, y = at(z + math.log10(m))
            q = (9 if m == 5 else 6.5) * k(z + .5)
            minor += f"M{n(x + uy * 4 * k(z))} {n(y - ux * 4 * k(z))}l{n(uy * q)} {n(-ux * q)}"
    p += line(minor, F("mi", (0, .6), (1, .3)), .8)
    beam = F("ry", (0, 1), (.9, .75), (1, 0))
    w0, w1 = 1.5, 1.5 * k(end)
    for m, o in ((13, .018), (9.5, .024), (6.6, .035), (4.2, .055), (2.4, .11), (1, .72)):                            # the ray: thick here, thin there
        q = [(X + uy * w * m * s, Y - ux * w * m * s) for X, Y, w, s in ((*a, w0, 1), (*e, w1, 1), (*e, w1, -1), (*a, w0, -1))]
        p += f'<path d="M{"L".join(f"{n(x)} {n(y)}" for x, y in q)}Z" fill="{beam}"' + (f' fill-opacity="{o}"' if o < 1 else "") + "/>"
    p += halo(p, *a, 80) + (halo(p, *a, 130, 3) + halo(p, *a, 2.2, 84) if flat else halo(p, *a, 90, 2.4) + halo(p, *a, 1.8, 40)) + core(p, *a, 3, glow=5)
    # the flight: one move through all gates, every decade in the same time
    st = [(z / 2, at(z / 2), k(z / 2)) for z in range(21)]
    kf = "".join(f"{100 * FLY * z / 10:.1f}%{{transform:translate({n(x)}px,{n(y)}px) scale({s:.3f});opacity:{0 if z in (0, 10) else 1}}}" for z, (x, y), s in st)
    p.rule(f"@keyframes go{{{kf}100%{{transform:translate({n(e[0])}px,{n(e[1])}px) scale(.4);opacity:0}}}}.go{{animation:go {T}s linear infinite}}")
    tail = fade(p, "tl", 0, -92 * (ux if flat else uy), (0, 1), (1, 0), up=not flat)
    p += f'<g class="go" opacity="0">{line(f"M0 0L{n(-92 * ux)} {n(-92 * uy)}", tail, 13, .10)}{line(f"M0 0L{n(-92 * ux)} {n(-92 * uy)}", tail, 7.5, .25)}{line(f"M0 0L{n(-92 * ux)} {n(-92 * uy)}", tail, 4.2)}{halo(p, 0, 0, 74)}{halo(p, 0, 0, 34)}{core(p, 0, 0, 4.4, glow=5)}</g>'
    p.rule(f"@keyframes hit{{0%{{opacity:0}}1.2%{{opacity:1}}13%,100%{{opacity:0}}}}.hit{{opacity:0;animation:hit {T}s linear infinite}}")
    return at, k


def wide(p):
    W, a = p.w, (60, 324)
    at, k = tunnel(p, a, (1400, 132), 7.56, 64, .30)
    for (v, big, _, _), (side, far, hang, text) in zip(ITEMS, WIDE):
        z = math.log10(v) + 9
        x, y = at(z)
        size = 25 + 20 * (k(z) - k(10)) / (1 - k(10))
        far *= .45 + .55 * k(z)
        yv = y - far - 20 if side < 0 else y + far + size * .5
        lead = f"M{n(x)} {n(y - 7)}V{n(yv + 40)}" if side < 0 else f"M{n(x)} {n(y + 7)}V{n(yv - size * .71 - 9)}"
        p += line(lead, "white", 1, .34) + core(p, x, y, 1.5 + 1.5 * k(z), glow=6)
        p += f'<g class="hit" style="animation-delay:{n(FLY * T * z / 10 - T)}s">{halo(p, x, y, 46 * k(z) + 12, c="green")}{line(lead, "green", 1.5)}{core(p, x, y, 1.5 + 1.8 * k(z), "green", 4)}</g>'
        o = {"start": -2, "middle": 0, "end": 2}[hang]
        ww = max(width(big, size, "u", -18), *(width(q, 12.5) for q in text.split("|")))
        bx = x - ww * {"start": 0, "middle": .5, "end": 1}[hang]
        clear(p, bx - 8, yv - size * .8, bx + ww + 8, yv + 42)
        p.text(x + o - (size * .05 if hang == "start" else 0), yv, big, size, "ink", "u", at=hang, track=-18)
        for i, q in enumerate(text.split("|")):
            p.text(x + o, yv + 18 + 16 * i, q, 12.5, "ink2", at=hang)
    for z, name in GATES.items():
        x, y = at(z)
        if z == 9:                                                                    # two lines go down beside this gate
            clear(p, x - 40, y - 60, x + 10, y - 24)
            p.text(x - 14, y - 64 * k(z) - 8, name, 11, "ink3", "m", at="middle", track=40)
        else:
            clear(p, x, y + 64 * k(z), x + 48, y + 64 * k(z) + 22)
            p.text(x + 7 * k(z), y + 64 * k(z) + 15, name, 11, "ink3", "m", track=40)


def tall(p, top):
    a, x0, R = (101, top + 34), 177, 37
    H = p.h
    c = 34
    end = H - 56
    at, k = tunnel(p, a, (a[0] + 14, a[1] + (end - a[1]) * (10 + c) / 10), c, R, .30, 10.3)
    y0, step = top + 40, (H - 62 - top - 40) / 9
    for i, (v, big, what, _) in enumerate(ITEMS):
        z = math.log10(v) + 9
        x, y = at(z)
        ly = y0 + i * step
        size = 33 - 5 * i / 9
        d = f"M{n(x)} {n(y)}C{n(x + 52)} {n(y)} {n(x0 - 58)} {n(ly - 11)} {n(x0 - 12)} {n(ly - 11)}"
        st = fade(p, f"s{i}", x, x0 - 12, (0, .95), (1, .30))
        p += line(d, st, 1, .75) + core(p, x, y, 2.4, glow=6)
        p += f'<g class="hit" style="animation-delay:{n(FLY * T * z / 10 - T)}s">{halo(p, x, y, 36, c="green")}{line(d, "green", 4.4, .16)}{line(d, "green", 1.5)}{core(p, x, y, 2.6, "green", 4)}</g>'
        p.text(x0 - size * .05, ly, big, size, "ink", "u", track=-18)
        clear(p, x0 - 8, ly - 28, p.w, ly + 24)
        for j, q in enumerate(wrap(what, p.w - x0 - 16, 14)):
            p.text(x0, ly + 19 + 17 * j, q, 14, "ink2")
    for z, name in GATES.items():
        x, y = at(z)
        clear(p, 0, y - 16, x - R * k(z), y + 12)
        p.text(x - R * k(z) - 7, y + 5, name, 14, "ink3", "m", at="end", track=-30)


def draw(_):
    desc = "; ".join(f"{b}: {c} ({d})" for _, b, c, d in ITEMS)
    out = []
    for small in (False, True):
        p = Panel("ruler" + "-s" * small, 440 if small else 880, 990 if small else 464, TITLE.rstrip("."), desc)
        p.space()
        if small:
            clear(p, 0, 20, 440, 150)
            p.caps(24, 38, "Measured times", 12)
            p.sign(440 - 24, 38)
            for i, q in enumerate(("Nine orders of magnitude,", "all measured.")):
                p.text(22.7, 70 + 31 * i, q, 27, "ink", "u", track=-18)
            for i, q in enumerate(wrap(SUB, 392, 14)):
                p.text(24, 126 + 19 * i, q, 14, "ink2")
            tall(p, 160)
        else:
            clear(p, 20, 30, 560, 124)
            p.head("Measured times", TITLE, SUB)
            wide(p)
        out.append(p.save())
    return out
