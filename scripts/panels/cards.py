"""Project cards. Each has a small moving drawing of what the project does; stars and downloads are live."""
import math
import random

from .kit import C, Panel, n, width, wrap

V, G, G2, S2, OFF, GRN, RED = C["data"], C["gold"], C["gold2"], C["silk2"], "#3a2580", "#4bc98d", "#ff6b6b"
LANG = {"Python": "#4b8bd0", "JavaScript": "#f1e05a", "TypeScript": "#4c8fe0", "Rust": "#dea584", "Go": "#00add8", "C#": "#3fb950", "Dart": "#00b4ab", "PowerShell": "#5391fe", "C++": "#f34b7d"}
TEXT = {
    "yandex-music-downloader": "Saves music from Yandex Music, YouTube and 1800+ other sites in FLAC or MP3. Browser extension, Windows and Android.",
    "mimic": "Turns a screenshot or a screen recording into working Flutter, HTML or React code.",
    "epson-l3250-reset": "Resets the waste ink counter of an Epson L3250 over the network. One window, a few buttons.",
    "kiosk-launcher": "Keeps one web page fullscreen on Windows. Kill it and it is back in under two seconds.",
    "esp32-fleet-telemetry": "Firmware, signed uploads, server, dashboard. 40 simulated devices, 24 h with outages, nothing lost.",
    "wavesight": "Senses presence and motion from WiFi signals, no cameras. ESP32 nodes, a Rust server. Alpha, UWB is next.",
    "serial-protocol-analyzer": "Takes a capture of an unknown protocol and finds the frames, length, checksum and fields.",
    "aruco-alignment-demo": "Guides a tool into place with a ring of markers. Median error 0.02° on 1,400 rendered frames.",
    "tradingview-webhook-bot": "Turns TradingView alerts into orders on Binance, Bybit and OKX, with stops and risk limits.",
    "trade-copier-engine": "Copies fills to hundreds of accounts. 35,217 test orders, 380 double fills prevented.",
    "backtest-engine": "Catches lookahead, unrealistic fills and lucky parameters before they cost money.",
    "solana-ai-portfolio-manager": "An AI agent rebalances through Jupiter. An Anchor program defines the on-chain limits. Hackathon project.",
    "mneme": "A local AI agent that remembers you between sessions, on top of any language model.",
    "distributed-task-scheduler": "Go scheduler over net/rpc: consistent hashing, leader election, DAG jobs, retries.",
    "glaz-dyavola": "OSINT toolkit: registries, WHOIS, attack surface and 65+ patterns for leaked secrets.",
    "web-data-pipeline": "A scraper that resumes, validates and doesn't download unchanged pages again.",
    "flutter-ble-heart-rate": "Heart rate over Bluetooth LE in Flutter: zones, HRV, signal loss, reconnects. Tested with a simulated strap.",
    "netprobe": "Network diagnostics in one Go binary: ports, latency, DNS, HTTP, host discovery.",
    "email-deliverability-checker": "Reads a domain's DNS and says exactly what to fix when mail lands in spam.",
    "slot-math-demo": "The exact return of a slot game, part by part, cross-checked with Monte Carlo.",
    "table-games-math": "Exact odds for baccarat and roulette, blackjack dealer results, and a side bet fitted to a target return.",
    "mt5-claude-bridge": "Closed MetaTrader 5 trades reviewed by an AI model: chart panel, bridge, dashboard.",
}


def an(p, name, frames, secs, timing="ease-in-out"):
    p.rule(f"@keyframes {name}{{{frames}}}.{name}{{animation:{name} {secs}s {timing} infinite}}")


def line(d, c=V, w=2.4, extra=""):
    return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" {extra}/>'


def dot(x, y, r, c, extra=""):
    return f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(r)}" fill="{c}" {extra}/>'


def box(x, y, w, h, c, r=2, extra=""):
    return f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" rx="{r}" fill="{c}" {extra}/>'


def polar(cx, cy, r, a):
    return cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))


