"""One coolant reading followed from the sensor to the app, with the real value at every layer."""
import math

from .kit import C, Panel, n, wrap

W, H = 126, 104
STAGES = [
    ("Sensor", "0.93 V", "thermistor, scope, logic analyzer"),
    ("Firmware", "ADC 1154 of 4095", "C, ESP-IDF, FreeRTOS, STM32"),
    ("CAN bus", "7E8 03 41 05 7C", "UDS, OBD-II, K-Line, J1939"),
    ("Decoder", "0x7C - 40 = 84", "Ghidra, DBC files, Rust, Python"),
    ("Server", "coolant_c = 84", "FastAPI, gRPC, Go, PostgreSQL"),
    ("App", "84 °C", "React, Flutter, Qt, three.js"),
]


def wave(x):
    return math.sin(x) + .16 * math.sin(5 * x + 1) + .1 * math.sin(11 * x)


def bits():
    raw = "0" + f"{0x7E8:011b}" + "000" + "1000" + "".join(f"{b:08b}" for b in (0x03, 0x41, 0x05, 0x7C))
    out, run = "", ""
    for b in raw:  # five equal bits in a row are followed by a stuffed one, as on a real bus
        out += b
        run = run + b if run and run[-1] == b else b
        if len(run) == 5:
            out += "10"[int(b)]
            run = out[-1]
    return out + "11"


def screen(p, i):
    clip = f'<g clip-path="url(#scr)">'
    p.rule("@keyframes sl{to{transform:translateX(-126px)}}.sl{animation:sl 5s linear infinite}")
    mid = H / 2
    if i == 0:
        pts = "".join(f"{'ML'[k > 0]}{n(k * 2)} {n(mid - 24 * wave(2 * math.pi * k * 2 / 63))}" for k in range(127))
        return clip + f'<path class="sl" d="{pts}" fill="none" stroke="{C["data"]}" stroke-width="2" stroke-linejoin="round"/></g>'
    if i == 1:
        step, d, dots = 7, "", ""
        for k in range(37):
            y = n(mid - 24 * wave(2 * math.pi * k * step / 63))
            d += f"{'M' if k == 0 else 'L'}{k * step} {y}H{(k + 1) * step}"
            dots += f"M{k * step} {y}h.01"
        return clip + f'<g class="sl" fill="none"><path d="{d}" stroke="{C["data"]}" stroke-width="1.6"/><path d="{dots}" stroke="{C["gold"]}" stroke-width="4.4" stroke-linecap="round"/></g></g>'
    if i == 2:
        seq = bits()
        step = 252 / len(seq) if len(seq) * 5 < 252 else 5
        L = step * len(seq)
        def line(sign):
            d = ""
            for rep in range(2):
                for k, b in enumerate(seq):
                    y = mid + sign * (6 if b == "1" else 27)
                    d += (f"M0 {y}" if not d else f"V{y}") + f"H{n(rep * L + (k + 1) * step)}"
            return d
        p.rule(f"@keyframes cb{{to{{transform:translateX(-{n(L)}px)}}}}.cb{{animation:cb 9s linear infinite}}")
        return clip + f'<g class="cb" fill="none" stroke-width="1.8"><path d="{line(-1)}" stroke="{C["gold"]}"/><path d="{line(1)}" stroke="{C["data"]}"/></g></g>'
    if i == 3:
        s = f'<rect x="87" y="22" width="25" height="19" rx="3" fill="{C["gold"]}"/>'
        for r, row in enumerate((["03", "41", "05", "7C"], ["55", "55", "55", "55"])):
            for k, b in enumerate(row):
                hit = b == "7C"
                s += p.t(12 + k * 27, 36 + r * 21, b, 14, "mask0" if hit else ("silk2" if r == 0 else "silk3"), "b" if hit else "m")
        p.rule("@keyframes blink{0%,60%{opacity:1}61%,100%{opacity:.15}}.bk{animation:blink 1.2s linear infinite}")
        return s + p.t(12, 85, "A - 40 → 84", 13.5, "silk") + f'<path class="bk" d="M12 91H26" stroke="{C["gold"]}" stroke-width="2"/>'
    if i == 4:
        rows = [("07.214", "84"), ("07.114", "84"), ("07.014", "83"), ("06.914", "83"), ("06.814", "84"), ("06.714", "84")]
        p.rule("@keyframes rows{0%,18%{transform:translateY(-60px)}28%,51%{transform:translateY(-40px)}61%,84%{transform:translateY(-20px)}94%,100%{transform:translateY(0)}}.rows{animation:rows 5s ease-in-out infinite}")
        body = "".join(p.t(12, 40 + k * 20, a, 13, "silk3") + p.t(114, 40 + k * 20, b, 13, "gold" if k < 3 else "silk2", "b", at="end") for k, (a, b) in enumerate(rows))
        return (p.t(12, 18, "time", 10.5, "silk3") + p.t(114, 18, "coolant_c", 10.5, "silk3", at="end") + f'<path d="M8 24H118" stroke="{C["trace"]}"/>'
                + f'<g clip-path="url(#tbl)"><g class="rows">{body}</g></g>')
    r, cx, cy = 38, 63, 64
    def arc(a0, a1):
        x0, y0, x1, y1 = (f(math.radians(a)) for a in (a0, a1) for f in (lambda t: cx + r * math.cos(t), lambda t: cy + r * math.sin(t)))
        return f"M{n(x0)} {n(y0)}A{r} {r} 0 {int(a1 - a0 > 180)} 1 {n(x1)} {n(y1)}"
    p.rule("@keyframes nd{0%,100%{transform:rotate(-1.5deg)}50%{transform:rotate(2.5deg)}}.nd{transform-origin:63px 64px;animation:nd 2.6s ease-in-out infinite}")
    a = 160 + 220 * 84 / 130
    ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
    return (f'<path d="{arc(160, 380)}" fill="none" stroke="{C["off"]}" stroke-width="8" stroke-linecap="round"/><path d="{arc(160, a)}" fill="none" stroke="{C["data"]}" stroke-width="8" stroke-linecap="round"/>'
            f'<path class="nd" d="M{n(cx + 24 * ca)} {n(cy + 24 * sa)}L{n(cx + 45 * ca)} {n(cy + 45 * sa)}" stroke="{C["gold"]}" stroke-width="4" stroke-linecap="round"/>'
            + p.t(63, 74, "84", 25, "silk", "d", at="middle") + p.t(63, 92, "°C", 12, "silk2", at="middle"))


