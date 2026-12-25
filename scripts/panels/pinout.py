"""Everything I work with, laid out as the pinout of one chip."""
from .kit import C, Panel, n, width

GROUPS = [
    ("Automotive, reverse, security", "#ff7a59", [
        ("ECU", ["Bosch", "Siemens", "Delphi", "KWP2000"]), ("CAN", ["UDS", "J1939", "DBC", "BLF/ASC"]),
        ("Reverse", ["Ghidra", "IDA Pro", "Radare2", "ARM"]), ("Security", ["SBOM", "EN 18031", "CRA", "AppSec"])]),
    ("Embedded and hardware", "#f0bf4c", [
        ("Firmware", ["ESP-IDF", "FreeRTOS", "Zephyr"]), ("MCU", ["ESP32", "STM32", "RP2040", "AVR"]), ("Board", ["KiCad", "JTAG/SWD", "scope"]),
        ("Bus", ["I2C", "SPI", "RS-485", "K-Line"]), ("Radio", ["BLE", "Wi-Fi CSI", "UWB", "MQTT"]), ("PLC", ["Modbus TCP", "Modbus RTU", "HMI"])]),
    ("Vision, 3D, signals", "#35b583", [
        ("Vision", ["OpenCV", "ArUco", "calibration"]), ("3D", ["three.js", "Manifold", "STL/3MF"]), ("DSP", ["FFT", "Web Audio", "EQ filters"])]),
    ("Trading and blockchain", "#ff78b0", [
        ("HFT", ["order book", "lock-free", "C++20"]), ("Quant", ["walk-forward", "Monte Carlo"]),
        ("Markets", ["Binance", "MT5", "Databento", "IBKR"]), ("Chain", ["Solidity", "Anchor", "web3.py"])]),
    ("Software", "#4a97ff", [
        ("Systems", ["Rust", "Go", "gRPC", "WASM"]), ("Backend", ["FastAPI", "Node.js", ".NET"]), ("Web", ["React", "Next.js", "TypeScript"]),
        ("Mobile", ["Flutter", "Kotlin", "Compose"]), ("Desktop", ["WPF", "Qt6", "WebView2"])]),
    ("AI, data, cloud", "#d2c5ff", [
        ("AI", ["PyTorch", "Ollama", "MCP", "ONNX"]), ("Data", ["PostgreSQL", "Redis", "Parquet"]),
        ("Cloud", ["Docker", "K8s", "AWS", "Terraform"]), ("Bots", ["Telegram", "Stripe", "scraping"])]),
]


def chips(p, x, y, name, techs, color, side, limit, fs):
    """Name chip next to the pin, technologies further out. side -1 grows to the left."""
    h = fs * 1.75
    def chip(x, s, size, solid):
        w = width(s, size, "b" if solid else "m") + size * 1.15
        left = x if side > 0 else x - w
        if solid:
            p.__iadd__(f'<rect x="{n(left)}" y="{n(y - h / 2)}" width="{n(w)}" height="{n(h)}" rx="4" fill="{color}"/>')
        else:
            p.__iadd__(f'<rect x="{n(left)}" y="{n(y - h / 2)}" width="{n(w)}" height="{n(h)}" rx="4" fill="{color}" fill-opacity=".17"/>')
        p.text(left + w / 2, y + size * .36, s, size, "mask0" if solid else "silk", "b" if solid else "m", at="middle")
        return w
    x0 = x
    x += side * (chip(x, name, fs * 1.06, True) + 5)
    for s in techs:
        w = width(s, fs) + fs * 1.15
        if abs(x + side * w - x0) > limit:
            continue
        chip(x, s, fs, False)
        x += side * (w + 4.5)


def die(p, x, y, w, h):
    p.defs.append('<linearGradient id="die" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#5a3bb4"/><stop offset=".5" stop-color="#3a2382"/><stop offset="1" stop-color="#6d47c9"/></linearGradient>')
    p += f'<rect x="{n(x)}" y="{n(y)}" width="{w}" height="{h}" rx="3" fill="url(#die)" stroke="#9b7bf0"/>'
    cells = []
    for a, b, cw, ch, cols, rows in ((9, 9, 8, 5, 4, 7), (w - 41, 9, 14, 11, 2, 4), (9, h - 53, 14, 10, 2, 4), (w - 41, h - 53, 6, 6, 4, 6)):
        for i in range(cols):
            for j in range(rows):
                cells.append(f"M{n(x + a + i * (cw + 1.6))} {n(y + b + j * (ch + 1.6))}h{cw}v{ch}h-{cw}z")
    p += f'<path d="{"".join(cells)}" fill="#1c0e45" fill-opacity=".62"/>'
    p.rule("@keyframes core{0%,100%{opacity:.25}50%{opacity:.8}}.core{animation:core 3s ease-in-out infinite}")
    for k, i in enumerate(range(0, len(cells), 5)):
        p += f'<path class="core" d="{cells[i]}" fill="{C["gold"] if k % 2 else C["data2"]}" style="animation-delay:{-k * .37:.2f}s"/>'