def yandex_music_downloader(p):
    an(p, "eq", "0%,100%{transform:scaleY(.25)}50%{transform:scaleY(1)}", 1.3)
    an(p, "dn", "0%,100%{transform:translateY(-3px)}50%{transform:translateY(4px)}", 1.6)
    s = "".join(box(20 + i * 13.6, 76 - h, 8.5, h, G if i == 3 else V, 2.5, f'class="eq" style="transform-origin:0 76px;animation-duration:{.9 + i * 17 % 7 * .11:.2f}s;animation-delay:{-i * .31:.2f}s"') for i, h in enumerate((30, 44, 36, 56, 40, 50, 28)))
    return s + f'<g class="dn">{line("M66 86V103M58 96L66 104L74 96", G2, 3.4)}</g>' + line("M40 104V114H92V104", S2, 3)


def mimic(p):
    an(p, "sc", "0%,100%{transform:translateY(0)}50%{transform:translateY(66px)}", 4)
    s = f'<rect x="13" y="22" width="48" height="88" rx="8" fill="none" stroke="{S2}" stroke-width="2.4"/>' + box(20, 32, 34, 20, V, 3) + box(20, 57, 34, 6, OFF) + box(20, 67, 24, 6, OFF) + box(20, 88, 34, 12, G, 4)
    s += box(14, 30, 46, 3, "#fff", 1.5, 'class="sc" fill-opacity=".85"')
    an(p, "cd", "0%,8%{transform:scaleX(0)}24%,92%{transform:scaleX(1)}100%{transform:scaleX(0)}", 6)
    for i, (x, w, c) in enumerate(((74, 30, V), (80, 38, S2), (86, 26, GRN), (86, 32, G), (80, 22, S2), (74, 14, V))):
        s += box(x, 32 + i * 13, w, 5, c, 2.5, f'class="cd" style="transform-origin:{x}px 0;animation-delay:{i * .22 - 6:.2f}s"')
    return s


def epson_l3250_reset(p):
    s = f'<path d="M34 52V26H98V52" fill="{OFF}" stroke="{S2}" stroke-width="2.4"/>' + box(20, 50, 92, 38, "#2a1a5c", 7, f'stroke="{S2}" stroke-width="2.4"') + dot(100, 62, 3, GRN)
    an(p, "pap", "0%,20%{transform:translateY(-22px)}60%,100%{transform:translateY(0)}", 5)
    p.defs.append('<clipPath id="slot"><rect x="30" y="78" width="72" height="34"/></clipPath>')
    s += f'<g clip-path="url(#slot)"><g class="pap">{box(38, 78, 56, 26, "#efe9ff", 2)}{box(45, 85, 34, 3, V)}{box(45, 92, 24, 3, V)}</g></g>'
    an(p, "ink", "0%,30%{transform:scaleX(1)}62%,100%{transform:scaleX(.04)}", 5)
    return s + box(28, 60, 62, 8, C["cell"], 4) + box(28, 60, 62, 8, RED, 4, 'class="ink" style="transform-origin:28px 0"')


def kiosk_launcher(p):
    s = f'<rect x="16" y="24" width="100" height="66" rx="6" fill="{C["mask0"]}" stroke="{S2}" stroke-width="2.6"/>' + line("M52 106H80M66 91V105", S2, 3)
    an(p, "win", "0%,42%{transform:scale(1);opacity:1}48%,60%{transform:scale(.2);opacity:0}72%,100%{transform:scale(1);opacity:1}", 5)
    s += f'<g class="win" style="transform-origin:66px 57px">{box(21, 29, 90, 56, V, 3)}{box(28, 37, 40, 8, "#fff", 2)}{box(28, 51, 30, 26, "#d9caff", 3)}{box(63, 51, 41, 5, "#d9caff")}{box(63, 60, 34, 5, "#d9caff")}{box(63, 71, 22, 7, G, 3)}</g>'
    an(p, "x", "0%,36%,56%,100%{opacity:0}42%,50%{opacity:1}", 5)
    return s + f'<g class="x">{line("M54 45L78 69M78 45L54 69", RED, 6)}</g>'


