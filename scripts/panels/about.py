# © Cyber_Lord. All rights reserved, see LICENSE. https://github.com/vladimir120307-droid
"""About me, set like the opening words of a film: the text in deep space, the edge of a planet below it."""
from .kit import C, Panel, n, width, wrap
from .titles import clear, core, dots, halo, line, rim, spot

TEXT = [
    "I'm Cyber_Lord, an independent engineer with a lot of interesting projects of my own on GitHub: embedded firmware, automotive ECU work, binary reverse engineering, algorithmic trading, AI agents, DeFi, full-stack apps. 500K+ projects and counting.",
    "Pick anything below. There's something fun in every folder.",
    "From silicon to cloud, hex bytes to React components: I build what works.",
]
WHAT = [
    "Automotive ECU tuning, flashing, CAN / UDS / OBD-II",
    "Binary reverse engineering, firmware patching, Ghidra / IDA",
    "Algorithmic trading, HFT systems, DeFi bots",
    "Embedded firmware, ESP32 / STM32, low-latency RTOS",
    "Full-stack development, 7+ languages, FinTech",
    "Building systems from silicon to cloud",
]
EACH = 3                      # seconds per phrase


def even(t, limit, size, face):
    """Lines of about the same length: the narrowest column that needs no extra line."""
    k = len(wrap(t, limit, size, face))
    while len(wrap(t, limit - 4, size, face)) == k:
        limit -= 4
    return wrap(t, limit, size, face)


def draw(_):
    out = []
    for small in (False, True):
        W, H = (440, 522) if small else (880, 384)
        p = Panel("about" + "-s" * small, W, H, "About me", " ".join(TEXT))
        p.space(frame=False)
        mid = W / 2
        body, lead, room = (16, 26, 384) if small else (16.5, 28, 690)
        rows = []                                                                     # y, text, size, face, colour, how bright the list in it is
        y = 50 if small else 54
        i = 0
        lo, hi = TEXT[0].index(":") + 2, TEXT[0].index("apps.") + 5                   # the fields of work stand out
        for q in even(TEXT[0], room, body, "l"):
            rows.append((y, q, body, "l", (lo - i, hi - i)))
            i += len(q) + 1
            y += lead
        y += lead * (.45 if small else .4)
        for q in even(TEXT[1], room, body, "l"):
            rows.append((y, q, body, "l", (0, 0)))
            y += lead
        first, last = TEXT[2].split(": ")
        big, huge = (23, 42) if small else (27, 50)
        y += big * .8
        for q in even(first + ":", room, big, "u"):
            rows.append((y, q, big, "u", (0, 999)))
            y += big * 1.28
        y += huge * (.62 if small else .66)
        rows.append((y, last, huge, "u", (0, 999)))
        edge = y + (52 if small else 44)                                              # the planet
        R = 900 if small else 2300
        clear(p, 20, 20, W - 20, y + 16)
        p.define(f'<linearGradient id="ag"><stop offset="0" stop-color="#000"/><stop offset=".5" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient><mask id="am"><rect width="{W}" height="{H}" fill="url(#ag)"/></mask>')
        Y = lambda x: edge + (x - mid) ** 2 / (2 * R)
        limb = f"M0 {n(Y(0))}Q{n(mid)} {n(2 * edge - Y(0))} {W} {n(Y(W))}"
        air = spot(p, "air", mid, edge + R, R + 120, *((r, a) for r, a in ((0, 0), (R / (R + 120), .26), ((R + 9) / (R + 120), .10), ((R + 34) / (R + 120), .035), (1, 0))))
        p += f'<g clip-path="url(#fr)"><g mask="url(#am)"><rect width="{W}" height="{H}" fill="{air}"/></g><path d="{limb}V{H}H0Z" fill="{C["bg"]}"/>'
        p += f'<g mask="url(#am)">{line(limb, "white", 5, .10)}{line(limb, "white", 1.3, .8)}</g>'
        p.rule("@keyframes sun{from{transform:rotate(-4deg)}to{transform:rotate(4deg)}}.sun{animation:sun 46s ease-in-out infinite alternate}")
        p += f'<g transform="translate({n(mid)} {n(edge + R)})"><g class="sun"><g transform="translate(0 {n(-R)})">{halo(p, 0, 0, 170, 40, o=.8)}{halo(p, 0, 0, 230, 2.4)}{halo(p, 0, 0, 1.8, 27)}{core(p, 0, 0, 2.1, glow=8)}</g></g></g></g>'
        p.rule("@keyframes rd{0%,30%,100%{opacity:.8}12%{opacity:1}}.rd{animation:rd 20s ease-in-out infinite}")
        for j, (y, q, size, face, (a, b)) in enumerate(rows):
            track = -18 if face == "u" else 0
            x = mid - width(q, size, face, track) / 2
            a, b = max(0, min(a, len(q))), max(0, min(b, len(q)))
            at = f'class="rd" style="animation-delay:{n(j * 1.5 - 20)}s"' if face == "l" else ""
            for s, c in ((q[:a], "ink2"), (q[a:b], "ink"), (q[b:], "ink2")):
                if s:
                    end = s.endswith(".") and size == huge
                    p.text(x, y, s[:-1] if end else s, size, c, face, track=track, attrs=at)
                    x += width(s, size, face, track) + track * size / 1000
                    if end:                                                           # the full stop is a green light: it works
                        p += core(p, x - size * .115, y - size * .045, size * .055, "green", 9)
        cycle = EACH * len(WHAT)
        p.rule(f"@keyframes ph{{0%{{opacity:0}}2.6%,13.9%{{opacity:1}}16.6%,100%{{opacity:0}}}}.ph{{opacity:0;animation:ph {cycle}s linear infinite}}")
        size, y = (14, edge + 40) if small else (12, edge + 37)
        for j, q in enumerate(WHAT):
            lines = even(q.upper(), 400, size, "m") if small else [q.upper()]
            p += f'<g class="ph" style="animation-delay:{n(j * EACH - cycle)}s{";opacity:1" if j == 0 else ""}">' + "".join(p.t(mid, y + 20 * i + (10 if small and len(lines) == 1 else 0), s, size, "ink2", "m", "middle", 30 if small else 90) for i, s in enumerate(lines)) + "</g>"
        y = H - (18 if small else 20)
        X = lambda j: mid + (j - (len(WHAT) - 1) / 2) * 13
        p += line(dots([(X(j), y) for j in range(len(WHAT))]), "white", 2.6, .28)
        for j in range(len(WHAT)):
            p += f'<circle class="ph" cx="{n(X(j))}" cy="{n(y)}" r="1.7" fill="#fff" style="animation-delay:{n(j * EACH - cycle)}s{";opacity:1" if j == 0 else ""}"/>'
        rim(p)
        out.append(p.save())
    return out