def draw(_):
    title = "What I work with, as a pinout"
    sub = "26 functions, one chip. The full list is in the tables below."
    desc = ". ".join(f"{g}: " + ", ".join(f"{a} ({', '.join(t)})" for a, t in rows) for g, _, rows in GROUPS)
    out = []
    # wide: pins on both sides
    p = Panel("pinout", 880, 650, title, desc)
    p.board()
    y0 = p.head(title, sub) + 22
    bx, bw, pitch, cap = 351, 178, 31.5, 28
    rows = {-1: [], 1: []}
    for side, groups in ((-1, GROUPS[:3]), (1, GROUPS[3:])):
        y = y0
        for g, color, items in groups:
            tx = bx - 28 if side < 0 else bx + bw + 28
            p.text(tx, y + 4, g, 12.5, "silk", "s", at="end" if side < 0 else "start")
            y += cap
            for name, techs in items:
                rows[side].append((y, name, techs, color))
                y += pitch
            y += 3
    top, bottom = y0 - 14, max(r[-1][0] for r in rows.values()) + 24
    p += f'<rect x="{bx}" y="{n(top)}" width="{bw}" height="{n(bottom - top)}" rx="10" fill="#07030f" stroke="#3a2a66" stroke-width="2"/><rect x="{bx + 14}" y="{n(top + 14)}" width="{bw - 28}" height="{n(bottom - top - 28)}" rx="6" fill="#130931" stroke="{C["trace"]}"/>'
    p += f'<circle cx="{bx + 24}" cy="{n(top + 25)}" r="3.6" fill="{C["silk3"]}"/>'
    dw, dh = 88, 236
    dx, dy = bx + bw / 2 - dw / 2, (top + bottom) / 2 - dh / 2
    leads, wires, pulses, pads = "", "", [], ""
    for side, rs in rows.items():
        for i, (y, name, techs, color) in enumerate(rs):
            edge = bx if side < 0 else bx + bw
            leads += f'<rect x="{n(edge - (20 if side < 0 else 0))}" y="{n(y - 4.5)}" width="20" height="9" rx="2" fill="{C["gold"]}"/>'
            inner = edge - side * 20
            py = dy + 10 + (dh - 20) * i / (len(rs) - 1)
            px = dx + (4 if side < 0 else dw - 4)
            wires += f"M{n(inner)} {n(y)}Q{n((inner + px) / 2)} {n((y + py) / 2 - 7)} {n(px)} {n(py)}"
            pads += f'<rect x="{n(inner - 4)}" y="{n(y - 3)}" width="8" height="6" rx="1.5" fill="{C["gold3"]}"/>'
            w = f"M{n(edge + side * 22)} {n(y)}H{n(inner)}Q{n((inner + px) / 2)} {n((y + py) / 2 - 7)} {n(px)} {n(py)}"
            r = f"M{n(px)} {n(py)}Q{n((inner + px) / 2)} {n((y + py) / 2 - 7)} {n(inner)} {n(y)}H{n(edge + side * 22)}"
            pulses.append((w if side < 0 else r, i, side, color))
            chips(p, edge + side * 27, y, name, techs, color, side, 312, 11.6)
    p += leads + pads
    die(p, dx, dy, dw, dh)
    p += f'<path d="{wires}" fill="none" stroke="{C["gold"]}" stroke-width="1.5"/>'
    p.rule("@keyframes sig{0%{stroke-dashoffset:112}26%,100%{stroke-dashoffset:0}}.sig{fill:none;stroke:#fff;stroke-width:2.8;stroke-linecap:round;animation:sig 7s linear infinite}")
    for d, i, side, color in pulses:
        at = (i * 5 % 13) * .27 + (0 if side < 0 else 3.5)
        p += f'<path class="sig" d="{d}" pathLength="100" stroke-dasharray="11 112" stroke-dashoffset="112" style="animation-delay:{at - 7:.2f}s"/>'
    p.text(bx + bw / 2, dy + dh / 2 + 4, "Cyber_Lord", 13.5, "silk", "d", at="middle")
    p.h = round(bottom + 30)
    p.out = [x.replace('height="648.5"', f'height="{p.h - 1.5}"').replace('height="634"', f'height="{p.h - 16}"').replace('cy="631"', f'cy="{p.h - 19}"') for x in p.out]
    out.append(p.save())

    # narrow: the chip runs down the left edge
    H = 1190
    p = Panel("pinout-s", 440, H, title, desc)
    p.board()
    y = p.head(title, sub) + 24
    top = y - 16
    items, caps = [], []
    for g, color, rs in GROUPS:
        caps.append((y, g))
        y += 28
        for name, techs in rs:
            items.append((y, name, techs, color))
            y += 33
        y += 6
    H = round(y + 12)
    p.h = H
    p.out = [x.replace('height="1188.5"', f'height="{H - 1.5}"').replace('height="1174"', f'height="{H - 16}"').replace('cy="1171"', f'cy="{H - 19}"') for x in p.out]
    bottom = items[-1][0] + 22
    p += f'<path d="M0 {n(top)}H50a8 8 0 0 1 8 8V{n(bottom - 8)}a8 8 0 0 1-8 8H0Z" fill="#07030f" stroke="#3a2a66" stroke-width="2"/>'
    p += f'<g transform="translate(33 {n((top + bottom) / 2)})rotate(-90)">{p.t(0, 0, "Cyber_Lord", 24, "silk2", "d", at="middle")}</g>'
    for yy, g in caps:
        p.text(86, yy + 4, g, 14, "silk", "s")
    for i, (yy, name, techs, color) in enumerate(items):
        p += f'<rect x="58" y="{n(yy - 5)}" width="18" height="10" rx="2" fill="{C["gold"]}"/>'
        chips(p, 85, yy, name, techs, color, 1, 338, 12.6)
    p.rule("@keyframes pin{0%,8%,100%{opacity:0}3%{opacity:1}}.pin{opacity:0;animation:pin 6s linear infinite}")
    for i, (yy, *_) in enumerate(items):
        p += f'<rect class="pin" x="58" y="{n(yy - 5)}" width="18" height="10" rx="2" fill="#fff" style="animation-delay:{i * .22 - 6:.2f}s"/>'
    out.append(p.save())
    return out