def esp32_fleet_telemetry(p):
    s = ""
    an(p, "mv", "0%{transform:translateX(0);opacity:0}10%{opacity:1}80%{opacity:1}100%{transform:translateX(46px);opacity:0}", 2.6, "linear")
    for i in range(3):
        y = 24 + i * 32
        s += box(14, y, 25, 21, "#2a1a5c", 3, f'stroke="{S2}" stroke-width="1.8"') + box(18.5, y + 7, 11, 10, V, 2) + line(f"M18 {y + 3.8}h3v2h3v-2h3v2h3v-2h3", G, 1.4)
        s += line(f"M44 {y + 10}H92", OFF, 2) + dot(46, y + 10, 3.6, G2, f'class="mv" style="animation-delay:{-i * .8:.1f}s"')
    s += f'<path d="M92 34V96C92 104 122 104 122 96V34" fill="#2a1a5c" stroke="{V}" stroke-width="2.4"/><ellipse cx="107" cy="34" rx="15" ry="6.5" fill="{V}"/>'
    return s + "".join(line(f"M92 {y}C92 {y + 8} 122 {y + 8} 122 {y}", V, 1.8) for y in (54, 74))


def wavesight(p):
    an(p, "wv", "0%{transform:scale(.25);opacity:0}25%{opacity:.9}100%{transform:scale(1);opacity:0}", 3, "linear")
    s = ""
    for cx in (16, 116):
        for i in range(3):
            s += f'<circle class="wv" cx="{cx}" cy="106" r="78" fill="none" stroke="{V}" stroke-width="2.6" style="transform-origin:{cx}px 106px;animation-delay:{-i - (cx > 60) * .5:.1f}s"/>'
        s += box(cx - 9, 100, 18, 12, G, 3)
    an(p, "br", "0%,100%{transform:scale(1)}50%{transform:scale(1.06)}", 3.4)
    return s + f'<g class="br" style="transform-origin:66px 92px">{dot(66, 40, 11, "#efe9ff")}<path d="M46 92V72C46 60 54 55 66 55S86 60 86 72V92Z" fill="#efe9ff"/></g>'


def serial_protocol_analyzer(p):
    rng, x, d, up = random.Random(5), 10, "M10 48", False
    while x < 122:
        w = rng.choice((5, 5, 10, 15))
        x = min(122, x + w)
        d += f"H{x}"
        up = not up
        d += f"V{24 if up else 48}" if x < 122 else ""
    s = line(d, V, 2.2)
    cells = [("A5", G), ("06", GRN), ("1F", OFF), ("80", OFF), ("C3", OFF), ("7E", "#ff78b0")]
    an(p, "fd", "0%,6%{opacity:.15}14%,90%{opacity:1}100%{opacity:.15}", 6, "linear")
    for i, (t, c) in enumerate(cells):
        x, y = 12 + i % 3 * 37, 62 + i // 3 * 30
        s += f'<g class="fd" style="animation-delay:{i * .5 - 6:.1f}s">{box(x, y, 34, 24, c, 4)}{p.t(x + 17, y + 17, t, 14, "mask0" if c != OFF else "silk", "b", at="middle")}</g>'
    an(p, "cur", "from{transform:translateX(0)}to{transform:translateX(112px)}", 6, "linear")
    return s + box(9, 16, 2, 40, G2, 1, 'class="cur"')


def aruco_alignment_demo(p):
    an(p, "al", "0%,8%{transform:rotate(-24deg) translate(7px,5px)}46%,88%{transform:none}100%{transform:rotate(-24deg) translate(7px,5px)}", 5)
    bits = ["11011", "10010", "01110", "10101", "11001"]
    m = box(34, 30, 64, 64, "#0a0418", 2, 'stroke="#efe9ff" stroke-width="5"') + "".join(box(41 + c * 10, 37 + r * 10, 10.4, 10.4, "#efe9ff", 0) for r, row in enumerate(bits) for c, b in enumerate(row) if b == "1")
    an(p, "ok", "0%,44%,90%,100%{opacity:0}52%,86%{opacity:1}", 5, "linear")
    s = f'<g class="al" style="transform-origin:66px 62px">{m}</g>' + line("M24 40V20H44M88 20H108V40M108 84V104H88M44 104H24V84", G, 2.6)
    return s + f'<g class="ok">{p.t(66, 122, "0.02°", 14, G2, "b", at="middle")}</g>'


def candles(vals, x=16, step=14, y=96, w=8):
    s = ""
    for i, (o, c, h, l) in enumerate(vals):
        col, cx = GRN if c > o else RED, x + i * step
        s += line(f"M{cx + w / 2} {y - h}V{y - l}", col, 1.8) + box(cx, y - max(o, c), w, abs(c - o), col, 1.5)
    return s


