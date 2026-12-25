# © Cyber_Lord. All rights reserved, see LICENSE. https://github.com/vladimir120307-droid
"""Technologies as trees of light: one bright root per field, a rope of fine fibers, a star per technology.

One engine for all sheets. A growth direction only places the leaves, the title and the hubs the rope runs
through; fibers, glow, comets and the test that no line touches a word are shared. Logos from Simple Icons (CC0).
"""
import json
import math
import re

from .kit import C, HERE, Panel, n, width

LOGO = json.loads((HERE / "logos.json").read_text(encoding="utf-8"))
# "logo:Label", or just "Label"
SHEETS = [
    ("languages", "Languages", "python:Python|typescript:TypeScript|javascript:JavaScript|dart:Dart|cplusplus:C++20|c:C|rust:Rust|go:Go|dotnet:C#|kotlin:Kotlin|gnubash:Bash|PowerShell|solidity:Solidity|SQL|MQL5|Assembly|html5:HTML|css:CSS|webassembly:WebAssembly"),
    ("frameworks", "Frameworks and backend", "fastapi:FastAPI|flask:Flask|django:Django|express:Express|nodedotjs:Node.js|nestjs:NestJS|dotnet:.NET 8|react:React|nextdotjs:Next.js|vuedotjs:Vue|vite:Vite|tailwindcss:Tailwind|flutter:Flutter|qt:Qt|gRPC|WebSocket|REST|trpc:tRPC|graphql:GraphQL"),
    ("databases", "Databases and messaging", "postgresql:PostgreSQL|mongodb:MongoDB|redis:Redis|sqlite:SQLite|mysql:MySQL|clickhouse:ClickHouse|influxdb:InfluxDB|TimescaleDB|duckdb:DuckDB|apachearrow:Arrow|Parquet|supabase:Supabase|rabbitmq:RabbitMQ|apachekafka:Kafka|NATS|sqlalchemy:SQLAlchemy|drizzle:Drizzle"),
    ("devops", "DevOps and infrastructure", "docker:Docker|kubernetes:Kubernetes|linux:Linux|nginx:Nginx|amazonwebservices:AWS|githubactions:GitHub Actions|terraform:Terraform|ansible:Ansible|grafana:Grafana|prometheus:Prometheus|sentry:Sentry|cloudflare:Cloudflare|Helm|GitLab CI|Loki|Caddy|Traefik|Hetzner"),
    ("embedded", "Embedded and hardware", "espressif:ESP32|stmicroelectronics:STM32|arduino:Arduino|raspberrypi:Raspberry Pi|RP2040|AVR|FreeRTOS|Zephyr|ESP-IDF|platformio:PlatformIO|kicad:KiCad|I2C|SPI|I2S|JTAG|SWD|OTA|Secure boot"),
    ("industrial", "Industrial and wireless", "Modbus TCP|Modbus RTU|RS-485|PLC|HMI|mqtt:MQTT|CoAP|bluetooth:Bluetooth LE|WiFi CSI|UWB|LoRaWAN|NB-IoT|SNMP|PC/SC|NFC|GNSS|IMU|Steppers and servos"),
    ("automotive", "Automotive and ECU", "CAN bus|UDS ISO 14229|OBD-II|KWP2000|J1939|DoIP|J2534|K-Line|Bosch EDC17|MED17|SIMOS|Delphi|WinOLS|TunerPro|ECM Titanium|PCMflash|DBC|BLF|Vector CANoe"),
    ("reverse", "Reverse engineering", "Ghidra|IDA Pro|Radare2|Binary Ninja|x64dbg|WinDbg|GDB|OpenOCD|J-Link|arm:ARM Cortex|TriCore|PowerPC|RH850|x86-64|RISC-V|MIPS|wireshark:Wireshark|LLDB|JEB|Lauterbach"),
    ("trading", "Trading and crypto", "binance:Binance|Bybit|OKX|Hyperliquid|IBKR|MetaTrader 5|tradingview:TradingView|Databento|ethereum:Ethereum|solana:Solana|Anchor|web3dotjs:Web3|Foundry|Hardhat|DeFi|MEV"),
    ("ai", "AI and data", "pytorch:PyTorch|tensorflow:TensorFlow|scikitlearn:scikit-learn|huggingface:Transformers|onnx:ONNX|ollama:Ollama|modelcontextprotocol:MCP|OpenAI API|anthropic:Anthropic API|pandas:Pandas|numpy:NumPy|polars:Polars|scipy:SciPy|jupyter:Jupyter|XGBoost|CatBoost"),
    ("vision", "Vision, 3D and CAD", "opencv:OpenCV|ArUco|threedotjs:three.js|webgl:WebGL|Manifold|trimesh|Shapely|CloudCompare|KiCad boards|3MF|STL|Point clouds|ICP"),
    ("security", "Security and compliance", "EN 18031|EU CRA|SBOM CycloneDX|SARIF|owasp:OWASP ASVS|CVSS 4.0|HMAC|RSA / ECDSA|AES|SPF|DKIM|DMARC|MTA-STS"),
    ("apps", "Desktop and mobile", "WPF|WebView2|WMI|qt:Qt6|PySide6|electron:Electron|NSIS|flutter:Flutter|Riverpod|BLoC|android:Android|jetpackcompose:Compose|Health Connect|Browser extensions"),
    ("tools", "Tools and services", "git:Git|github:GitHub|VS Code|vim:Vim|Postman|selenium:Selenium|Playwright|pytest:pytest|vitest:Vitest|ruff:Ruff|cmake:CMake|ffmpeg:FFmpeg|telegram:Telegram|stripe:Stripe|firebase:Firebase"),
]
RED = {"automotive", "reverse", "security"}      # what gets taken apart; everything else gets built
GROW = dict(languages="up", frameworks="right", databases="left", devops="both", embedded="down", industrial="right", automotive="left",
            reverse="both", trading="up", ai="right", vision="left", security="down", apps="both", tools="up")