def draw(_):
    title, sub = "One reading, all the way up", "The same 84 °C at every layer I work on."
    desc = "; ".join(f"{a}: {b} ({c})" for a, b, c in STAGES)
    out = []
    for small in (False, True):
        p = Panel("signal-s" if small else "signal", 440 if small else 880, 836 if small else 306, title, desc)
        p.board()
        y0 = p.head(title, sub) + (24 if small else 22)
        p.defs.append(f'<clipPath id="scr"><rect width="{W}" height="{H}" rx="8"/></clipPath><clipPath id="tbl"><rect y="27" width="{W}" height="{H - 32}"/></clipPath>')
        if small:
            k, w, pitch = 1.36, W * 1.36, 241
            pos = [(28 + (i % 2) * (440 - 56 - w), y0 + (i // 2) * pitch) for i in range(6)]
            cy = [y0 + r * pitch + H * k / 2 for r in range(3)]
            d = f"M0 {n(cy[0])}H428V{n(cy[0] + 136)}H12V{n(cy[1])}H428V{n(cy[1] + 136)}H12V{n(cy[2])}H440"
        else:
            k, w = 1, W
            pos = [(27 + i * 140, y0) for i in range(6)]
            d = f"M0 {n(y0 + H / 2)}H880"
        p += f'<path d="{d}" fill="none" stroke="{C["trace2"]}" stroke-width="3" stroke-linejoin="round"/>'
        T = 7
        p.pulse(d, T, -T, dash=4)
        p.rule(f"@keyframes on{{0%,16%,100%{{opacity:0}}5%{{opacity:1}}}}.on{{opacity:0;animation:on {T}s linear infinite}}")
        for i, ((x, y), (name, value, tools)) in enumerate(zip(pos, STAGES)):
            fs = 1.3 if small else 1
            p.text(x + 2, y - 8, name, 15 * (1.12 if small else 1), "silk", "s")
            p += f'<g transform="translate({n(x)} {n(y)})scale({k})"><rect width="{W}" height="{H}" rx="8" fill="{C["cell"]}" stroke="{C["trace2"]}"/>{screen(p, i)}'
            at = (i // 2 * 2 + i % 2 + .3) / 6 if small else (x + w / 2) / 880
            p += f'<rect class="on" width="{W}" height="{H}" rx="8" fill="none" stroke="{C["gold"]}" stroke-width="2.4" style="animation-delay:{n(T * at - T)}s"/></g>'
            p.text(x + 2, y + H * k + 19 * (1.05 if small else 1), value, 12 * (1.18 if small else 1), "gold2", "b")
            for j, line in enumerate(wrap(tools, w - 2, 11 * (1.15 if small else 1))):
                p.text(x + 2, y + H * k + (38 if small else 36) + j * (15.5 if small else 14.5), line, 11 * (1.15 if small else 1), "silk2")
        out.append(p.save())
    return out