CND = [(12, 26, 32, 8), (26, 20, 32, 15), (20, 38, 43, 16), (38, 32, 44, 26), (32, 50, 56, 28), (50, 44, 56, 38), (44, 66, 72, 40)]


def tradingview_webhook_bot(p):
    s = candles(CND)
    an(p, "png", "0%{transform:scale(.2);opacity:1}70%,100%{transform:scale(1);opacity:0}", 2, "ease-out")
    s += f'<circle class="png" cx="104" cy="28" r="22" fill="none" stroke="{G}" stroke-width="3" style="transform-origin:104px 28px"/>' + dot(104, 28, 6, G)
    an(p, "od", "0%,30%{transform:translateX(-10px);opacity:0}45%,80%{transform:none;opacity:1}100%{opacity:0}", 4)
    return s + f'<g class="od">{box(30, 104, 72, 18, V, 5)}{p.t(66, 117.5, "BUY 0.05", 12, "mask0", "b", at="middle")}</g>'


def trade_copier_engine(p):
    s, ends = "", [(110, 18 + i * 19.4) for i in range(6)]
    an(p, "fl", "0%{stroke-dashoffset:110}45%,100%{stroke-dashoffset:0}", 2.4, "linear")
    for i, (x, y) in enumerate(ends):
        d = f"M32 66C66 66 66 {n(y)} {x - 9} {n(y)}"
        s += line(d, OFF, 2) + line(d, "#fff", 2.8, f'pathLength="100" stroke-dasharray="12 110" stroke-dashoffset="110" class="fl" style="animation-delay:{i * .06 - 2.4:.2f}s"')
        s += box(x - 8, y - 6.5, 20, 13, V, 3)
    an(p, "hb", "0%,100%{transform:scale(1)}8%{transform:scale(1.18)}25%{transform:scale(1)}", 2.4)
    return s + f'<g class="hb" style="transform-origin:26px 66px">{dot(26, 66, 14, G)}{line("M20 66L25 71L33 61", C["mask0"], 3.2)}</g>'


def backtest_engine(p):
    rng, v, pts = random.Random(11), 30, []
    for i in range(29):
        v += rng.gauss(1.7, 5)
        pts.append((10 + i * 4, 104 - max(6, v)))
    d = "M" + "L".join(f"{n(a)} {n(b)}" for a, b in pts)
    an(p, "wf", "0%,22%{transform:none}30%,55%{transform:translateX(18px)}63%,90%{transform:translateX(36px)}100%{transform:none}", 6)
    s = f'<g class="wf">{box(10, 16, 48, 92, V, 3, "fill-opacity=.22")}{box(60, 16, 18, 92, G, 3, "fill-opacity=.3")}{box(10, 112, 48, 5, V)}{box(60, 112, 18, 5, G)}</g>'
    return s.replace("fill-opacity=.22", 'fill-opacity=".22"').replace("fill-opacity=.3", 'fill-opacity=".3"') + line(d, "#efe9ff", 2.4)


def solana_ai_portfolio_manager(p):
    s, r, L = "", 34, 2 * math.pi * 34
    a = 0
    for i, (f, c) in enumerate(((.42, V), (.25, G), (.2, GRN), (.13, "#ff78b0"))):
        s += f'<circle cx="66" cy="58" r="{r}" fill="none" stroke="{c}" stroke-width="15" stroke-dasharray="{n(L * f - 3)} {n(L)}" stroke-dashoffset="{n(-L * a)}"/>'
        a += f
    an(p, "rb", "0%,20%{transform:none}50%,70%{transform:rotate(90deg)}100%{transform:rotate(360deg)}", 9)
    an(p, "ck", "0%,18%,54%,68%,100%{opacity:1}30%,42%,78%,90%{opacity:.15}", 9, "linear")
    s = f'<g class="rb" style="transform-origin:66px 58px">{s}</g>' + f'<g class="ck">{line("M56 58L63 65L77 51", "#fff", 4.5)}</g>'
    return s + "".join(box(18 + i * 26, 108, 18, 12, OFF if i < 3 else V, 3, f'stroke="{V}" stroke-width="1.6"') + (line(f"M{37 + i * 26} 114h6", V, 2) if i < 3 else "") for i in range(4))