FLAT = set("arm sqlalchemy go dotnet kicad webgl cloudflare arduino polars mysql scikitlearn tradingview drizzle".split())   # wide wordmarks, drawn larger
FS, TS, PITCH, GAP, EDGE, LOW = 14, 32, 25, 54, 24, 210      # name, title, row pitch, channel for the rope, margin, least height


class Leaf:
    n, path = 0, None

    def __init__(self, item, fs):
        self.slug, _, self.label = item.rpartition(":")
        self.k = fs / 16.8 * (1.28 if self.slug in FLAT else 1)               # scale of the 24 x 24 logo
        self.gap = 11 + 24 * self.k + 7 if self.slug else 13                  # from the star to the name
        self.w = width(self.label, fs)
        self.room = self.gap + self.w                                         # from the star to the end of the name


class Plan:
    """Where things stand: leaves, hubs, title. No randomness here."""

    def __init__(self, title, items, w=880, fs=FS):
        self.title, self.leaves = title + ".", [Leaf(i, fs) for i in items]
        self.w, self.h, self.fs, self.boxes = w, 0, fs, []
        self.chains, self.along, self.sy, self.limb = [], "x", 1, False       # hubs from the root on, growth axis, up or down, horizon

    def side(self, lf, x, y, s, at):
        """Leaf with its name beside it, to the right (s = 1) or to the left (s = -1); at = (chain, hub) it grows from."""
        lf.at, lf.s, lf.x, lf.y = at, s, x, y
        lf.icon, lf.name = (x + s * (11 + 12 * lf.k), y), (x + s * lf.gap, y + self.fs * .355, "start" if s > 0 else "end")
        a, b = sorted((x + s * 11, x + s * lf.room))
        self.boxes.append((a, y - 9.5, b, y + 9.5))

    def stack(self, lf, x, y, s, at):
        """Leaf with its name under it (s = 1) or over it (s = -1)."""
        lf.at, lf.s, lf.x, lf.y = at, 0, x, y if lf.slug else y + s * 23
        base = y + (46 if s > 0 else -36)
        lf.icon, lf.name = (x, y + s * 20), (x, base, "middle")
        self.boxes.append((x - lf.w / 2, base - 11, x + lf.w / 2, base + 4))
        if lf.slug:
            self.boxes.append((x - 12 * lf.k, y + s * 20 - 11, x + 12 * lf.k, y + s * 20 + 11))

    def heading(self, x, y, at, lines, size=TS):
        """y is the baseline of the last line."""
        self.head = [(ln, x, y - (len(lines) - 1 - i) * size * 1.06, at, size) for i, ln in enumerate(lines)]
        for ln, x, y, at, size in self.head:
            w = width(ln, size, "u", -18)
            x -= {"start": 0, "middle": .5, "end": 1}[at] * w
            self.boxes.append((x - 2, y - size * .8, x + w + 2, y + size * .12))


