"""The stack as a keyboard: every key is a tool. Logos from Simple Icons (CC0)."""
import json

from .kit import C, HERE, Panel, n

LOGO = json.loads((HERE / "logos.json").read_text(encoding="utf-8"))
ROWS = [
    "git numpy pandas scikitlearn jupyter ollama huggingface onnx amazonwebservices nginx ansible cloudflare sentry prometheus supabase",
    "c cplusplus rust go typescript javascript dart kotlin dotnet swift gnubash webassembly openjdk python:2",
    "react:1.5 nextdotjs vuedotjs nodedotjs express nestjs fastapi django flask tailwindcss vite threedotjs webgl qt:1.5",
    "postgresql:1.75 mysql sqlite redis mongodb clickhouse influxdb apachekafka rabbitmq docker kubernetes terraform linux:2.25",
    "espressif:2.25 stmicroelectronics arduino raspberrypi platformio kicad arm bluetooth mqtt opencv pytorch flutter:2.75",
    "github:1.25 githubactions:1.25 grafana:1.25 :6.25 solana:1.25 ethereum:1.25 binance:1.25 telegram:1.25",
]
EXTRA = ["tensorflow", "electron", "tradingview", "stripe", "firebase", "modelcontextprotocol"]


def key(p, x, y, w, h, slug, accent, label, layers, press):
    face, side = ("url(#kg)", "#8f6118") if accent else ("url(#kv)", "#150a33")
    s = f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{h}" rx="7" fill="{side}"/><rect x="{n(x + 3)}" y="{n(y + 2)}" width="{n(w - 6)}" height="{h - 9}" rx="5" fill="{face}"/>'
    if label:
        s += p.t(x + w / 2, y + h / 2 + 2, label, 15, "silk2", "s", at="middle")
    if slug:
        k = min(h * .46, 25) / 24
        ix, iy = x + w / 2 - 12 * k, y + (h - 7) / 2 - 12 * k + .5
        icon = f'<path d="{LOGO[slug][1]}" transform="translate({n(ix)} {n(iy)})scale({k:.3f})"' + (f' fill="{C["mask0"]}"/>' if accent else "/>")
        if accent:
            s += icon
        else:
            layers.append((x, icon))
    p += f'<g class="k{press}">{s}</g>' if press else s


def draw(_):
    names = [LOGO[t.split(":")[0]][0] for r in ROWS for t in r.split() if t.split(":")[0]]
    desc = ", ".join(names + [LOGO[s][0] for s in EXTRA])
    out = []
    for small in (False, True):
        u, h = (49, 49) if small else (54, 48)
        if small:
            flat = [t.split(":")[0] for r in ROWS[1:] + ROWS[:1] for t in r.split()]
            flat = [s for s in flat if s and s != "cloudflare"] + EXTRA
            rows = [[(s, 1) for s in flat[i:i + 8]] for i in range(0, len(flat), 8)]
        else:
            rows = [[(t.partition(":")[0], float(t.partition(":")[2] or 1)) for t in r.split(" ")] for r in ROWS]
        W = 440 if small else 880
        x0 = (W - (8 if small else 15) * u) / 2
        H = round(len(rows) * (h + 4) + (0 if small else 8) + 2 * 25)
        p = Panel("keyboard-s" if small else "keyboard", W, H, "Languages and tools, one to a key", desc)
        p.board(holes=False)
        p.defs.append('<linearGradient id="kv" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3b2878"/><stop offset="1" stop-color="#2c1b60"/></linearGradient>'
                      '<linearGradient id="kg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffd980"/><stop offset="1" stop-color="#e5a93b"/></linearGradient>')
        p += f'<rect x="{n(x0 - 7)}" y="18" width="{W - 2 * x0 + 14}" height="{H - 36}" rx="10" fill="{C["cell"]}"/>'
        span = W - 2 * x0
        cols = 8 if small else 15
        p.rule("@keyframes rgb{0%,34%,100%{opacity:.12}14%{opacity:1}}.rgb{animation:rgb 4.2s linear infinite}")
        for c in range(cols):
            p += f'<rect class="rgb" x="{n(x0 + span * c / cols)}" y="25" width="{n(span / cols + .6)}" height="{H - 52}" fill="#8d5bff" style="animation-delay:{c * 2.6 / cols - 4.2:.2f}s"/>'
        layers = []
        y = 25
        for r, row in enumerate(rows):
            x = x0
            for i, (slug, size) in enumerate(row):
                accent = size > 1 and slug != "" if not small else (r * 8 + i) % 11 == 0
                press = 1 + (r * 5 + i * 3) % 4 if (r * 7 + i * 5) % 13 == 0 else 0
                key(p, x + 2, y, size * u - 4, h, slug, accent, "" if slug else "from silicon to cloud", layers, press)
                x += size * u
            y += h + 4 + (8 if r == 0 and not small else 0)
        for k in range(1, 5):
            p.rule(f"@keyframes k{k}{{0%,{20 * k}%{{transform:none}}{20 * k + 1.5:.1f}%,{20 * k + 3.5:.1f}%{{transform:translateY(3px)}}{20 * k + 5}%,100%{{transform:none}}}}.k{k}{{animation:k{k} 6s linear infinite}}")
        # Legends are drawn once and lit again column by column as the light passes.
        by = {}
        for x, icon in layers:
            by.setdefault(min(cols - 1, int((x - x0) / span * cols)), []).append(icon)
        p.rule("@keyframes leg{0%,30%,100%{opacity:0}14%{opacity:1}}.leg{opacity:0;animation:leg 4.2s linear infinite}")
        for c, icons in sorted(by.items()):
            p.defs.append(f'<g id="c{c}">{"".join(icons)}</g>')
            p += f'<use href="#c{c}" fill="#cfc0fa"/><use href="#c{c}" class="leg" fill="{C["gold2"]}" style="animation-delay:{c * 2.6 / cols - 4.2:.2f}s"/>'
        out.append(p.save())
    return out