def mneme(p):
    pts = [(66, 62), (28, 34), (104, 30), (22, 84), (52, 108), (96, 104), (114, 66), (62, 22)]
    links = [(0, 1), (0, 2), (0, 3), (0, 4), (0, 5), (0, 6), (0, 7), (1, 7), (2, 6), (3, 4), (5, 6), (2, 7), (1, 3), (4, 5)]
    s = "".join(line(f"M{pts[a][0]} {pts[a][1]}L{pts[b][0]} {pts[b][1]}", OFF, 2) for a, b in links)
    an(p, "nd", "0%,30%,100%{fill:#6b46d0}10%{fill:#ffe9b0}", 4.8, "linear")
    s += "".join(dot(x, y, 7.5, V, f'class="nd" style="animation-delay:{i * .6 - 4.8:.1f}s"') for i, (x, y) in enumerate(pts) if i)
    an(p, "th", "0%,100%{transform:scale(1)}50%{transform:scale(1.12)}", 2.4)
    return s + f'<g class="th" style="transform-origin:66px 62px">{dot(66, 62, 15, G)}{p.t(66, 68, "m", 18, "mask0", "d", at="middle")}</g>'


def distributed_task_scheduler(p):
    s = f'<circle cx="66" cy="66" r="42" fill="none" stroke="{OFF}" stroke-width="3"/>'
    an(p, "or", "to{transform:rotate(360deg)}", 9, "linear")
    s += '<g class="or" style="transform-origin:66px 66px">' + "".join(dot(*polar(66, 66, 42, a), 3.6, G2) for a in (12, 47, 95, 150, 171, 228, 290, 318)) + "</g>"
    for i in range(5):
        x, y = polar(66, 66, 42, -90 + i * 72)
        s += box(x - 12, y - 9, 24, 18, G if i == 0 else V, 4) + line(f"M{n(x - 6)} {n(y - 2)}h12M{n(x - 6)} {n(y + 3)}h7", C["mask0"], 2)
    an(p, "sp", "0%,100%{opacity:.35}50%{opacity:1}", 1.8)
    return s + f'<g class="sp">{p.t(66, 71, "DAG", 14, "silk", "b", at="middle")}</g>'


def glaz_dyavola(p):
    eye = "M14 66C34 36 98 36 118 66C98 96 34 96 14 66Z"
    p.defs.append(f'<clipPath id="eye"><path d="{eye}"/></clipPath>')
    an(p, "lk", "0%,16%{transform:translateX(-15px)}26%,46%{transform:translateX(15px)}56%,72%{transform:translateX(4px)}84%,100%{transform:translateX(-15px)}", 6)
    an(p, "bl", "0%,47%,53%,100%{transform:scaleY(1)}50%{transform:scaleY(.06)}", 6)
    s = f'<g class="bl" style="transform-origin:0 66px"><path d="{eye}" fill="#efe9ff"/><g clip-path="url(#eye)"><g class="lk">{dot(66, 66, 22, "#d8432f")}{"".join(line(f"M{n(polar(66, 66, 11, a)[0])} {n(polar(66, 66, 11, a)[1])}L{n(polar(66, 66, 21, a)[0])} {n(polar(66, 66, 21, a)[1])}", G, 1.8) for a in range(0, 360, 24))}<ellipse cx="66" cy="66" rx="4.5" ry="15" fill="#0a0418"/></g></g>{line(eye, G, 3)}</g>'
    return s + line("M30 28L40 40M66 20V34M102 28L92 40", V, 3)


def web_data_pipeline(p):
    s = ""
    an(p, "pg", "0%{transform:translateX(-26px);opacity:0}15%{opacity:1}55%{transform:translateX(22px);opacity:1}66%,100%{transform:translateX(34px);opacity:0}", 3, "linear")
    for i in range(3):
        s += f'<g class="pg" style="animation-delay:{-i}s">{box(16, 22 + i * 30, 22, 26, "#efe9ff", 3)}{line(f"M21 {29 + i * 30}h12M21 {35 + i * 30}h12M21 {41 + i * 30}h7", V, 2)}</g>'
    s += f'<path d="M52 20L80 48V84L52 112Z" fill="#2a1a5c" stroke="{G}" stroke-width="2.6" stroke-linejoin="round"/>'
    an(p, "rw", "0%,20%{transform:scaleX(0)}40%,92%{transform:scaleX(1)}100%{transform:scaleX(0)}", 6)
    return s + "".join(box(88, 34 + i * 13, 32, 8, V if i != 2 else GRN, 2, f'class="rw" style="transform-origin:88px 0;animation-delay:{i * .5 - 6:.1f}s"') for i in range(5))