def halves(title, size=TS):
    """The title in two lines, the second one starts with "and"; in one line if it is short."""
    words = title.split()
    if width(title, size, "u", -18) < 165 or len(words) < 2:
        return [title]
    i = words.index("and") if "and" in words else len(words) // 2
    return [" ".join(words[:i]), " ".join(words[i:])]


# ---- growth directions ------------------------------------------------------------
def right(pl, s=1):
    """Root at one side; the rope feeds a near fan, runs on through an open channel and ends in a far one."""
    N, W = len(pl.leaves), pl.w
    m = max(1, round((N - 2.4) / 4))                     # rows of the near fan above and below the rope
    near, far = 2 * m, N - 2 * m
    ext = max(GAP / 2 + m * PITCH, far * PITCH / 2, LOW / 2 - 21)
    pl.h = math.ceil(2 * ext + 42)
    cy, lines = pl.h / 2, halves(pl.title)
    zone = 54 + max(118, *(width(x, TS, "u", -18) for x in lines))
    rows = [(0, cy + q * (GAP / 2 + (j + .5) * PITCH)) for q in (-1, 1) for j in range(m)[::q]]
    rows += [(1, cy + (j - (far - 1) / 2) * 2 * ext / far) for j in range(far)]
    order = pl.leaves if s > 0 else pl.leaves[far:] + pl.leaves[:far]          # always read from left to right
    sag = lambda k, y: (50 if k else 40) * ((y - cy) / ext) ** 2
    ends = [max(lf.room - sag(k, y) for lf, (q, y) in zip(order, rows) if q == k) for k in (0, 1)]
    fan = (W - EDGE - zone - ends[0] + 30 - ends[1]) / 2
    hub2 = zone + fan + ends[0] - 30
    X = lambda a: a if s > 0 else W - a
    for lf, (k, y) in zip(order, rows):
        pl.side(lf, X((hub2 if k else zone) + fan - sag(k, y)), y, s, (0, k + 1))
    pl.chains = [[(X(46), cy + 5), (X(zone), cy - 3), (X(hub2), cy + 2)]]
    pl.heading(X(38), cy - 27, "start" if s > 0 else "end", lines)


def left(pl):
    right(pl, -1)


def both(pl):
    """Root in the middle, a wing to each side."""
    W, nl = pl.w, (len(pl.leaves) + 1) // 2
    pl.h = H = max(LOW, nl * PITCH + 42)
    cy = H * .58
    pl.chains = [[(W / 2, cy), (W / 2 + s * 74, cy - 4)] for s in (-1, 1)]
    for k, (s, part) in enumerate(((-1, pl.leaves[:nl]), (1, pl.leaves[nl:]))):
        ys = [21 + (j + .5) * (H - 42) / len(part) for j in range(len(part))]
        sag = lambda y: 74 * (2 * y / H - 1) ** 2
        reach = W / 2 - EDGE - max(lf.room - sag(y) for lf, y in zip(part, ys))
        for lf, y in zip(part, ys):
            pl.side(lf, W / 2 + s * (reach - sag(y)), y, s, (k, 1))
    pl.heading(W / 2, cy - 46, "middle", halves(pl.title))


