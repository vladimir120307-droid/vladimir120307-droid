"""The top of the page: the name routed as gold copper, signals in on the left, products out on the right."""
from .kit import C, Panel, n, width

# Letters as strokes on a grid, y up, with 45 degree corners like a routed board.
LETTERS = {
    "C": (5, ["5,6.6 5,7 4,8 1,8 0,7 0,1 1,0 4,0 5,1 5,1.4"]),
    "y": (4, ["0,5 0,1 1,0 4,0", "4,5 4,-2 3,-3 0.4,-3"]),
    "b": (4, ["0,8 0,0 3,0 4,1 4,4 3,5 0,5"]),
    "e": (4, ["0,2.5 4,2.5 4,4 3,5 1,5 0,4 0,1 1,0 3.8,0"]),
    "r": (2.9, ["0,0 0,5", "0,3.6 1.4,5 2.9,5"]),
    "_": (4, ["0,-0.9 4,-0.9"]),
    "L": (4.1, ["0,8 0,0 4.1,0"]),
    "o": (4, ["2,0 3,0 4,1 4,4 3,5 1,5 0,4 0,1 1,0 2,0"]),
    "d": (4, ["4,8 4,0 1,0 0,1 0,4 1,5 4,5"]),
}
VIAS = {"C": [(5, 6.6), (5, 1.4)], "y": [(0, 5), (4, 5), (.4, -3)], "b": [(0, 8)], "e": [(3.8, 0)], "r": [(0, 0), (2.9, 5)], "_": [(0, -.9), (4, -.9)],
        "L": [(0, 8), (4.1, 0)], "o": [], "d": [(4, 8)]}
NAME, GAP = "Cyber_Lord", 1.75
LINES = [
    ("Automotive ECU tuning", "CAN, UDS, K-Line"), ("Reverse engineering", "Ghidra, IDA, ARM"),
    ("Embedded firmware", "ESP32, STM32, FreeRTOS"), ("Algorithmic trading", "C++20, Rust, Python"),
    ("Machine vision", "from camera to PLC"), ("3D and CAD on the web", "WebGL, WebAssembly"),
    ("Mobile and desktop", "Flutter, Kotlin, Qt, WPF"), ("Backends", "FastAPI, gRPC, PostgreSQL"),
    ("AI", "PyTorch, local models, MCP"), ("Blockchain", "Solana programs, EVM, DeFi"),
    ("Full stack", "from silicon to cloud"),
]
SLOT = 2.8


def name(p, x0, base, u, period, xa, xb):
    pos, x = [], x0
    for ch in NAME:
        w, strokes = LETTERS[ch]
        d = "".join("M" + "L".join(f"{n(x + float(a) * u)} {n(base - float(b) * u)}" for a, b in (q.split(",") for q in s.split())) for s in strokes)
        pos.append((ch, x, w * u, d))
        x += (w + GAP) * u
    whole = "".join(d for *_, d in pos)
    p.defs.append(f'<linearGradient id="au" gradientUnits="userSpaceOnUse" x1="0" y1="{n(base - 8 * u)}" x2="0" y2="{n(base + 3 * u)}">'
                  f'<stop offset="0" stop-color="#ffe3a0"/><stop offset=".45" stop-color="{C["gold"]}"/><stop offset="1" stop-color="#cf8f2a"/></linearGradient>')
    p += f'<g fill="none" stroke-linecap="round" stroke-linejoin="round"><path d="{whole}" stroke="{C["mask0"]}" stroke-width="{n(u * 2.15)}"/>'
    p += f'<path d="{whole}" stroke="url(#au)" stroke-width="{n(u * 1.26)}"/><path d="{whole}" stroke="#fff6dc" stroke-opacity=".55" stroke-width="{n(u * .16)}" transform="translate({n(-u * .3)} {n(-u * .3)})"/>'
    p.rule("@keyframes lit{0%,11%,100%{opacity:0}3.5%{opacity:.95}}.l{opacity:0;animation:lit linear infinite}")
    for ch, lx, lw, d in pos:
        at = period * (lx + lw / 2 - xa) / (xb - xa)
        p += f'<path class="l" d="{d}" stroke="#fffaf0" stroke-width="{n(u * 1.0)}" style="animation-duration:{period}s;animation-delay:{n(at - period)}s"/>'
    p += "</g>"
    for ch, lx, lw, d in pos:
        for vx, vy in VIAS[ch]:
            p += f'<circle cx="{n(lx + vx * u)}" cy="{n(base - vy * u)}" r="{n(u * .3)}" fill="{C["mask0"]}"/>'


