"""Measured times from my projects on one logarithmic axis."""
import math

from .kit import C, Panel, n, width, wrap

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
TICKS = ["1 ns", "10", "100", "1 µs", "10", "100", "1 ms", "10", "100", "1 s", "10 s"]


def draw(_):
    title = "Nine orders of magnitude, all measured"
    sub = "Times from my own projects, from one queue operation to planning a sawmill cut."
    desc = "; ".join(f"{b}: {c} ({d})" for _, b, c, d in ITEMS)
    p = Panel("ruler", 880, 412, title, desc)
    p.board()
    y0 = p.head(title, sub) + 24
    x0, dec, ax = 50, 77.5, 358
    X = lambda v: x0 + (math.log10(v) + 9) * dec
    T = 9
    p.rule(f"@keyframes on{{0%,13%,100%{{opacity:0}}3%{{opacity:1}}}}.on{{opacity:0;animation:on {T}s linear infinite}}")
    p += f'<path d="M{x0 - 14} {ax}H{n(x0 + 10 * dec + 14)}" stroke="{C["trace2"]}" stroke-width="3" stroke-linecap="round"/>'
    minor = "".join(f"M{n(x0 + (k + math.log10(m)) * dec)} {ax}v5" for k in range(10) for m in range(2, 10))
    major = "".join(f"M{n(x0 + k * dec)} {ax}v11" for k in range(11))
    p += f'<path d="{minor}" stroke="{C["silk3"]}" stroke-opacity=".6"/><path d="{major}" stroke="{C["silk2"]}" stroke-width="1.6"/>'
    for k, t in enumerate(TICKS):
        p.text(x0 + k * dec, ax + 27, t, 12, "silk2", at="middle")
    left = ITEMS[:6]
    right = ITEMS[6:][::-1]
    for side, items in ((1, left), (-1, right)):
        for r, (v, big, what, lang) in enumerate(items):
            row = r + 1 if side > 0 else r if v > .1 else 7  # rows are chosen so that no label crosses a stem
            x, y = X(v), y0 + row * 31
            p += f'<path d="M{n(x)} {ax}V{n(y - 4)}H{n(x + side * 9)}" fill="none" stroke="{C["trace2"]}" stroke-width="1.6"/>'
            p += f'<path class="on" d="M{n(x)} {ax}V{n(y - 4)}H{n(x + side * 9)}" fill="none" stroke="{C["gold2"]}" stroke-width="2.4" style="animation-delay:{n(T * (x - x0) / (10 * dec) - T)}s"/>'
            p += f'<circle cx="{n(x)}" cy="{ax}" r="5" fill="{C["gold"]}" stroke="{C["mask"]}" stroke-width="2"/>'
            tx = x + side * 15
            if side > 0:
                w = p_t(p, tx, y, big, 17)
                p.text(tx + w + 9, y - .5, what, 12, "silk")
            else:
                w = width(big, 17, "d")
                p_t(p, tx - w, y, big, 17)
                p.text(tx - w - 9, y - .5, what, 12, "silk", at="end")
    p.pulse(f"M{x0 - 14} {ax}H{n(x0 + 10 * dec + 14)}", T, -T, dash=4)
    a = p.save()

    p = Panel("ruler-s", 440, 724, title, desc)
    p.board()
    top = p.head(title, sub) + 14
    ax, dec = 66, (724 - 40 - top) / 10
    Y = lambda v: top + (math.log10(v) + 9) * dec
    p += f'<path d="M{ax} {n(top - 8)}V{n(top + 10 * dec + 8)}" stroke="{C["trace2"]}" stroke-width="3" stroke-linecap="round"/>'
    for k, t in enumerate(TICKS):
        p += f'<path d="M{ax} {n(top + k * dec)}h-8" stroke="{C["silk2"]}" stroke-width="1.6"/>'
        p.text(ax - 13, top + k * dec + 4, t, 12, "silk2", at="end")
    ys, last = [], -99
    for v, *_ in ITEMS:
        last = max(Y(v), last + 47)
        ys.append(last)
    over = ys[-1] + 22 - (top + 10 * dec + 8)
    for i in range(len(ys) - 1, -1, -1):
        cap = ys[-1] - over if i == len(ys) - 1 else ys[i + 1] - 47
        if over > 0:
            ys[i] = min(ys[i], cap)
    p.rule(f"@keyframes on{{0%,13%,100%{{opacity:0}}3%{{opacity:1}}}}.on{{opacity:0;animation:on {T}s linear infinite}}")
    for (v, big, what, lang), y in zip(ITEMS, ys):
        d = f"M{ax} {n(Y(v))}L{ax + 22} {n(y)}H{ax + 30}"
        p += f'<path d="{d}" fill="none" stroke="{C["trace2"]}" stroke-width="1.6"/><path class="on" d="{d}" fill="none" stroke="{C["gold2"]}" stroke-width="2.4" style="animation-delay:{n(T * (Y(v) - top) / (10 * dec) - T)}s"/>'
        p += f'<circle cx="{ax}" cy="{n(Y(v))}" r="5" fill="{C["gold"]}" stroke="{C["mask"]}" stroke-width="2"/>'
        p_t(p, ax + 36, y - 2, big, 19)
        p.text(ax + 36, y + 15, what, 13, "silk")
    p.pulse(f"M{ax} {n(top - 8)}V{n(top + 10 * dec + 8)}", T, -T, dash=4)
    return a, p.save()


def p_t(p, x, y, s, size):
    p.text(x, y, s, size, "gold", "d")
    return width(s, size, "d")