def up(pl, s=-1):
    """Root below (s = -1) or above (s = 1): a half sun. Flat rays end in names beside them, steep ones in two staggered rows."""
    N, W = len(pl.leaves), pl.w
    if N < 7:
        return both(pl)
    k = min(4, max(2, round((N - 9.6) / 2)))             # leaves at each side
    L, top, R = pl.leaves[:k], pl.leaves[k:N - k], pl.leaves[N - k:]
    m, lift = len(top), 22 * max(0, k - 3)
    hs = [-5 + j * (PITCH - .5) for j in range(k)][::s]  # heights of the side leaves over the root
    sag = lambda h: 34 * (max(0, h) / 68) ** 1.7
    reach = max(lf.room - sag(h) for part in (L, R) for lf, h in zip(part, hs))
    low = [i % 2 == 0 for i in range((m + 1) // 2)]      # inner row first, mirrored around the middle
    low += low[::-1][m % 2:]
    high = lambda i, t: lift + (90 - 10 * t if low[i] else 144 - 26 * t)
    w = [max(26, lf.w) for lf in top]
    inset = EDGE + reach + sag(max(hs)) * .6 + 24
    a, b = inset + w[0] / 2, W - inset - w[-1] / 2
    xs, need = [a + (b - a) * i / (m - 1) for i in range(m)], []
    for i in range(1, m):
        t = max((2 * i / (m - 1) - 1) ** 2, (2 * (i - 1) / (m - 1) - 1) ** 2)
        apart = low[i] == low[i - 1] or abs(high(i, t) - high(i - 1, t)) < 49          # the names would stand side by side
        need.append((i - 1, i, (w[i] + w[i - 1]) / 2 + 12 if apart else w[i if low[i] else i - 1] / 2 + 12))
        if i > 1 and low[i - 2] == low[i]:
            need.append((i - 2, i, (w[i] + w[i - 2]) / 2 + 16))
    for _ in range(400):                                 # even spacing, then push apart what is too close
        for i, j, q in need:
            d = max(0, q - xs[j] + xs[i]) / 2
            xs[i] -= d * (i > 0)
            xs[j] += d * (j < m - 1)
    if any(q - xs[j] + xs[i] > 3 for i, j, q in need):   # too much text for a half sun
        return both(pl)
    pl.along, pl.sy, pl.limb, pl.h = "y", s, s < 0, 278 + lift
    root = pl.h - 68 if s < 0 else 74
    for q, part in ((-1, L), (1, R)):
        for lf, h in zip(part, hs):
            pl.side(lf, W / 2 + q * (W / 2 - EDGE - reach - sag(h)), root + s * h, q, (0, 0))
    for i, lf in enumerate(top):
        pl.stack(lf, xs[i], root + s * high(i, ((xs[i] - W / 2) / ((b - a) / 2)) ** 2), s, (0, 0))
    pl.chains = [[(W / 2, root)]]
    pl.heading(W / 2, pl.h - 21 if s < 0 else 43, "middle", [pl.title])


def down(pl):
    up(pl, 1)


def phone(pl):
    """Root on top, a bell of fibers hangs between two columns of names."""
    W, rows, q, top = pl.w, len(pl.leaves) // 2, 35, 136
    pl.along, last = "y", pl.leaves[-1]
    bell = [34 + 46 * math.sin(math.pi * (.36 + .52 * j / max(1, rows - 1))) for j in range(rows)]
    room = [min(bell[j], *(W / 2 - 18 - lf.room for lf in pl.leaves[2 * j:2 * j + 2])) for j in range(rows)]
    for i, lf in enumerate(pl.leaves[:rows * 2]):
        j, s = i // 2, i % 2 * 2 - 1
        pl.side(lf, W / 2 + s * min(room[k] + 11 * abs(j - k) for k in range(rows)), top + j * q, s, (0, 0))      # a long name narrows the bell softly
    pl.h = top + rows * q - 4
    if len(pl.leaves) % 2:
        pl.stack(last, W / 2, top + rows * q - (0 if last.slug else 20), 1, (0, 0))
        pl.h += 68 if last.slug else 50
    pl.chains = [[(W / 2, 82)]]
    pl.heading(W / 2, 48, "middle", [pl.title], 28)


# ---- light ---------------------------------------------------------------------------
def pt(seg, t):
    """A point of a cubic curve."""
    a, b, c, d = (1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3
    return tuple(a * p + b * q + c * r + d * e for p, q, r, e in zip(*seg))


def D(segs):
    """Cubic curves that follow each other, as path data."""
    q = lambda p: f"{n(p[0])} {n(p[1])}"
    return f"M{q(segs[0][0])}" + "".join(f"C{q(b)} {q(c)} {q(d)}" for _, b, c, d in segs)


class Tree:
    """The fibers of a plan. Every line is tested against every word and every star before it is drawn."""

    def __init__(self, p, pl):
        self.p, self.pl, self.r = p, pl, p.rnd
        self.leaf, self.rope, self.fine, self.dust = [[] for _ in range(6)], [[] for _ in range(4)], [[], []], [[], []]
        self.strands = []                                  # rope fibers: (chain, points and slopes at the hubs, curves)

    def free(self, seg, pad=5, own=None):
        w, h = self.p.w, self.p.h
        stars = [(lf.x, lf.y) for lf in self.pl.leaves if lf is not own]
        for k in range(1, 27):
            x, y = pt(seg, k / 26)
            if not (7 < x < w - 7 and 7 < y < h - 7) or any(a - pad < x < c + pad and b - pad < y < d + pad for a, b, c, d in self.pl.boxes) \
                    or any(abs(x - a) < 6 and abs(y - b) < 6 for a, b in stars):
                return False
        return True

    def ropes(self, count=20):
        """Fibers that leave the root as a spray, close up at the next hub and run on, a little fewer after each."""
        r = self.r
        for c, chain in enumerate(self.pl.chains):
            for k in range(count if len(chain) > 1 else 0):
                st, segs = [(chain[0], r.uniform(-.40, .40))], []
                for h, (x, y) in enumerate(chain[1:], 1):
                    if h > 1 and k >= count * .75:
                        break
                    st.append(((x + r.uniform(-16, 16), y + r.gauss(0, 2.4)), r.uniform(-.16, .16)))
                    (p0, s0), (p1, s1) = st[-2:]
                    u, v = (r.uniform(.28, .5) * (p1[0] - p0[0]) for _ in "uv")
                    segs.append((p0, (p0[0] + u, p0[1] + s0 * abs(u)), (p1[0] - v, p1[1] - s1 * abs(v)), p1))
                self.strands.append((c, st, segs))
                self.rope[k % 4].append(D(segs))

    def bend(self, lf, p0, slope, t):
        """One fiber from a hub to a leaf. t grows from 0 to 1 while no free way is found and widens the search."""
        r, (x0, y0), x1, y1 = self.r, p0, lf.x, lf.y
        dx, dy = x1 - x0, y1 - y0
        j = lambda a: r.uniform(-a, a)
        if self.pl.along == "x":
            u = (.46 + j(.14)) * dx
            b, c = (x0 + u, y0 + slope * abs(u) + .04 * dy + j(4)), (x1 - (.40 + j(.12)) * dx, y1 - .16 * dy + j(9 * (1 - t)))
        elif lf.s and self.p.small:                            # upper leaves: over the shoulder of the bell; lower ones: down inside it
            q = min(1, dy / 260)
            b = (x0 + (r.uniform(.45, .8) * (1 - q) + r.uniform(0, .75) * q) * (1 - t) * dx, y0 + (.10 + .34 * q + j(.08) + t * r.uniform(0, .4)) * dy)
            c = (x1 - (r.uniform(.02, .14 + .3 * q) + t * r.uniform(0, .6)) * dx, y1 - r.uniform(.32, .52) * min(dy, 90) * (1 - t))
        elif lf.s:                                             # flat rays arch like a fountain or sag like a garland
            b = (x0 + (.30 + j(.12)) * dx, y0 + .5 * dy + self.pl.sy * r.uniform(14, 46))
            c = (x1 - (.34 + j(.10)) * dx, y1 + self.pl.sy * r.uniform(8, 24))
        else:
            b = (x0 + (.30 + j(.10) + t * r.uniform(0, .45)) * dx + j(11), y0 + (.52 + j(.2) - t * r.uniform(0, .42)) * dy)
            c = (x1 - (.04 + j(.05)) * dx + j(8), y1 - (.55 + j(.15)) * dy)
        return p0, b, c, (x1, y1)

    def reach(self, lf, count):
        """Fibers to one leaf: the same two ends, different bellies. Some leaves get more light than others."""
        r, (c, h) = self.r, lf.at
        pool = [q for q in self.strands if q[0] == c and len(q[1]) > h] or [(c, [(self.pl.chains[c][0], 0)], [])]
        dim = r.choice((0, 0, 1, 1, 2))
        for _ in range(count):
            for t in range(120):
                _, st, segs = r.choice(pool)
                seg = self.bend(lf, *st[h], t / 120)
                if self.free(seg, own=lf):
                    self.leaf[min(5, lf.n + dim)].append(D([seg]))
                    lf.path = lf.path or segs[:h] + [seg]
                    lf.n += 1
                    break

    def hairs(self, count):
        """Fine fibers without a leaf, a grain of light at the tip: some hang from the root, the rest fray off the hubs."""
        r, h, got = self.r, self.p.h, 0
        for _ in range(count * 12):
            c, st, _ = r.choice(self.strands) if self.strands else (0, [(self.pl.chains[0][0], 0)], [])
            q = r.randrange(len(st))
            (x0, y0), slope = st[q]
            if self.pl.along == "x":
                s = 1 if self.pl.chains[c][1][0] > self.pl.chains[c][0][0] else -1
                if q:                                          # stays inside the fan
                    dx = s * r.uniform(70, 230)
                    dy, u = r.uniform(-.52, .52) * abs(dx), r.uniform(.4, .6) * dx
                    b, c = (x0 + u, y0 + slope * abs(u) + r.uniform(-3, 3)), (x0 + dx * r.uniform(.55, .75), y0 + dy * r.uniform(.7, .95))
                else:
                    a = r.random()
                    dx, dy = s * (20 + 190 * a), (h - 18 - y0) * math.sin(math.pi * (.12 + .8 * a)) * r.uniform(.45, 1)
                    b, c = (x0 + dx * r.uniform(.45, .7), y0 + r.uniform(0, 8)), (x0 + dx * r.uniform(.9, 1), y0 + dy * r.uniform(.3, .55))
            elif self.p.small:
                dx, dy = r.uniform(-58, 58), 46 + (h - y0 - 84) * r.random() ** .6
                b, c = (x0 + r.uniform(-12, 12), y0 + r.uniform(.4, .7) * dy), (x0 + r.uniform(.4, .8) * dx, y0 + r.uniform(.65, .85) * dy)
            else:
                a, s = r.uniform(-1, 1), self.pl.sy
                dx, dy = a * 400, s * r.uniform(10, 176) * (1 - .55 * a * a)
                b, c = (x0 + r.uniform(.15, .4) * dx, y0 + r.uniform(.4, .8) * dy + s * 8), (x0 + r.uniform(.75, .95) * dx, y0 + r.uniform(.5, .9) * dy)
            seg = (x0, y0), b, c, (x0 + dx, y0 + dy)
            if self.free(seg, 6):
                self.fine[got % 2].append(D([seg]))
                self.dust[got % 2].append(f"M{n(x0 + dx)} {n(y0 + dy)}h0")
                got += 1
                if got == count:
                    break

    def draw(self):
        """All fibers in a few layers of different brightness; the glow is the same paths again, wide and faint."""
        p, use = self.p, {}
        for name, layers in (("a", self.leaf), ("b", self.rope), ("w", self.fine)):
            for i, ds in enumerate(layers):
                if ds:
                    p.define(f'<path id="{name}{i}" d="{"".join(ds)}"/>')
                use[name + str(i)] = f'<use href="#{name}{i}"/>' if ds else ""
        layer = lambda ids, w, o: f'<g stroke-width="{w}" stroke-opacity="{o}">{"".join(use[i] for i in ids.split())}</g>'
        p.rule("@keyframes sway{50%{transform:translate(2.4px,-2px)}}.sw{animation:sway 11s ease-in-out infinite}")
        p.rule("@keyframes fl{from{stroke-dashoffset:96}to{stroke-dashoffset:0}}.fl{stroke-dasharray:.1 95.9;animation:fl 5s linear infinite}")
        p += '<g fill="none" stroke="#eef3ff" stroke-linecap="round">'
        for i, o in enumerate((.3, .2)):
            p += f'<g class="sw" style="animation-delay:-{4 * i}s;animation-duration:{11 + 4 * i}s">{layer(f"w{i}", .6, o)}<path d="{"".join(self.dust[i])}" stroke-width="1.7" stroke-opacity=".75"/></g>'
        p += layer("a0 a2 b0 b2", 11, .015) + layer("a0 a2 b0 b2", 6, .024) + layer("a0 a1 a2 a3 a4 b0 b1 b2 b3", 2.6, .06)
        for i, o in enumerate((.8, .55, .42, .32, .25, .19)):
            p += layer(f"a{i}" + f" b{i}" * (i < 4), .8 if i else 1.05, o)
        for i in (0, 1):                                       # grains of light drift outward; one fiber per rope, or they would march in rows
            one = "".join(D(segs) for c in range(len(self.pl.chains)) for _, _, segs in [q for q in self.strands if q[0] == c][i:i + 1])
            p += f'<g class="fl" stroke="#fff" stroke-width="{1.9 - .3 * i:.1f}" stroke-opacity="{.75 - .2 * i:.2f}" style="animation-duration:{5 + 2.4 * i:.1f}s">{use[f"a{2 * i + 1}"]}' + (f'<path d="{one}"/>' if one else "") + "</g>"
        p += "</g>"


def hush(p, boxes):
    """No stars under the words or beside them, where they would read as punctuation."""
    hit = lambda x, y: any(a - 18 < float(x) < c + 18 and b - 5 < float(y) < d + 5 for a, b, c, d in boxes)
    p.out = [re.sub(r"M([\d.]+) ([\d.]+)h0", lambda m: "" if hit(m[1], m[2]) else m[0], s) for s in p.out]
    p.out = [s for s in p.out if not ((m := re.match(r'<circle class="tw" cx="([\d.]+)" cy="([\d.]+)"', s)) and hit(m[1], m[2]))]


def comets(p, pl, accent, run, step=2.1, most=16):
    """Now and then a light runs from the root to a leaf, its fiber stays lit for a moment and the leaf brightens."""
    k, r = C[accent], p.rnd
    go = [i for i, lf in enumerate(pl.leaves) if lf.n]
    r.shuffle(go)
    go = go[:most]
    T, phase = len(go) * step, r.uniform(0, step)              # neighbors on the page do not fire together
    at = lambda secs: f"{100 * (run + secs) / T:.2f}%"
    p.define(f'<linearGradient id="ct"><stop offset="0" stop-color="{k}" stop-opacity="0"/><stop offset="1" stop-color="{k}"/></linearGradient>')
    p.define('<g id="co"><path d="M-20 0L0-1.4L0 1.4Z" fill="url(#ct)"/><circle r="13" fill="url(#ca)"/><circle r="2" fill="#fff"/></g>')
    p.rule(f"@keyframes cm{{0%,{at(-.84 * run)}{{opacity:0}}{at(-.66 * run)},{at(0)}{{opacity:1}}{at(.4)},100%{{opacity:0}}}}.cm{{opacity:0;animation:cm {n(T)}s linear infinite}}")
    p.rule(f"@keyframes tr{{0%{{stroke-dashoffset:1;opacity:.9;animation-timing-function:cubic-bezier(.45,0,.55,1)}}{at(0)}{{stroke-dashoffset:0;opacity:.9}}{at(2.6)},100%{{stroke-dashoffset:0;opacity:0}}}}"
           f".tr{{fill:none;stroke:#fff;stroke-dasharray:1 1;stroke-dashoffset:1;animation:tr {n(T)}s linear infinite}}")
    p.rule(f"@keyframes li{{0%,{at(-.15)}{{opacity:0}}{at(.35)}{{opacity:1}}{at(1.1)}{{opacity:.85}}{at(3.8)},100%{{opacity:0}}}}.li{{opacity:0;animation:li {n(T)}s linear infinite}}")
    under, over = [], []
    for j, i in enumerate(go):
        lf = pl.leaves[i]
        d, t = D(lf.path), f"-{n(j * step + phase + r.uniform(0, .6))}s"
        p.define(f'<path id="t{i}" d="{d}" pathLength="1"/>')
        under.append(f'<g class="tr" style="animation-delay:{t}"><use href="#t{i}" stroke="{k}" stroke-width="7" stroke-opacity=".17"/><use href="#t{i}" stroke-width="1.5"/></g>')
        over.append(f'<g class="li" style="animation-delay:{t}"><circle cx="{n(lf.x)}" cy="{n(lf.y)}" r="30" fill="url(#ca)"/><use href="#sp" x="{n(lf.x)}" y="{n(lf.y)}"/><use href="#n{i}"/></g>')
        over.append(f'<g class="cm" style="animation-delay:{t}"><use href="#co"/><animateMotion path="{d}" dur="{n(T)}s" begin="{t}" repeatCount="indefinite" rotate="auto" calcMode="spline" keyPoints="0;1;1" keyTimes="0;{run / T:.4f};1" keySplines=".45 0 .55 1;0 0 1 1"/></g>')
    return "".join(under), "".join(over)


def halo(p, name, *stops):
    p.define(f'<radialGradient id="{name}">' + "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o, c, a in stops) + "</radialGradient>")


def horizon(p, x, y):
    """The limb of a planet the tree rises from."""
    p.define('<linearGradient id="hz"><stop offset="0" stop-color="#eef3ff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".75"/><stop offset="1" stop-color="#eef3ff" stop-opacity="0"/></linearGradient>')
    d = f"M{n(x - 390)} {n(y + 34)}Q{n(x)} {n(y - 34)} {n(x + 390)} {n(y + 34)}"
    p += f'<g fill="none" stroke="url(#hz)"><path d="{d}" stroke-width="9" stroke-opacity=".08"/><path d="{d}" stroke-width="3" stroke-opacity=".16"/><path d="{d}" stroke-width=".9"/></g>'


def sheet(key, title, items, small):
    pl = Plan(title, items, 440 if small else 880, 15.5 if small else FS)
    (phone if small else globals()[GROW[key]])(pl)
    p = Panel(f"stack-{key}" + "-s" * small, pl.w, pl.h, f"{title}: " + ", ".join(lf.label for lf in pl.leaves))
    accent = "red" if key in RED else "green"
    k = C[accent]
    halo(p, "ca", (0, k, .9), (.3, k, .3), (1, k, 0))
    halo(p, "lh", (0, "#fff", .6), (.3, "#fff", .16), (1, "#fff", 0))
    halo(p, "hb", (0, "#fff", .9), (.12, "#eef3ff", .36), (.45, C["ice"], .08), (1, C["ice"], 0))
    p.space(stars=.8)
    hush(p, pl.boxes)
    t = Tree(p, pl)
    t.ropes()
    for lf in pl.leaves:
        t.reach(lf, 5 if small else 6)
    t.hairs(60 if small else 90)
    trails, lights = comets(p, pl, accent, 3.6 if len(pl.chains[0]) > 2 else 2.8)
    if pl.limb:
        horizon(p, *pl.chains[0][0])
    t.draw()
    p += trails
    # stars, logos, names
    p.define('<g id="sp"><circle r="9" fill="url(#lh)"/><path d="M-8 0L0 .5L8 0L0-.5ZM0-8L.5 0L0 8L-.5 0Z" fill="#fff" fill-opacity=".8"/><circle r="1.6" fill="#fff"/></g>')
    p += "".join(f'<use href="#sp" x="{n(lf.x)}" y="{n(lf.y)}"/>' for lf in pl.leaves) + '<g fill-opacity=".84">'
    for i, lf in enumerate(pl.leaves):
        mark = f'<path d="{LOGO[lf.slug][1]}" transform="translate({n(lf.icon[0] - 12 * lf.k)} {n(lf.icon[1] - 12 * lf.k)})scale({lf.k:.3f})" fill="#fff"/>' if lf.slug else ""
        p += f'<g id="n{i}">{mark}{p.t(lf.name[0], lf.name[1], lf.label, pl.fs, "ink", at=lf.name[2])}</g>'
        if lf.n < 2:
            print(f"{p.name}: no free way to {lf.label}")
    p += "</g>"
    for ln, x, y, at, size in pl.head:
        p.text(x, y, ln, size, "ink", "u", at=at, track=-18)
    # hubs and the root
    for x, y in sorted({q for c in pl.chains for q in c[1:]}):
        p += f'<circle cx="{n(x)}" cy="{n(y)}" r="46" fill="url(#hb)"/><ellipse cx="{n(x)}" cy="{n(y)}" rx="70" ry="9" fill="url(#hb)"/>'
    x, y = pl.chains[0][0]
    p.rule("@keyframes br{50%{opacity:.62}}.br{animation:br 6s ease-in-out infinite}")
    p += f'<circle class="br" cx="{n(x)}" cy="{n(y)}" r="38" fill="url(#ca)"/><circle cx="{n(x)}" cy="{n(y)}" r="22" fill="url(#hb)"/><circle cx="{n(x)}" cy="{n(y)}" r="3.2" fill="#fff"/>'
    if pl.along == "y" and not small:
        p += f'<path d="M{n(x - 30)} {n(y)}l30-.9l30 .9l-30 .9Z" fill="#fff" fill-opacity=".8"/>'
    p += lights
    return p.save()


def draw(_):
    return [sheet(key, title, items.split("|"), small) for key, title, items in SHEETS for small in (False, True)]