def flutter_ble_heart_rate(p):
    d = "M8 78H34L40 70L46 78H52L58 86L66 44L74 100L80 78H90L97 68L104 78H124"
    an(p, "hr", "0%{stroke-dashoffset:130}100%{stroke-dashoffset:0}", 1.9, "linear")
    s = line(d, OFF, 2.6) + line(d, GRN, 3.4, 'pathLength="100" stroke-dasharray="30 130" stroke-dashoffset="130" class="hr"')
    an(p, "bt", "0%,30%,100%{transform:scale(1)}10%{transform:scale(1.2)}", 1.9)
    return s + f'<g class="bt" style="transform-origin:100px 32px"><path d="M100 46C84 35 84 22 93 20C97 19 100 23 100 25C100 23 103 19 107 20C116 22 116 35 100 46Z" fill="{RED}"/></g>' + p.t(14, 38, "72", 26, "silk", "d")


def netprobe(p):
    s = "".join(f'<circle cx="66" cy="66" r="{r}" fill="none" stroke="{OFF}" stroke-width="1.8"/>' for r in (16, 32, 48)) + line("M66 18V114M18 66H114", OFF, 1.4)
    an(p, "rd", "to{transform:rotate(360deg)}", 4, "linear")
    x, y = polar(66, 66, 48, -38)
    s += f'<g class="rd" style="transform-origin:66px 66px"><path d="M66 66L{n(x)} {n(y)}A48 48 0 0 1 114 66Z" fill="{V}" fill-opacity=".45"/>{line("M66 66H114", G2, 2.6)}</g>'
    an(p, "bp", "0%{opacity:1}70%,100%{opacity:.12}", 4, "linear")
    return s + "".join(dot(*polar(66, 66, r, a), 4.6, G, f'class="bp" style="animation-delay:{a / 90 - 4:.2f}s"') for r, a in ((38, 40), (24, 118), (42, 165), (30, 230), (44, 300), (18, 340)))


def email_deliverability_checker(p):
    s = box(18, 20, 96, 56, "#2a1a5c", 6, f'stroke="{S2}" stroke-width="2.6"') + line("M20 24L66 56L112 24", S2, 2.6)
    an(p, "ck", "0%,8%{opacity:.12}16%,92%{opacity:1}100%{opacity:.12}", 5, "linear")
    for i, t in enumerate(("SPF", "DKIM", "DMARC")):
        x = 24 + i * 42
        s += f'<g class="ck" style="animation-delay:{i * .8 - 5:.1f}s">{dot(x, 94, 9, GRN)}{line(f"M{x - 4} 94l3 3.4l5.5-6.6", C["mask0"], 2.6)}</g>' + p.t(x, 119, t, 11, S2, "b", at="middle")
    return s


def slot_math_demo(p):
    s = ""
    syms = ["7", "A", "K", "Q", "9"]
    for i in range(3):
        x = 15 + i * 36
        p.defs.append(f'<clipPath id="r{i}"><rect x="{x}" y="22" width="30" height="72" rx="4"/></clipPath>')
        strip = "".join(p.t(x + 15, 44 + k * 26, syms[(k * 3 + i) % 5] if k not in (1, 9) else "7", 22, G if k in (1, 9) else "silk2", "d", at="middle") for k in range(-1, 11))
        an(p, f"s{i}", f"0%{{transform:translateY(-208px)}}{26 + i * 12}%,100%{{transform:none}}", 6, "cubic-bezier(.2,.6,.2,1)")
        s += box(x, 22, 30, 72, "#1c0f42", 4) + f'<g clip-path="url(#r{i})"><g class="s{i}">{strip}</g></g>' + f'<rect x="{x}" y="22" width="30" height="72" rx="4" fill="none" stroke="{S2}" stroke-width="2"/>'
    an(p, "wl", "0%,54%,100%{opacity:0}60%,74%,88%{opacity:1}67%,81%{opacity:.2}", 6, "linear")
    return s + line("M10 62H122", G, 3, 'class="wl"') + p.t(66, 116, "RTP, exact", 12.5, "silk2", "b", at="middle")