def total(u):
    return (sum(LETTERS[c][0] for c in NAME) + GAP * (len(NAME) - 1)) * u


def bus(p, ys, xa, xb, ea, eb, label_a=None, label_b=None):
    """Traces from the left edge pads, squeezed into a bus behind the name, out to the right edge pads."""
    paths = []
    for i, y in enumerate(ys):
        ya, yb = ea[i], eb[i]
        d = f"M{n(xa)} {n(ya)}H{n(xa + 30 + (abs(ys[-1] - ea[-1]) - abs(y - ya)))}L{n(xa + 30 + abs(ys[-1] - ea[-1]))} {n(y)}"
        d += f"H{n(xb - 30 - abs(ys[-1] - eb[-1]))}L{n(xb - 30 - (abs(ys[-1] - eb[-1]) - abs(y - yb)))} {n(yb)}H{n(xb)}"
        paths.append(d)
    p += f'<path d="{"".join(paths)}" fill="none" stroke="{C["trace2"]}" stroke-opacity=".75" stroke-width="3" stroke-linejoin="round"/>'
    return paths


def oled(p, x, y, w, h, size, two):
    p += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="#0d1430" stroke="#33407e"/>'
    for i in range(4):
        p += f'<circle cx="{x + 13}" cy="{n(y + h * (i + 1) / 5)}" r="2.6" fill="{C["mask0"]}" stroke="{C["gold"]}" stroke-width="1.6"/>'
    sx, sy, sw, sh = x + 26, y + 6, w - 34, h - 12
    p += f'<rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" rx="3" fill="#04030c"/>'
    p.defs.append(f'<clipPath id="ol"><rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" rx="3"/></clipPath>')
    k, loop = len(LINES), SLOT * len(LINES)
    pc = 100 / k
    p.rule(f"@keyframes slot{{0%,{pc:.3f}%{{opacity:1}}{pc + .01:.3f}%,100%{{opacity:0}}}}.s{{opacity:0;animation:slot {n(loop)}s linear infinite}}.s0{{opacity:1}}")
    p += '<g clip-path="url(#ol)">'
    for i, (a, b) in enumerate(LINES):
        rows = [(a, "b", "#ffffff"), (b, "m", "#cdbcff")] if two else [(f"{a}: {b}", "m", "#efe9ff")]
        p += f'<g class="s s{i}" style="animation-delay:{n(i * SLOT - loop)}s">'
        for j, (s, face, fill) in enumerate(rows):
            wd, chars = width(s, size, face), len(s)
            ty = sy + sh / 2 + size * .36 if not two else sy + sh * (.42 if j == 0 else .82)
            start, stop = (0, .42) if not two else ((0, .22) if j == 0 else (.22, .46))
            p.text(sx + 12, ty, s, size, fill, face)
            kf = f"c{i}{j}"
            p.rule(f"@keyframes {kf}{{0%,{start * pc:.3f}%{{transform:translateX(0);animation-timing-function:steps({chars},end)}}{stop * pc:.3f}%,100%{{transform:translateX({n(wd)}px)}}}}")
            p += (f'<g style="transform:translateX({n(wd)}px);animation:{kf} {n(loop)}s linear {n(i * SLOT - loop)}s infinite">'
                  f'<rect x="{n(sx + 12)}" y="{n(ty - size)}" width="{n(sw)}" height="{n(size * 1.36)}" fill="#04030c"/>'
                  + (f'<rect class="cur" x="{n(sx + 14)}" y="{n(ty - size * .8)}" width="{n(size * .5)}" height="{n(size)}" fill="{C["gold"]}"/>' if j == len(rows) - 1 else "") + "</g>")
        p += "</g>"
    p.rule("@keyframes cur{50%{opacity:0}}.cur{animation:cur .9s steps(1) infinite}")
    p += "</g>"