def table_games_math(p):
    s, k = "", 18
    for i in range(k):
        (x0, y0), (x1, y1) = polar(66, 66, 50, 360 * i / k), polar(66, 66, 50, 360 * (i + 1) / k)
        s += f'<path d="M66 66L{n(x0)} {n(y0)}A50 50 0 0 1 {n(x1)} {n(y1)}Z" fill="{GRN if i == 0 else "#d8432f" if i % 2 else "#1c0f42"}"/>'
    an(p, "wh", "to{transform:rotate(360deg)}", 11, "linear")
    an(p, "bal", "0%{transform:rotate(0)}70%,100%{transform:rotate(-1090deg)}", 11, "cubic-bezier(.2,.5,.35,1)")
    s = f'<g class="wh" style="transform-origin:66px 66px">{s}{dot(66, 66, 29, "#2a1a5c", f'stroke="{G}" stroke-width="2.4"')}{line("M66 47V85M47 66H85", G, 3)}{dot(66, 66, 6, G)}</g>'
    return f'<circle cx="66" cy="66" r="54" fill="none" stroke="{G}" stroke-width="4"/>{s}<g class="bal" style="transform-origin:66px 66px">{dot(66, 24, 4.6, "#fff")}</g>'


def mt5_claude_bridge(p):
    s = candles(CND[:5], 14, 15, 112, 9)
    an(p, "tk", "0%,12%{transform:scale(0)}24%,92%{transform:scale(1)}100%{transform:scale(0)}", 5)
    s += f'<g class="tk" style="transform-origin:62px 62px"><path d="M58 16H118A5 5 0 0 1 123 21V50A5 5 0 0 1 118 55H74L62 66V55H58A5 5 0 0 1 53 50V21A5 5 0 0 1 58 16Z" fill="{V}"/>'
    return s + "".join(line(f"M61 {26 + i * 9.5}h{w}", C["mask0"], 3) for i, w in enumerate((52, 42, 30))) + "</g>"


def draw(d):
    sizes = []
    for name, about in TEXT.items():
        live = d["projects"].get(name, {})
        p = Panel(f"card-{name}", 415, 160, f"{name}: {about}")
        p.board(holes=False)
        p.defs.append('<clipPath id="pic"><rect width="132" height="132" rx="9"/></clipPath>')
        p += f'<g transform="translate(14 14)"><rect width="132" height="132" rx="9" fill="{C["cell"]}" stroke="{C["trace"]}"/><g clip-path="url(#pic)">{globals()[name.replace("-", "_")](p)}</g></g>'
        size = min(17, 17 * 238 / width(name, 17, "d"))
        p.text(162, 37, name, size, "silk", "d")
        lines = wrap(about, 243, 12.2)
        assert len(lines) < 5, name
        for i, s in enumerate(lines):
            p.text(162, 60 + i * 17.2, s, 12.2, "silk2")
        lang = live.get("language") or ""
        if lang:
            p += dot(167, 138, 5, LANG.get(lang, S2))
            p.text(178, 142, lang, 11.7, "silk")
        x = 401
        for icon, v in (("star", live.get("stars", 0)), ("down", live.get("downloads", 0))):
            if v < 2:
                continue
            t = f"{v / 1000:.1f}k" if v >= 1000 else str(v)
            p.text(x, 142, t, 11.7, "silk", at="end")
            x -= width(t, 11.7) + 11
            p += (f'<path d="M0-6L1.7-2.1L5.9-1.8L2.7 1L3.7 5.1L0 2.9L-3.7 5.1L-2.7 1L-5.9-1.8L-1.7-2.1Z" fill="{G}" transform="translate({n(x)} 138)"/>' if icon == "star"
                  else line(f"M{n(x)} 132V141M{n(x - 3.8)} 137.5L{n(x)} 141.5L{n(x + 3.8)} 137.5M{n(x - 4.5)} 144H{n(x + 4.5)}", G, 1.8))
            x -= 18
        sizes.append(p.save())
    return [sum(sizes)]