def via_line(p, cx, y, words, size):
    """Words separated by plated holes."""
    gap = size * 1.9
    ws = [width(w, size, "s") for w in words]
    x = cx - (sum(ws) + gap * (len(words) - 1)) / 2
    for i, (w, s) in enumerate(zip(ws, words)):
        p.text(x, y, s, size, "silk", "s")
        x += w
        if i < len(words) - 1:
            p += f'<circle cx="{n(x + gap / 2)}" cy="{n(y - size * .33)}" r="{n(size * .2)}" fill="{C["mask0"]}" stroke="{C["gold"]}" stroke-width="{n(size * .15)}"/>'
        x += gap


def led(p, x, y, label, size, at="start"):
    p.rule("@keyframes led{0%,100%{opacity:1}50%{opacity:.25}}.led{animation:led 1.8s ease-in-out infinite}")
    w = width(label, size, "m")
    lx = x if at == "start" else x - w - 27
    p += f'<rect x="{n(lx)}" y="{n(y - 9)}" width="13" height="10" rx="2" fill="#dfffe9"/><g class="led"><circle cx="{n(lx + 6.5)}" cy="{n(y - 4)}" r="12" fill="#5dffa0" fill-opacity=".25"/><rect x="{n(lx + 2)}" y="{n(y - 7.5)}" width="9" height="7" rx="1.5" fill="#42e58a"/></g>'
    p.text(lx + 27, y, label, size, "silk2")


def draw(_):
    title = "Cyber_Lord: automotive ECU, reverse engineering, embedded, quant trading"
    desc = "The name drawn as gold traces on a purple circuit board, with signals running through it."
    p = Panel("hero", 880, 344, title, desc)
    p.board()
    u, base = 12.4, 178
    x0 = (880 - total(u)) / 2
    ys = [base - 5 + (i - 5) * 9.5 for i in range(6)]
    pads = [base - 28 + (i - 2.5) * 25 for i in range(6)]
    xa, xb = 40, 840
    paths = bus(p, ys, xa, xb, pads, pads)
    for i, d in enumerate(paths):
        if i != 2:
            p.pulse(d, 5.2 + (i * 37 % 5) * .7, -i * 1.3, dash=3)
    p.pulse(paths[2], 6, -6, dash=5)
    for i, (a, b) in enumerate(zip(["CAN", "UART", "ADC", "BLE", "RF", "JTAG"], ["APP", "WEB", "API", "PLC", "3D", "FIX"])):
        for x, s, at, tx in ((14, a, "start", 45), (840, b, "end", 835)):
            p += f'<rect x="{x}" y="{n(pads[i] - 6)}" width="26" height="12" rx="3" fill="{C["gold"]}"/><rect x="{x}" y="{n(pads[i] - 6)}" width="26" height="4" rx="2" fill="#fff" fill-opacity=".35"/>'
            p.text(tx, pads[i] - 5, s, 10.5, "silk2", at=at)
    name(p, x0, base, u, 6, xa, xb)
    via_line(p, 440, 250, ["Automotive ECU", "Reverse engineering", "Embedded", "Quant trading"], 18.5)
    oled(p, 178, 272, 524, 48, 16, False)
    led(p, 40, 301, "open for work", 12)
    p.text(840, 301, "UTC+5", 12, "silk2", at="end")
    a = p.save()

    p = Panel("hero-s", 440, 420, title, desc)
    p.board()
    u, base = 6.85, 142
    x0 = (440 - total(u)) / 2
    ys = [base - 3 + (i - 5) * 5.6 for i in range(6)]
    paths = [f"M0 {n(y)}H440" for y in ys]
    p += f'<path d="{"".join(paths)}" fill="none" stroke="{C["trace2"]}" stroke-opacity=".75" stroke-width="2.4"/>'
    for i, d in enumerate(paths):
        p.pulse(d, 4.4 + (i * 37 % 5) * .6 if i != 2 else 4, -i * 1.3 if i != 2 else -4, w=2, dash=5)
    name(p, x0, base, u, 4, 0, 440)
    via_line(p, 220, 212, ["Automotive ECU", "Embedded"], 19)
    via_line(p, 220, 242, ["Reverse engineering", "Quant trading"], 19)
    oled(p, 24, 268, 392, 84, 20, True)
    led(p, 36, 386, "open for work", 14)
    p.text(404, 386, "UTC+5", 14, "silk2", at="end")
    return a, p.save()
