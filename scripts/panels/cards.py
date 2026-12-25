# © Cyber_Lord. All rights reserved, see LICENSE. https://github.com/vladimir120307-droid
"""Project cards: one film still per project over its name, what it does and its live numbers.

A scene is drawn in the units of the window, 383 x 200, with (0, 0) in the top left corner. Its base state is
the finished picture; motion only moves, turns or dims what is already there. One accent per scene:
red where the project takes things apart or looks for faults, green where it builds, trades or shows.
"""
import math
import random

from .kit import C, Panel, col, n, short, width, wrap

TEXT = {
    "yandex-music-downloader": "Saves music from Yandex Music, YouTube and 1800+ sites in FLAC or MP3. Browser extension, Windows, Android.",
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
RED = {"epson-l3250-reset", "serial-protocol-analyzer", "backtest-engine", "glaz-dyavola", "netprobe", "email-deliverability-checker"}
W, H, M = 383, 200, 16          # the window and the margin around it
CW, CH = 415, 360               # the card
BG = C["bg"]


# ---- paths -------------------------------------------------------------------------
def num(t):
    """Whole tenths as the shortest SVG number: -5 is -.5"""
    s = f"{abs(t) // 10 or ''}{f'.{abs(t) % 10}' if t % 10 else ''}" or "0"
    return "-" + s if t < 0 else s


def seq(v):
    out = ""
    for t in v:
        s = num(t)
        out += s if s[0] == "-" or not out else " " + s
    return out


def tenths(pts):
    q = [(round(a[0] * 10), round(a[1] * 10)) for a in pts]
    return [a for i, a in enumerate(q) if not i or a != q[i - 1]]


def line(pts, close=False):
    """A polyline in relative tenths: half the size of absolute coordinates."""
    q = tenths(pts)
    return f"M{seq(q[0])}l{seq([v for a, b in zip(q, q[1:]) for v in (b[0] - a[0], b[1] - a[1])] or (0, 0))}" + "z" * close


def dust(pts):
    """Points: strokes of zero length, the round caps make them discs."""
    q = tenths(pts)
    return f"M{seq(q[0])}h0" + "".join(f"m{seq((b[0] - a[0], b[1] - a[1]))}h0" for a, b in zip(q, q[1:])) if q else ""


def curve(pts, close=False):
    """A smooth curve through a few points."""
    q = [(a[0], a[1]) for a in pts]
    e = [q[-1]] + q + q[:2] if close else [q[0]] + q + [q[-1]]
    s = f"M{n(q[0][0])} {n(q[0][1])}C"
    for a, b, c, d in zip(e, e[1:], e[2:], e[3:]):
        s += seq([round(v * 10) for v in (b[0] + (c[0] - a[0]) / 6, b[1] + (c[1] - a[1]) / 6, c[0] - (d[0] - b[0]) / 6, c[1] - (d[1] - b[1]) / 6, c[0], c[1])]) + " "
    return s.strip() + "z" * close


def flow(pts):
    """A smooth line that is led by its points, for long wavy lines: cheaper than curve()."""
    q = [(round(a[0] * 10), round(a[1] * 10)) for a in pts]
    a, v = q[0], []
    for b, c in zip(q[1:], q[2:]):
        m = (b[0] + c[0]) // 2, (b[1] + c[1]) // 2
        v += [b[0] - a[0], b[1] - a[1], m[0] - a[0], m[1] - a[1]]
        a = m
    return f"M{seq(q[0])}q{seq(v)}"


def oval(cx, cy, rx, ry=None):
    ry = rx if ry is None else ry
    return f"M{n(cx - rx)} {n(cy)}a{n(rx)} {n(ry)} 0 1 1 {n(2 * rx)} 0a{n(rx)} {n(ry)} 0 1 1 {n(-2 * rx)} 0"


def girth(rx, ry):
    """The length of an ellipse, close enough for a loop without a jump."""
    return math.pi * (3 * (rx + ry) - math.sqrt((3 * rx + ry) * (rx + 3 * ry)))


def bend(x0, y0, x1, y1, x2, y2, x3, y3):
    return "M" + seq([round(v * 10) for v in (x0, y0)]) + "C" + seq([round(v * 10) for v in (x1, y1, x2, y2, x3, y3)])


def polar(cx, cy, r, a, q=1.0):
    """A point on a circle that is squashed by q; a in degrees, clockwise from the right."""
    return cx + r * math.cos(math.radians(a)), cy + r * q * math.sin(math.radians(a))


class Cam:
    """A pinhole camera: x right, y up, z away from the viewer. A positive pitch looks down on the scene."""

    def __init__(self, cx, cy, f, dist, pitch=0, yaw=0):
        a, b = math.radians(pitch), math.radians(yaw)
        self.m = cx, cy, f, dist, math.cos(a), math.sin(a), math.cos(b), math.sin(b)

    def __call__(self, x, y, z=0):
        cx, cy, f, dist, ca, sa, cb, sb = self.m
        x, z = x * cb - z * sb, x * sb + z * cb
        y, z = y * ca + z * sa, z * ca - y * sa
        k = f / (z + dist)
        return cx + x * k, cy - y * k, k


# ---- light -------------------------------------------------------------------------
def ink(p, d, o=.3, w=.7, c="white", x=""):
    """A thin stroke."""
    p += f'<path d="{d}" stroke-width="{w:g}" stroke-opacity="{o:.3g}"' + (f' stroke="{col(c)}"' if c != "white" else "") + (f" {x}" if x else "") + "/>"


def lit(p, d, c="white", w=1.1, o=1.0, x=""):
    """A line of light with its glow; the path is stored once."""
    i = f"k{len(p.defs)}"
    p.define(f'<path id="{i}" d="{d}"/>')
    k = f' stroke="{col(c)}"' if c != "white" else ""
    p += f'<g{k}{" " + x if x else ""}>' + "".join(f'<use href="#{i}" stroke-width="{n(w * a)}" stroke-opacity="{o * b:.3g}"/>' for a, b in ((8, .045), (3.4, .14), (1, 1))) + "</g>"


def fill(p, d, o=.1, c="white", x=""):
    p += f'<path d="{d}" fill="{col(c)}" fill-opacity="{o:.3g}" stroke="none"' + (f" {x}" if x else "") + "/>"


def solid(p, d, x=""):
    """Black that hides what is behind it."""
    p += f'<path d="{d}" fill="{BG}" stroke="none"' + (f" {x}" if x else "") + "/>"


def rad(p, x, y, r, *stops, c="white"):
    """Paint that fades with the distance from a point, for strokes and fills."""
    i = f"k{len(p.defs)}"
    p.define(f'<radialGradient id="{i}" gradientUnits="userSpaceOnUse" cx="{n(x)}" cy="{n(y)}" r="{n(r)}">' + "".join(f'<stop offset="{a:g}" stop-color="{col(c)}" stop-opacity="{o:g}"/>' for a, o in stops) + "</radialGradient>")
    return f"url(#{i})"


def lin(p, x1, y1, x2, y2, *stops, c="white"):
    """Paint that fades along a line."""
    i = f"k{len(p.defs)}"
    p.define(f'<linearGradient id="{i}" gradientUnits="userSpaceOnUse" x1="{n(x1)}" y1="{n(y1)}" x2="{n(x2)}" y2="{n(y2)}">' + "".join(f'<stop offset="{a:g}" stop-color="{col(c)}" stop-opacity="{o:g}"/>' for a, o in stops) + "</linearGradient>")
    return f"url(#{i})"


def halo(p, x, y, rx, ry=None, o=.3, c="white", a=""):
    """Soft light without a source."""
    k = col(c)
    p.define(f'<radialGradient id="g{k[1:]}"><stop offset="0" stop-color="{k}"/><stop offset=".12" stop-color="{k}" stop-opacity=".5"/><stop offset=".35" stop-color="{k}" stop-opacity=".16"/><stop offset=".65" stop-color="{k}" stop-opacity=".04"/><stop offset="1" stop-color="{k}" stop-opacity="0"/></radialGradient>')
    p += f'<ellipse cx="{n(x)}" cy="{n(y)}" rx="{n(rx)}" ry="{n(rx if ry is None else ry)}" fill="url(#g{k[1:]})" stroke="none" opacity="{o:.3g}"{" " + a if a else ""}/>'


def mist(p, x, y, rx, ry, o=.2, c="white"):
    """Faint light in the air behind a subject: no hot centre."""
    k = col(c)
    p.define(f'<radialGradient id="m{k[1:]}"><stop offset="0" stop-color="{k}" stop-opacity=".5"/><stop offset=".3" stop-color="{k}" stop-opacity=".33"/><stop offset=".65" stop-color="{k}" stop-opacity=".1"/><stop offset="1" stop-color="{k}" stop-opacity="0"/></radialGradient>')
    p += f'<ellipse cx="{n(x)}" cy="{n(y)}" rx="{n(rx)}" ry="{n(ry)}" fill="url(#m{k[1:]})" stroke="none" opacity="{o:.3g}"/>'


def spark(p, x, y, r=1.4, c="white", o=1, a=""):
    p += p.star(x, y, c, r, o, f'stroke="none"{" " + a if a else ""}')


def flare(p, x, y, k=1.0, c="white", size=1.0, a=""):
    """The brightest point of a scene: a core, a wide halo, a thin cross."""
    p += f"<g{' ' + a if a else ''}>"
    halo(p, x, y, 52 * size, o=.5 * k, c=c)
    halo(p, x, y, .7, 40 * size, o=.8 * k, c=c)
    halo(p, x, y, 56 * size, .6, o=.6 * k, c=c)
    spark(p, x, y, 1.7 * size ** .5, c)
    p += "</g>"


def veil(p, left=0, top=0, right=0, bottom=0):
    """Lets the drawing sink into black towards the edges of the window."""
    for i, (s, box, v) in enumerate(((left, (0, 0, left, H), "1 0"), (right, (W - right, 0, right, H), "0 1"), (top, (0, 0, W, top), "1 0"), (bottom, (0, H - bottom, W, bottom), "0 1"))):
        if s:
            a, b = v.split()
            p.define(f'<linearGradient id="v{i}" x2="{int(i < 2)}" y2="{int(i > 1)}"><stop offset="0" stop-color="{BG}" stop-opacity="{a}"/><stop offset="1" stop-color="{BG}" stop-opacity="{b}"/></linearGradient>')
            p += '<rect x="{}" y="{}" width="{}" height="{}" fill="url(#v{})" stroke="none"/>'.format(*map(n, box), i)


def sky(p, k=46, o=.5, clear=(0, 0, 0, 0)):
    """A few stars inside the window, none in the box x0, y0, x1, y1 that is kept for labels."""
    r, (x0, y0, x1, y1) = p.rnd, clear
    for m, w, a in ((k, .8, .5), (k // 3, 1.2, .9)):
        q = [(r.uniform(4, W - 4), r.uniform(4, H - 4)) for _ in range(m)]
        ink(p, dust([b for b in q if not (x0 < b[0] < x1 and y0 < b[1] < y1)]), a * o, w)


def label(p, x, y, text, c="ink2", at="middle", size=13):
    p += p.t(x, y, text.upper(), size, c, "m", at, 90, attrs='stroke="none"')


# ---- motion ------------------------------------------------------------------------
def key(p, name, frames, secs, ease="linear"):
    """A class that plays the keyframes over and over."""
    p.rule(f"@keyframes {name}{{{frames}}}.{name}{{animation:{name} {secs:g}s {ease} infinite}}")


def sway(p, name, dx, dy, secs):
    """Slow drift there and back; layers with different amplitudes read as depth."""
    key(p, name, f"0%,100%{{transform:translate({n(-dx)}px,{n(-dy)}px)}}50%{{transform:translate({n(dx)}px,{n(dy)}px)}}", secs, "ease-in-out")
    return f'class="{name}"'


def spin(p, name, secs, back=False):
    key(p, name, f"to{{transform:rotate({-360 if back else 360}deg)}}", secs)
    return f'class="{name}"'


def late(secs, still=""):
    """Starts a loop somewhere in the middle; still is how the element looks when nothing moves."""
    return f'style="animation-delay:{-secs:.2f}s{";" + still if still else ""}"'


def rush(p, d, length, secs, delay=0, c="white", w=1.1, dash=30, o=1.0, loop=False):
    """Comets that run along every branch of a path at once. Lengths are in units; loop is for closed paths. Thin ones do not glow."""
    i = f"k{len(p.defs)}"
    p.define(f'<path id="{i}" d="{d}"/>')
    gap = length - dash if loop else length * 1.7
    a, b = (0, -length) if loop else (dash, -gap)
    m = f"r{len(p.css)}"
    p.rule(f"@keyframes {m}{{from{{stroke-dashoffset:{n(a)}}}to{{stroke-dashoffset:{n(b)}}}}}")
    k = f' stroke="{col(c)}"' if c != "white" else ""
    p += f'<g{k} stroke-linecap="butt" stroke-dashoffset="{n(a)}" style="animation:{m} {secs:g}s linear {-delay:g}s infinite">'
    for part, wd, q in ((1, 1, .22), (.6, 1, .4), (.28, 1, 1), (.6, 2.4, .13), (.3, 4.4, .12))[:5 if w > 1 else 3]:
        p += f'<use href="#{i}" stroke-dasharray="0 {n(dash * (1 - part))} {n(dash * part)} {n(gap)}" stroke-width="{n(w * wd)}" stroke-opacity="{o * q:.3g}"/>'
    p += "</g>"


def sweep(p, x, y, dx, dy, secs, o=.9, c="white", delay=0, back=False):
    """Paint for lines: a soft band of light that travels from (x, y) by (dx, dy). The band is half as wide as the way."""
    i, e = f"k{len(p.defs)}", " calcMode=\"spline\" keyTimes=\"0;.5;1\" keySplines=\".45 0 .55 1;.45 0 .55 1\"" if back else ""
    way = f"{n(-.3 * dx)} {n(-.3 * dy)}", f"{n(1.05 * dx)} {n(1.05 * dy)}"
    p.define(f'<linearGradient id="{i}" gradientUnits="userSpaceOnUse" x1="{n(x)}" y1="{n(y)}" x2="{n(x + dx * .25)}" y2="{n(y + dy * .25)}">'
             + "".join(f'<stop offset="{a:g}" stop-color="{col(c)}" stop-opacity="{o * b:.3g}"/>' for a, b in ((0, 0), (.35, .25), (.62, 1), (.8, .4), (1, 0)))
             + f'<animateTransform attributeName="gradientTransform" type="translate" values="{";".join(way + way[:1] if back else way)}" dur="{secs:g}s" begin="{-delay:g}s"{e} repeatCount="indefinite"/></linearGradient>')
    return f"url(#{i})"


# ---- scenes ------------------------------------------------------------------------
def yandex_music_downloader(p):
    """Threads of sound from everywhere run into one needle that cuts a record."""
    r, cx, cy, q = p.rnd, 190, 130, .335
    nx, ny = polar(cx, cy, 124, -56, q)
    sky(p, 30)
    halo(p, nx, ny, 200, 120, .16)
    paint = rad(p, nx, ny, 210, (0, 1), (.1, .55), (.4, .26), (1, .1))
    src = [(4 + 375 * (i + r.random()) / 64, 8 + 30 * r.random() ** 1.5) for i in range(64)]
    way = [bend(x, y, x + (nx - x) * .04, y + 46, nx + (x - nx) * .13, ny - 52, nx, ny) for x, y in src]
    p += f'<path d="{"".join(way)}" stroke="{paint}" stroke-width=".6"/>'
    ink(p, dust(src), .75, 1.5)
    for i in range(3):
        rush(p, "".join(way[i * 2 + 1::9]), 230, 9, i * 3, w=.9, dash=34)
    # the record
    solid(p, oval(cx, cy, 160, 160 * q))
    ink(p, oval(cx, cy + 2.2, 160, 160 * q), .35, .7)
    ink(p, oval(cx, cy, 160, 160 * q), .8, .8)
    grooves = [46 + i * 3.15 for i in range(36) if i not in (10, 11, 22)]
    ink(p, "".join(oval(cx, cy, g, g * q) for g in grooves), .17, .5)
    for w, o in ((30, .16), (19, .2), (9, .26)):
        d = ""
        for g in grooves:
            for a in (22, 202):
                (x0, y0), (x1, y1) = polar(cx, cy, g, a - w, q), polar(cx, cy, g, a + w, q)
                d += f"M{n(x0)} {n(y0)}A{n(g)} {n(g * q)} 0 0 1 {n(x1)} {n(y1)}"
        ink(p, d, o, .6)
    p += f'<g transform="translate({cx} {cy})scale(1 {q})"><g {spin(p, "sp", 24)}>'
    ink(p, dust([polar(0, 0, r.uniform(50, 156), r.uniform(0, 360)) for _ in range(70)]), .6, 1.2)
    ink(p, oval(0, 0, 41), .5, .8)
    ink(p, "".join(line([polar(0, 0, g, a + t) for t in range(0, w, 6)]) for g, a, w in ((31, 200, 144), (25, 214, 116), (31, 60, 62), (25, 70, 42))), .75, 1.6)
    p += "</g></g>"
    ink(p, oval(cx, cy, 14, 14 * q) + oval(cx, cy, 43.5, 43.5 * q), .5, .6)
    spark(p, cx, cy, 1.5)
    # the groove that is being cut: it turns with the record, its head stays under the needle
    wave = []
    for i in range(900):
        a = i * .4
        e = (.35 + .65 * abs(math.sin(math.radians(a * 7)))) * (.55 + .45 * math.sin(math.radians(a * 31)))
        wave.append(polar(0, 0, 124 + 5.2 * e * math.sin(math.radians(a * 100)), a))
    p.define(f'<path id="cut" d="{line(wave, True)}" pathLength="360"/>')
    p.rule("@keyframes cut{from{stroke-dashoffset:56}to{stroke-dashoffset:416}}.cut{animation:cut 24s linear infinite}")
    p += f'<g transform="translate({cx} {cy})scale(1 {q})" stroke="{C["green"]}"><g class="sp">' + "".join(f'<use href="#cut" class="cut" stroke-dasharray="{a} {360 - a}" stroke-dashoffset="56" stroke-width="{w}" stroke-opacity="{o}"/>' for a, w, o in ((285, 1, .45), (200, 1.2, .6), (110, 1.4, .8), (110, 5, .16))) + "</g></g>"
    flare(p, nx, ny, 1.1)
    veil(p, 26, 0, 26, 0)


def plane(cam, a, b, h):
    """A flat sheet between two upright edges, a and b are its top corners: (u, v) in 0..1 to the screen."""
    return lambda u, v: cam(a[0] + (b[0] - a[0]) * u, a[1] - h * v, a[2] + (b[2] - a[2]) * u)


def pane(f, u0, v0, u1, v1, ru=0.0, rv=0.0):
    """A rectangle with round corners on a sheet."""
    out = []
    for cu, cv, a in ((u1 - ru, v0 + rv, -90), (u1 - ru, v1 - rv, 0), (u0 + ru, v1 - rv, 90), (u0 + ru, v0 + rv, 180)):
        out += [f(cu + ru * math.cos(math.radians(a + t)), cv + rv * math.sin(math.radians(a + t))) for t in (range(0, 91, 15) if ru else (0,))]
    return line(out, True)


def mimic(p):
    """A screen is read line by line, threads carry every element over to its lines of code."""
    r, cam = random.Random(3), Cam(180, 100, 330, 3.5)
    sky(p, 40)
    mist(p, 170, 100, 130, 98, .6)
    a, b, h = (-1.32, .86, -.3), (-.5, .86, .5), 1.72
    phone, code = plane(cam, a, b, h), plane(cam, (.2, .9, .62), (1.9, .9, -.55), 1.8)
    for i in range(3, 0, -1):                             # earlier frames of the recording
        f = plane(cam, (a[0] - .15 * i, a[1], a[2] + .1 * i), (b[0] - .15 * i, b[1], b[2] + .1 * i), h)
        solid(p, pane(f, 0, 0, 1, 1, .12, .06))
        ink(p, pane(f, 0, 0, 1, 1, .12, .06), .8 - .2 * i, .7)
    solid(p, pane(phone, 0, 0, 1, 1, .12, .06))
    fill(p, pane(phone, 0, 0, 1, 1, .12, .06), .045)
    lit(p, pane(phone, 0, 0, 1, 1, .12, .06), w=1.1)
    row = lambda f, v, *uu: "".join(line([f(x, v), f(y, v)]) for x, y in uu)
    disc = lambda u, v, x, y, k=20: line([phone(u + x * math.cos(t / k * math.tau), v + y * math.sin(t / k * math.tau)) for t in range(k)], True)
    ink(p, row(phone, .045, (.4, .6)), .5, 1.6)
    ink(p, disc(.2, .135, .085, .042) + pane(phone, .1, .215, .9, .475, .05, .025) + line([phone(*q) for q in ((.1, .43), (.3, .32), (.44, .385), (.62, .27), (.9, .44))]) + disc(.29, .27, .05, .025, 14), .85, .75)
    ink(p, row(phone, .12, (.36, .78)) + row(phone, .152, (.36, .62)) + row(phone, .535, (.1, .86)) + row(phone, .575, (.1, .9)) + row(phone, .615, (.1, .56)), .6, 1.3)
    ink(p, pane(phone, .1, .67, .47, .79, .04, .02) + pane(phone, .53, .67, .9, .79, .04, .02), .65, .7)
    fill(p, pane(phone, .1, .85, .9, .925, .07, .036), .3, "green")
    lit(p, pane(phone, .1, .85, .9, .925, .07, .036), "green", 1)
    # code: indent, brackets, tokens
    rows, blocks = [], ((.135, 0, 3), (.345, 3, 4), (.575, 7, 3), (.73, 10, 2), (.888, 12, 3))
    for i, ind in enumerate((0, 1, 2, 2, 3, 3, 2, 2, 3, 2, 2, 3, 2, 3, 2, 0)):
        v, u, tok = .055 + i * .0593, .05 + ind * .07, []
        while u < .42 + .46 * r.random():
            e = min(u + r.choice((.05, .08, .12, .17, .22)), .94)
            tok.append((u, e))
            u = e + .035
        rows.append((v, tok))
    for i, (v, tok) in enumerate(rows):
        c = "green" if 12 <= i < 15 else "white"
        ink(p, row(code, v, tok[0]), 1, 1.8, c)
        if tok[1:]:
            ink(p, row(code, v, *tok[1:]), .8 if c == "green" else .42, 1.5, c)
        if i % 3 != 2 or c == "green":                    # a tag: < ... >
            ink(p, "".join(line([code(u + e * .02, v - .02), code(u, v), code(u + e * .02, v + .02)]) for u, e in ((tok[0][0] - .05, 1), (tok[-1][1] + .05, -1))), .9, .8, c)
    for j, (v0, k0, k) in enumerate(blocks):
        d = ""
        for i in range(k0, k0 + k):
            for e in (-1, 0, 1):
                x0, y0, _ = phone(1, v0 + e * .022)
                x1, y1, _ = code(rows[i][1][0][0] - .075, rows[i][0])
                d += bend(x0, y0, x0 + (x1 - x0) * .55, y0, x0 + (x1 - x0) * .4, y1, x1, y1)
        ink(p, d, .75 if j == 4 else .34, .5, "green" if j == 4 else "white")
        rush(p, d, 74, 6, j * 1.2, "green" if j == 4 else "white", .8, 24, .9)
    # the line that reads the screen
    (x0, a0, _), (x1, a1, _), (_, b0, _), (_, b1, _) = phone(.02, .03), phone(.98, .03), phone(.02, .97), phone(.98, .97)
    t = ((b1 - a1) - (b0 - a0)) / (x1 - x0)
    key(p, "rd", f"0%,100%{{transform:none}}50%{{transform:matrix(1,{t:.4f},0,1,0,{b0 - a0 - t * x0:.1f})}}", 9, "ease-in-out")
    p.define(f'<clipPath id="ph"><path d="{pane(phone, 0, 0, 1, 1, .12, .06)}"/></clipPath>')
    p += '<g clip-path="url(#ph)"><g class="rd">'
    fill(p, line([(x0, a0), (x1, a1), (x1, a1 + 15), (x0, a0 + 18)], True), .08)
    lit(p, line([(x0, a0), (x1, a1)]), w=1.1)
    p += "</g></g>"


def slab(cam, x0, x1, z0, z1, y, r=.2):
    """A horizontal rectangle with round corners at the height y."""
    out = []
    for cx, cz, a in ((x1 - r, z0 + r, -90), (x1 - r, z1 - r, 0), (x0 + r, z1 - r, 90), (x0 + r, z0 + r, 180)):
        out += [cam(cx + r * math.cos(math.radians(a + t)), y, cz + r * math.sin(math.radians(a + t))) for t in (0, 30, 60, 90)]
    return out


def epson_l3250_reset(p):
    """An x-ray of the printer: the red level of waste ink sinks to zero."""
    cam = Cam(196, 126, 408, 8.6, 19, -33)
    sky(p, 40)
    mist(p, 200, 104, 180, 96, .4)
    seg = lambda *q: line([cam(*a) for a in q])
    for i in range(4):                                    # paper waiting at the back
        z, y = 1.12 + .07 * i, 2.4 - .05 * i
        d = seg((-1.15, 1.5, z), (-1.15, y, z + .3), (1.15, y, z + .3), (1.15, 1.5, z))
        solid(p, d)
        fill(p, d, .03)
        ink(p, d, .8 - .17 * i, .7)
    box = [slab(cam, -1.9, 1.9, -1.5, 1.5, y) for y in (0, 1.14, 1.22, 1.5)]
    ink(p, line(box[0], True), .3, .6)
    ink(p, "".join(line([box[0][i], box[3][i]]) for i in (5, 9)), .22, .6)
    for i in range(9):                                    # the level, layer by layer
        a, b = 52 + (8 - i) * 2.4, 78 + i * 2
        q = slab(cam, -1.62, 1.62, -1.2, 1.25, .06 + .062 * i, .3)
        key(p, f"w{i}", f"0%,{a:.1f}%{{opacity:1}}{a + 3:.1f}%,{b}%{{opacity:0}}{b + 3}%,100%{{opacity:1}}", 12)
        p += f'<g class="w{i}">'
        if i == 8:
            fill(p, line(q, True), .2, "red")
            lit(p, line(q, True), "red", 1.1)
        else:
            ink(p, line(q, True), .55, .6, "red")
        p += "</g>"
    # rail and head
    ink(p, seg((-1.7, .92, .1), (1.7, .92, .1)) + seg((-1.7, .84, .1), (1.7, .84, .1)), .5, .6)
    (ax, ay, _), (bx, by, _) = cam(-1.1, .88, 0), cam(1.1, .88, 0)
    key(p, "hd", f"0%,100%{{transform:none}}50%{{transform:translate({n(bx - ax)}px,{n(by - ay)}px)}}", 6, "ease-in-out")
    p += '<g class="hd">'
    cube = [cam(-1.1 + a * .27, .86 + b * .17, .1 + c * .3) for b in (-1, 1) for a, c in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    hull = line([cube[3], cube[0], cube[1], cube[5], cube[6], cube[7]], True)
    solid(p, hull)
    fill(p, hull, .14)
    ink(p, hull + line([cube[4], cube[5]]) + line([cube[4], cube[7]]) + line([cube[4], cube[0]]), .95, .8)
    p += "</g>"
    # the body: lid, seam, panel, tanks
    ink(p, line(box[1][8:] + box[1][:8]) + line(box[2], True), .42, .6)
    fill(p, line(box[3], True), .05)
    lit(p, line(box[3], True), w=1, o=.95)
    ink(p, pane(lambda u, v: cam(-1.6 + 3.2 * u, 1.5, -1.2 + 2.4 * v), 0, 0, 1, 1, .04, .06), .22, .6)
    ink(p, "".join(line([box[0][i], box[3][i]]) for i in (1, 13)), .85, .8)
    ink(p, line(box[0][13:] + box[0][:3]), .85, .8)
    front = lambda u, v: cam(-1.7 + 3.4 * u, 1.5 * (1 - v), -1.5)
    ink(p, pane(front, .04, .26, .5, .4, .02, .045), .75, .7)
    ink(p, pane(front, .07, .285, .19, .375), .6, .6)
    ink(p, "".join(line([front(.25 + i * .058 + .017 * math.cos(t * .628), .33 + .04 * math.sin(t * .628)) for t in range(10)], True) for i in range(4)), .7, .6)
    ink(p, pane(front, .04, .56, .7, .84, .01, .02), .75, .7)
    for i in range(4):
        a, b, v = .765 + i * .055, .805 + i * .055, (.62, .5, .7, .56)[i]
        ink(p, pane(front, a, .36, b, .84, .008, .016) + line([front(a, v), front(b, v)]), .8, .7)
        fill(p, line([front(a, v), front(b, v), front(b, .84), front(a, .84)], True), .22)
    # the printed sheet
    c0, c1 = cam(0, .3, -3), cam(0, .3, -2.7)
    key(p, "sh", f"0%,100%{{transform:none}}50%{{transform:translate({n(c1[0] - c0[0])}px,{n(c1[1] - c0[1])}px)}}", 12, "ease-in-out")
    out = lambda u, v: cam(-1.42 + 1.92 * u, .42 - .27 * v * v, -1.5 - 1.7 * v)
    p += '<g class="sh">'
    d = line([out(0, 0)] + [out(0, v / 6) for v in range(1, 7)] + [out(1, v / 6) for v in range(6, -1, -1)], True)
    solid(p, d)
    fill(p, d, .07)
    lit(p, d, w=.9, o=.9)
    ink(p, "".join(line([out(.1 + b * .29 + (k % 6) * .036, .2 + k * .032), out(.134 + b * .29 + (k % 6) * .036, .2 + k * .032)]) for b in range(3) for k in range(20)), .85, .9)
    p += "</g>"


def kiosk_launcher(p):
    """One bright page in a dark hall. It goes out, a guard in orbit brings it back."""
    cx, vy = W / 2, 78
    cam = Cam(cx, vy, 260, 4)
    e = 1.06                                             # height of the eye over the floor
    rows = [z for z in (-2.2, -1.5, -.8, -.1, .7, 1.7, 3, 4.6, 6.8, 9.8, 14, 20, 30)]
    glow = rad(p, cx, vy + 40, 230, (0, .42), (.4, .22), (1, .05))
    d = "".join(line([cam(x * .62, -e, -2.4), cam(x * .62, -e, 40)]) for x in range(-14, 15)) + "".join(line([cam(-8.7, -e, z), cam(8.7, -e, z)]) for z in rows)
    p += f'<path d="{d}" stroke="{glow}" stroke-width=".55"/>'
    wall = rad(p, cx, vy, 200, (0, .1), (.5, .3), (1, .5))
    p += f'<path d="{"".join(line([cam(s * 3.1, -e, z), cam(s * 3.1, 2.4, z)]) for s in (-1, 1) for z in rows[3:])}" stroke="{wall}" stroke-width=".7"/>'
    ink(p, "".join(line([cam(s * 3.1, -e, -1), cam(s * 3.1, -e, 40)]) for s in (-1, 1)), .3, .6)
    for i, z in enumerate(rows[3:11]):
        ink(p, dust([cam(x * .9, 1.55, z) for x in (-2, -1, 0, 1, 2)]), .5, max(.8, 2.6 - i * .3))
    # light on the floor
    key(p, "sp", "0%,60%{opacity:1}66%,75%{opacity:.12}84%,100%{opacity:1}", 10, "ease-in-out")
    p += '<g class="sp">'
    halo(p, cx, vy, 230, 130, .34)
    halo(p, cx, 162, 170, 34, .5)
    p += "</g>"
    # the guard, half behind the screen
    rx, ry, cy = 142, 17, vy - 2
    per = girth(rx, ry)
    turn = f'transform="rotate(-7 {n(cx)} {cy})"'
    guard = lambda: rush(p, oval(cx, cy, rx, ry), per, 7, 0, "green", 1.3, 190, loop=True)
    p += f"<g {turn}>"
    ink(p, oval(cx, cy, rx, ry), .22, .6)
    guard()
    p += "</g>"
    # the screen and its stand
    x0, y0, w, h = cx - 92, vy - 53, 184, 104
    ink(p, f"M{cx - 3} {y0 + h}V148M{cx + 3} {y0 + h}V148", .55, .8)
    ink(p, oval(cx, 149, 34, 4.4) + oval(cx, 151, 34, 4.4), .6, .7)
    frame = lambda k: f"M{n(x0 - k)} {n(y0 - k)}h{n(w + 2 * k)}v{n(h + 2 * k)}h{n(-w - 2 * k)}z"
    solid(p, frame(4))
    ink(p, frame(4), .5, .8)
    page = f'<path d="{frame(0)}" fill="#fff" fill-opacity=".1" stroke="none"/>'
    key(p, "pg", "0%,58%{transform:none;opacity:1}63%{transform:scale(1,.012);opacity:1}67%{transform:scale(.02,.012);opacity:1}68%,74%{transform:scale(0,.012);opacity:0}76%{transform:scale(.02,.012);opacity:1}79%{transform:scale(1,.012);opacity:1}84%,100%{transform:none;opacity:1}", 10, "ease-in-out")
    p += f'<g transform="translate({n(cx)} {n(y0 + h / 2)})"><g class="pg"><g transform="translate({n(-cx)} {n(-y0 - h / 2)})">{page}'
    lit(p, frame(0), w=1.1)
    ink(p, f"M{x0 + 14} {y0 + 13}h12M{x0 + 126} {y0 + 13}h9M{x0 + 142} {y0 + 13}h9M{x0 + 158} {y0 + 13}h12", .7, 1.5)
    ink(p, f"M{x0 + 14} {y0 + 22}h156", .25, .6)
    ink(p, f"M{x0 + 14} {y0 + 40}h66M{x0 + 14} {y0 + 50}h48", .95, 3.6)
    ink(p, f"M{x0 + 14} {y0 + 64}h60M{x0 + 14} {y0 + 71}h66M{x0 + 14} {y0 + 78}h40", .5, 1.4)
    ink(p, f"M{x0 + 100} {y0 + 34}h70v54h-70z" + line([(x0 + 100, y0 + 80), (x0 + 118, y0 + 60), (x0 + 130, y0 + 71), (x0 + 148, y0 + 50), (x0 + 170, y0 + 76)]) + oval(x0 + 116, y0 + 46, 5), .8, .8)
    p += "</g></g></g>"
    key(p, "ln", "0%,60%{transform:none;opacity:0}63%{transform:none;opacity:1}67%{transform:scaleX(.03);opacity:1}69%,73%{transform:scaleX(.01);opacity:0}75%{transform:scaleX(.03);opacity:1}79%{transform:none;opacity:1}83%,100%{transform:none;opacity:0}", 10, "ease-in-out")
    p += f'<g transform="translate({n(cx)} {n(y0 + h / 2)})"><g class="ln" opacity="0">'
    lit(p, "M-92 0H92", w=1.8)
    halo(p, 0, 0, 120, 16, .8)
    p += "</g></g>"
    p.define(f'<clipPath id="fr2"><rect x="0" y="{cy}" width="{W}" height="60"/></clipPath>')
    p += f'<g {turn}><g clip-path="url(#fr2)">'
    ink(p, oval(cx, cy, rx, ry), .3, .6)
    guard()
    p += "</g></g>"
    veil(p, 30, 14, 30, 18)


def esp32_fleet_telemetry(p):
    """Forty modules in formation, every one with its own thread to the server."""
    cam, hx, hy = Cam(W / 2, 168, 330, 5, 24), W / 2, 27
    sky(p, 50)
    mist(p, hx, 62, 190, 62, .6)
    rows = ((4, 0), (6, 2.32), (8, 4.64), (10, 6.96), (12, 9.28))     # wider with the distance, so that all 40 are in the picture
    spots = [((c - (k - 1) / 2) * 1.29, z, j) for j, (k, z) in list(enumerate(rows))[::-1] for c in range(k)]
    away = {15, 25, 37}
    thread = rad(p, hx, hy, 190, (0, .85), (.15, .42), (.6, .16), (1, .07))
    beams, late_ones = [], []
    for i, (x, z, _) in enumerate(spots):
        a, b, _ = cam(x, .06, z)
        d = bend(a, b, a, b - (b - hy) * .6, hx + (a - hx) * .5, hy + (b - hy) * .04, hx, hy)
        (late_ones if i in away else beams).append(d)
    p += f'<path d="{"".join(beams)}" stroke="{thread}" stroke-width=".6"/>'
    ink(p, "".join(late_ones), .4, .6, x='stroke-dasharray="1.5 5"')
    for i in range(4):
        rush(p, "".join(beams[i::4]), 190, 8, i * 2, w=.8, dash=24, o=.75)
    for i, d in enumerate(late_ones):                     # back after an outage: everything that was kept goes out at once
        rush(p, d, 150, 8, i * 2.7, "green", 1.2, 95)
    for j in range(4, -1, -1):
        o, shell, pins, on = 1 - .16 * j, "", "", ""
        for i, (x, z, k) in enumerate(spots):
            if k != j:
                continue
            at = lambda u, v: cam(x + (u - .5) * .82, 0, z + (v - .5) * 1.16)
            q = line([at(0, 0), at(1, 0), at(1, 1), at(0, 1)], True) + line([at(.09, .07), at(.91, .07), at(.91, .68), at(.09, .68)], True)
            q += line([at(u, v) for u, v in ((.1, .76), (.1, .93), (.27, .93), (.27, .78), (.43, .78), (.43, .93), (.6, .93), (.6, .78), (.76, .78), (.76, .93), (.92, .93))])
            if i in away:
                on += q
            else:
                shell += q
            if j < 3:
                pins += "".join(line([at(u, v / 9), at(u + s * .07, v / 9)]) for v in range(1, 9) for u, s in ((0, -1), (1, 1)))
        p += f'<g {sway(p, f"f{j}", 0, 1.1 - .2 * j, 7 + j * 1.3)}>'
        ink(p, shell, o * .9, .75)
        if pins:
            ink(p, pins, o * .5, .6)
        if on:
            lit(p, on, "green", .8, o)
        p += "</g>"
    flare(p, hx, hy, 1.1)
    veil(p, 0, 18)


def wavesight(p):
    """Nobody is drawn here: a person shows up only as a disturbance in the field between two radios."""
    # the body as capsules: x0, y0, x1, y1, r0, r1; the feet are at 0
    body = ((0, -152, 0, -149, 11.5, 11), (0, -136, 0, -128, 5, 6), (-16, -121, 16, -121, 8, 8), (0, -116, 0, -84, 17, 14), (0, -78, 0, -66, 14, 14),
            (-22, -119, -32, -92, 6.4, 5), (-32, -92, -25, -68, 5, 4), (22, -119, 30, -92, 6.4, 5), (30, -92, 43, -72, 5, 4),
            (-7, -64, -17, -33, 9.5, 7), (-17, -33, -31, 2, 6.6, 4.6), (7, -64, 15, -33, 9.5, 7), (15, -33, 11, 4, 6.6, 4.6))

    def lift(x, y):
        best = 0
        for x0, y0, x1, y1, r0, r1 in body:
            dx, dy = x1 - x0, y1 - y0
            t = min(1, max(0, ((x - x0) * dx + (y - y0) * dy) / ((dx * dx + dy * dy) or 1)))
            q = math.hypot(x - x0 - dx * t, y - y0 - dy * t) / (r0 + (r1 - r0) * t)
            if q < 1.25:
                best = max(best, (r0 ** .6) * 2.3 * (1 - (q / 1.25) ** 2) ** .8)
        return best

    foot, people = 193, ((226, 1.0), (165, .5), (118, .24))
    d = near = ""
    for k in range(56):
        y = 7 + k * 3.45
        pts, xs = [(0, y)], [x for x in range(66, 280, 2)]
        up = [sum(a * lift(x - x0, y - foot) for x0, a in people) for x in xs]
        for i, x in enumerate(xs):
            if up[i] or (i and up[i - 1]) or (i + 1 < len(up) and up[i + 1]):
                pts.append((x, y - up[i]))
        pts.append((W, y))
        d += line(pts)
        run = []
        for i, x in enumerate(xs):
            if x > 176 and lift(x - people[0][0], y - foot) > .4:
                run.append((x, y - up[i]))
            elif len(run) > 1:
                near, run = near + line(run), []
            else:
                run = []
    p.define(f'<path id="fld" d="{d}"/>')
    base = rad(p, 214, 104, 210, (0, .5), (.28, .34), (.6, .17), (1, .05))
    p += f'<use href="#fld" stroke="{base}" stroke-width=".6"/>'
    lit(p, near, w=.8, o=.95)
    p += f'<use href="#fld" stroke="{sweep(p, 0, 0, W, 0, 8, .75)}" stroke-width=".8"/>'
    for i, x in enumerate((16, W - 16)):
        p += f'<g transform="translate({x} 176)">'
        key(p, "wv", "0%{transform:scale(.05);opacity:0}12%{opacity:.8}100%{transform:scale(1);opacity:0}", 9)
        for j in range(3):
            t = (j * 3 + i * 1.5 + .9) / 9
            p += f'<path class="wv" {late(t * 9, f"transform:scale({.05 + .95 * t:.2f});opacity:{.9 * (1 - t):.2f}")} d="{oval(0, 0, 190)}" stroke="{C["green"]}" stroke-width="1.6" stroke-opacity=".55"/>'
        p += "</g>"
        solid(p, f"M{x - 9} 168h18v18h-18z")
        ink(p, f"M{x - 7} 170h14v15h-14zM{x - 4.5} 176h9v6.5h-9zM{x - 5} 173.6v-1.8h2.5v1.8h2.5v-1.8h2.5v1.8h2.5v-1.8", 1, .8, "green")
        halo(p, x, 177, 34, o=.45, c="green")
    veil(p, 0, 16, 0, 10)


def serial_protocol_analyzer(p):
    """Captured frames in a row, one behind the other. What never changes gives the protocol away."""
    r, vx, vy, y0, x0, bit = p.rnd, 214, -34, 143, 22, 5.3
    sky(p, 30)
    mist(p, 78, 120, 78, 80, .4, "red")
    fields = (("sync", 13), ("length", 11), ("data", 26), ("checksum", 14))
    sync = [1, 0, 1, 0, 1, 0, 1, 0, 1, 1, 0, 0, 1]
    stack = []
    for k in range(13):
        s = 1 / (1 + .19 * k)
        at = lambda x, y, s=s: (vx + (x - vx) * s, vy + (y0 - vy) * s - y * s)
        bits = sync + [int(r.random() < .5) for _ in range(51)]
        stack.append((s, at, bits))

    def wave(at, bits, a, b):
        pts = []
        for i in range(a, b):
            v = bits[i] * 19
            pts += [at(x0 + i * bit, v), at(x0 + (i + 1) * bit, v)]
        return pts
    far = "".join(line(wave(at, bits, 13, 64)) for _, at, bits in stack[1:])
    red = "".join(line(wave(at, bits, 0, 13)) for _, at, bits in stack[1:])
    end = stack[-1][1]
    fill(p, line([stack[0][1](x0, 0), stack[0][1](x0 + 13 * bit, 0), end(x0 + 13 * bit, 0), end(x0, 0)], True), .06, "red")
    ink(p, "".join(line([stack[0][1](x0 + i * bit, 0), end(x0 + i * bit, 0)]) for i in (13, 24, 50, 64)), .2, .6)
    ink(p, "".join(line([stack[0][1](x0 + i * bit, 0), end(x0 + i * bit, 0)]) for i in (0, 13)), .7, .7, "red")
    p += f'<path d="{far}" stroke="{lin(p, 0, 40, 0, 145, (0, .12), (1, .6))}" stroke-width=".65"/>'
    p += f'<path d="{far}" stroke="{sweep(p, 0, 150, 0, -130, 7, .9)}" stroke-width=".9"/>'
    p += f'<path d="{red}" stroke="{lin(p, 0, 40, 0, 145, (0, .3), (1, .9), c="red")}" stroke-width=".8"/>'
    _, at, bits = stack[0]
    lit(p, line(wave(at, bits, 13, 64)), w=1.2)
    lit(p, line(wave(at, bits, 0, 14)), "red", 1.4)
    rush(p, line(wave(at, bits, 13, 64)), 720, 9, 0, w=1.8, dash=60)
    i = 0
    for name, k in fields:
        a, b, c = x0 + i * bit + 1.5, x0 + (i + k) * bit - 1.5, "red" if not i else "white"
        ink(p, f"M{n(a)} 153v5H{n(b)}v-5", .9 if not i else .5, .8, c)
        label(p, (a + b) / 2, 175, name, "red" if not i else "ink2")
        i += k


def aruco_alignment_demo(p):
    """A tool comes down onto the centre of a ring of markers until the angle is gone."""
    cam = Cam(W / 2, 102, 340, 7, 27)
    sky(p, 40)
    mist(p, W / 2, 104, 190, 96, .5)
    codes = ("1011 0100 1101 0010", "0110 1001 0011 1110", "1100 0111 1010 0001", "0101 1110 0010 1011", "1001 0011 1101 0110", "1110 0100 0111 1000", "0011 1010 0110 1101", "1010 0001 1011 0111", "0111 1100 0100 1010", "1101 0110 1001 0011", "0100 1011 1110 0101", "1000 1101 0011 0110")
    ink(p, "".join(line([cam(R * math.cos(t / 80 * math.tau), 0, R * math.sin(t / 80 * math.tau)) for t in range(80)], True) for R in (1.72, 2.75)), .28, .6)
    ink(p, "".join(line([cam(a * 3.5, 0, 0), cam(a * 2.75, 0, 0)]) + line([cam(a * 1.5, 0, 0), cam(a * .7, 0, 0)]) + line([cam(0, 0, a * 1.5), cam(0, 0, a * .7)]) for a in (-1, 1)), .3, .6)
    ink(p, "".join(line([cam(R * math.cos(t / 72 * math.tau), 0, R * math.sin(t / 72 * math.tau)) for R in (1.72, 1.64 if t % 6 else 1.54)]) for t in range(72)), .5, .6)
    order = sorted(range(12), key=lambda i: -math.sin(i / 12 * math.tau))
    for i in order:
        a = i / 12 * math.tau + .001
        ca, sa = math.cos(a), math.sin(a)
        at = lambda u, v: cam(2.23 * ca + u * -sa + v * ca, 0, 2.23 * sa + u * ca + v * sa)
        s, k = .4, .8 / 6
        o = .55 + .45 * (1 - sa) / 2
        ink(p, line([at(-s, -s), at(s, -s), at(s, s), at(-s, s)], True), o, .8)
        cells = "".join(line([at(-s + (c + 1) * k, -s + (w + 1) * k), at(-s + (c + 2) * k, -s + (w + 1) * k), at(-s + (c + 2) * k, -s + (w + 2) * k), at(-s + (c + 1) * k, -s + (w + 2) * k)], True)
                        for w, row in enumerate(codes[i].split()) for c, b in enumerate(row) if b == "1")
        fill(p, cells, o * .85)
    ringy = lambda R, y, m=28: [cam(R * math.cos(t / m * math.tau), y, R * math.sin(t / m * math.tau)) for t in range(m)]
    ink(p, "".join(line(ringy(R, 0), True) for R in (.62, .44)), .9, .8)
    ink(p, line(ringy(.24, 0), True), 1, 1, "green")
    # the tool
    ox, oy, _ = cam(0, 0, 0)
    key(p, "tl", "0%,100%{transform:rotate(11deg) translate(5px,-9px)}45%,80%{transform:none}", 12, "ease-in-out")
    p += f'<g transform="translate({n(ox)} {n(oy)})"><g class="tl"><g transform="translate({n(-ox)} {n(-oy)})">'
    lit(p, line([cam(0, 0, 0), cam(0, 3.2, 0)]), "green", .9)
    prof = ((.0, .1), (.035, .3), (.17, .55), (.17, 1.0), (.34, 1.06), (.34, 1.62), (.5, 1.68), (.5, 1.84), (.3, 1.9), (.3, 2.5))
    left, right = [], []
    for R, y in prof:
        q = ringy(R, y) if R else [cam(0, y, 0)]
        left.append(min(q))
        right.append(max(q))
    solid(p, line(left + right[::-1], True), 'fill-opacity=".72"')
    ink(p, line(left) + line(right), .95, .9)
    ink(p, "".join(line(ringy(R, y), True) for R, y in prof[2:]), .6, .6)
    p += "</g></g></g>"
    key(p, "ok", "0%,38%,88%,100%{opacity:0}48%,80%{opacity:1}", 12)
    p += '<g class="ok">'
    halo(p, ox, oy, 60, 26, .7, "green")
    spark(p, ox, oy, 1.6, "green")
    p += p.t(W / 2 + 66, 32, "0.02°", 16, "ink", "m", attrs='stroke="none"')
    ink(p, f"M{n(W / 2 + 32)} 27H{n(W / 2 + 58)}", .6, .7)
    p += "</g>"


def candles(r, k, v=.3, up=.5, wild=.06):
    """Random open, close, high, low in 0..1, drifting up."""
    out = []
    for _ in range(k):
        c = v + (up / k) + r.gauss(0, wild)
        hi, lo = max(v, c) + abs(r.gauss(0, wild * .5)) + .008, min(v, c) - abs(r.gauss(0, wild * .5)) - .008
        out.append((v, c, hi, lo))
        v = c
    a, b = min(q[3] for q in out), max(q[2] for q in out)
    return [tuple((x - a) / (b - a) for x in q) for q in out]


def tradingview_webhook_bot(p):
    """The last candle closes, an alert leaves the chart and becomes an order on three exchanges."""
    r, cam = random.Random(9), Cam(196, 104, 330, 3.9)
    sky(p, 40, clear=(296, 0, 383, 200))
    f = plane(cam, (-2.35, .95, -.75), (.72, .95, 1.5), 1.9)
    k = 26
    data = candles(r, k, .25, .8, .055)
    X = lambda i, t=.5: (i + t) / k
    Y = lambda v: .93 - .84 * v
    ink(p, "".join(line([f(0, v / 6), f(1.02, v / 6)]) for v in range(7)) + "".join(line([f(u / 8, 0), f(u / 8, 1)]) for u in range(9)), .13, .5)
    up = down = wick = ""
    for i, (o, c, h, l) in enumerate(data):
        d = line([f(X(i, .2), Y(o)), f(X(i, .8), Y(o)), f(X(i, .8), Y(c)), f(X(i, .2), Y(c))], True)
        wick += line([f(X(i), Y(h)), f(X(i), Y(max(o, c)))]) + line([f(X(i), Y(min(o, c))), f(X(i), Y(l))])
        if i == k - 1:
            last = d
        elif c > o:
            up += d
        else:
            down += d
    ink(p, wick, .6, .7)
    fill(p, down, .5)
    ink(p, down, .5, .6)
    solid(p, up)
    fill(p, up, .1)
    ink(p, up, .95, .8)
    fill(p, last, .8, "green")
    lit(p, last, "green", 1)
    avg = [sum(q[1] for q in data[max(0, i - 6):i + 1]) / len(data[max(0, i - 6):i + 1]) - .06 for i in range(k)]
    lit(p, curve([f(X(i), Y(a)) for i, a in enumerate(avg)][::2]), w=.8, o=.8)
    # stop and limit
    stop, lim = Y(data[-1][1] - .24), Y(data[-1][1] + .1)
    ink(p, line([f(X(16), stop), f(1.08, stop)]) + line([f(X(16), lim), f(1.08, lim)]), .6, .7, x='stroke-dasharray="3 3"')
    # the alert and three orders
    ax, ay, _ = f(X(k - 1), Y(data[-1][1]))
    ends = (("binance", 346, 36), ("bybit", 346, 96), ("okx", 346, 156))
    for i, (t, x, y) in enumerate(ends):
        d = bend(ax, ay, ax + 46, ay - 8 + (y - ay) * .1, x - 66, y, x, y)
        p += f'<path d="{d}" stroke="{rad(p, ax, ay, 130, (0, .9), (.5, .5), (1, .35))}" stroke-width=".8"/>'
        rush(p, d, 130, 6, -i * .35, "green", 1.5, 40)
        ink(p, oval(x, y, 7), .6, .7)
        spark(p, x, y, 1.9)
        label(p, x, y + 21, t, "ink")
    key(p, "al", "0%{transform:scale(.1);opacity:0}6%{opacity:.9}40%,100%{transform:scale(1);opacity:0}", 6, "ease-out")
    p += f'<g transform="translate({n(ax)} {n(ay)})">' + "".join(f'<path class="al" {late(6 - j * .5, f"transform:scale({1 - .3 * j:.1f});opacity:{.2 + .25 * j:.2f}")} d="{oval(0, 0, 34)}" stroke="{C["green"]}" stroke-width="1.2"/>' for j in range(3)) + "</g>"
    flare(p, ax, ay, 1, "green", .8)
    veil(p, 40, 0, 0, 10)


def trade_copier_engine(p):
    """One fill on the left reaches hundreds of accounts at the same moment."""
    x0, y0 = 40, 100
    sky(p, 30)
    mist(p, 192, y0, 191, 98, .4)
    halo(p, x0, y0, 40, o=.6)
    ends, hubs = [], []
    for g in range(13):
        a = -78 + 156 * g / 12
        hubs.append((146 + 34 * math.cos(math.radians(a)), y0 + 62 * math.sin(math.radians(a))))
    way = [""] * 6
    k = 380
    for i in range(k):                                    # accounts on a dome that is turned towards the source
        t, a = math.sqrt((i + .5) / k), i * 2.399963
        lon, lat = math.radians(74 * t * math.cos(a)), math.radians(74 * t * math.sin(a))
        x, y, z = math.sin(lon) * math.cos(lat), math.sin(lat), math.cos(lon) * math.cos(lat)
        x, z = x * .54 + z * .84, z * .54 - x * .84
        ends.append((208 + 146 * x, y0 + 91 * y, z))
    ends.sort(key=lambda e: e[2])
    for i, (x, y, z) in enumerate(ends):
        h = min(hubs, key=lambda q: abs(q[1] - (y0 + (y - y0) * .72)))
        way[i % 6] += bend(x0, y0, x0 + 78, y0 + (h[1] - y0) * .25, h[0] - 6, h[1], x, y)
    paint = rad(p, x0, y0, 345, (0, .8), (.2, .36), (.55, .15), (1, .28))
    p += f'<path d="{"".join(way)}" stroke="{paint}" stroke-width=".45"/>'
    key(p, "ar", "0%,40%{opacity:.35}52%{opacity:1}100%{opacity:.35}", 8)
    for i in range(6):
        some = [e for j, e in enumerate(ends) if j % 6 == i]
        back, front = [e for e in some if e[2] < .35], [e for e in some if e[2] >= .35]
        if back:
            ink(p, dust(back), .5, 1.3)
        ink(p, dust(front), .9, 2)
    for i in (1, 4):
        rush(p, way[i], 345, 8, 0, "green", .8, 90, .95)
    some = [e for j, e in enumerate(ends) if j % 3 == 1]
    p += f'<path class="ar" d="{dust(some)}" stroke="{C["green"]}" stroke-width="2.4"/>'
    flare(p, x0, y0, 1.2, size=.7)


def ridges(rows, width_px=W, step=3):
    """Hidden lines removed, front row first: every row becomes the pieces that stand above all rows before it."""
    top, out = [1e9] * (width_px + 1), []
    for row in rows:
        runs, run, j = [], [], 0
        for x in range(0, width_px + 1):
            if x < row[0][0] or x > row[-1][0]:
                if len(run) > 1:
                    runs.append(run)
                run = []
                continue
            while row[j + 1][0] < x:
                j += 1
            (xa, ya), (xb, yb) = row[j][:2], row[j + 1][:2]
            y = ya + (yb - ya) * (x - xa) / ((xb - xa) or 1)
            if y < top[x] - .05:
                top[x] = y
                if not run or x % step == 0 or x == width_px:
                    run.append((x, y))
                tail = (x, y)
            else:
                if len(run) > 1:
                    runs.append(run + [tail])
                run = []
        if len(run) > 1:
            runs.append(run)
        out.append(runs)
    return out


def backtest_engine(p):
    """Every ridge is one run of a strategy. One peak is too good to be true."""
    r, cam = random.Random(31), Cam(W / 2, 78, 300, 5, 13)
    sky(p, 40)
    mist(p, 212, 92, 190, 70, .55)
    grid = [[r.random() for _ in range(64)] for _ in range(64)]

    def noise(x, z):
        i, j, u, v = math.floor(x), math.floor(z), x % 1, z % 1
        u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
        g = lambda a, b: grid[(j + b) % 64][(i + a) % 64]
        return (g(0, 0) * (1 - u) + g(1, 0) * u) * (1 - v) + (g(0, 1) * (1 - u) + g(1, 1) * u) * v

    px, pz = .86, 3.3

    def land(x, z):
        h = sum(noise(x * f + 7.3, z * f * .8 + 3.1) * a for f, a in ((.45, 1.15), (.95, .62), (2.1, .26), (4.6, .09)))
        return math.log1p(math.exp((h - .62) * 7)) / 5.6 * (.35 + .85 * min(1, abs(x - px) / 2.6)) * min(1, .35 + (z + 2.2) * .13) - .95

    rows = []
    for k in range(44):
        z = -2.2 + 11.5 * (k / 43) ** 1.35
        half = (z + 5.2) * .72
        rows.append([cam(x, land(x, z), z)[:2] for x in (half * (i / 129.5 - 1) for i in range(260))])
    d = "".join(line(run) for runs in ridges(rows) for run in runs)
    p.define(f'<path id="land" d="{d}"/>')
    p += f'<use href="#land" stroke="{lin(p, 0, 78, 0, 196, (0, .3), (.4, .5), (1, .8))}" stroke-width=".55"/>'
    p += f'<use href="#land" stroke="{sweep(p, 0, 196, 0, -128, 10, .95)}" stroke-width=".9"/>'
    # the spike, slice by slice from the back to the front
    tx, ty, _ = cam(px, land(px, pz) + 1.68, pz)
    glow = lin(p, 0, ty, 0, ty + 74, (0, 1), (.6, .85), (1, .5), c="red")
    for k in range(-7, 6):
        z = pz - .14 * k
        h = 1.68 * math.exp(-abs(z - pz) / .34)
        b = .13 * math.log(h / .03) ** .83               # where the slice comes down to the land
        d = line([cam(x, land(x, z) + h * math.exp(-(abs(x - px) / .13) ** 1.2), z)[:2] for x in (px + b * math.copysign(abs(i / 18) ** 1.5, i) for i in range(-18, 19))])
        solid(p, d)
        p += f'<path d="{d}" stroke="{glow}" stroke-width="{.7 if k else 1}"/>'
    key(p, "pk", "0%,100%{opacity:.5}50%{opacity:1}", 5, "ease-in-out")
    flare(p, tx, ty, 1.2, "red", .75, 'class="pk"')
    ink(p, oval(tx, ty, 10), .95, .9, "red")
    ink(p, f"M{n(tx - 15)} {n(ty)}h-6M{n(tx + 15)} {n(ty)}h6M{n(tx)} {n(ty - 15)}v-6", .95, .9, "red")
    veil(p, 40, 8, 40, 14)


def solana_ai_portfolio_manager(p):
    """The swaps go through Jupiter: holdings are its moons, the program on chain is the orbit they must not leave."""
    r, cx, cy, R = random.Random(4), 132, 102, 78
    tilt = f'transform="rotate(-9 {cx} {cy})"'
    sky(p, 56)
    mist(p, cx + 50, 100, 200, 100, .5)
    orbits = ((114, 20, 37, 21), (150, 29, 49, 33), (192, 40, 61, 9))
    limit = (236, 52)
    half = lambda rx, ry, front: f"M{n(cx - rx)} {cy}A{rx} {ry} 0 0 {0 if front else 1} {n(cx + rx)} {cy}"

    def moons(p, front):
        for i, (rx, ry, secs, dl) in enumerate(orbits):
            hide = f'<animate attributeName="opacity" values="0;1" keyTimes="0;.5" calcMode="discrete" dur="{secs}s" begin="-{dl}s" repeatCount="indefinite"/>' if front else ""
            m, a = (2.1, 3.6, 2.7)[i], math.radians((70, 118, 20)[i])
            bx, by = cx + rx * math.cos(a), cy + ry * math.sin(a)
            p.define(f'<path id="o{i}" d="{oval(cx - bx, cy - by, rx, ry)}"/>')
            p += f'<g transform="translate({n(bx)} {n(by)})"><g>'
            halo(p, 0, 0, m * 5, o=.5)
            p += f'<circle r="{m}" fill="#fff" stroke="none"/>{hide}<animateMotion dur="{secs}s" begin="-{dl}s" repeatCount="indefinite"><mpath href="#o{i}"/></animateMotion></g></g>'
    p += f"<g {tilt}>"
    ink(p, "".join(half(a, b, False) for a, b, *_ in orbits), .34, .6)
    lit(p, half(*limit, False), "green", .7, .6)
    moons(p, False)
    p += "</g>"
    solid(p, oval(cx, cy, R))
    p.define(f'<clipPath id="jup"><circle cx="{cx}" cy="{cy}" r="{R}"/></clipPath>')
    p += f'<g clip-path="url(#jup)"><g {tilt}>'
    bands = ((-90, -56, 44, .35, 3), (-56, -38, -32, .9, 2.1), (-38, -20, 27, .3, 3), (-20, 4, -22, 1, 1.9), (4, 17, 30, .32, 3), (17, 38, -26, .95, 2.0), (38, 58, 36, .32, 3), (58, 90, -48, .6, 2.6))
    P = 180                                               # the pattern repeats, so every belt can turn for ever
    for j, (a0, a1, secs, o, gap) in enumerate(bands):
        d, m = "", round((a1 - a0) / gap)
        ph = [r.uniform(0, math.tau) for _ in range(3)]
        for i in range(m):
            y = R * math.sin(math.radians(a0 + (a1 - a0) * (i + .5) / m))
            e = math.sin(math.pi * (i + .5) / m) * (1.35 if o > .5 else .7)
            d += flow([(cx - R - P + x, cy + y + e * (math.sin(x / P * math.tau * 3 + ph[0] + i * .4) + 1.2 * math.sin(x / P * math.tau * 5 + ph[1] - i * .55) + .8 * math.sin(x / P * math.tau * 7 + ph[2] + i))) for x in range(-9 - i % 4 * 2, 2 * R + P + 16, 9)])
        key(p, f"b{j}", f"from{{transform:translateX({0 if secs > 0 else P}px)}}to{{transform:translateX({P if secs > 0 else 0}px)}}", abs(secs))
        p += f'<path class="b{j}" d="{d}" stroke-width="{1.05 if o > .5 else .6}" stroke-opacity="{o}"/>'
    spot = [(cx + 34 + 15 * t / 60 * math.cos(t * .42), cy + 25 + 7.4 * t / 60 * math.sin(t * .42)) for t in range(61)]
    solid(p, oval(cx + 34, cy + 25, 17, 8.8))
    p += f'<path d="{line(spot)}{oval(cx + 34, cy + 25, 17, 8.8)}" stroke-width=".8"/>'
    p += "</g>"
    fill(p, oval(cx, cy, R), 1, rad(p, cx + 36, cy - 30, 136, (0, .12), (.3, .25), (.6, .72), (.85, .95), (1, .98), c=BG))
    p += "</g>"
    p += f'<path d="{oval(cx, cy, R)}" stroke="{rad(p, cx + 62, cy - 50, 150, (0, 1), (.5, .6), (1, .06))}" stroke-width="1.2"/>'
    p += f"<g {tilt}>"
    ink(p, "".join(half(a, b, True) for a, b, *_ in orbits), .6, .7)
    lit(p, half(*limit, True), "green", 1, .95)
    moons(p, True)
    p += "</g>"
    veil(p, 30, 0, 0, 0)


def along(pts, k):
    """k points at equal steps along a smooth curve through pts."""
    q, e = [], [pts[0]] + list(pts) + [pts[-1]]
    for a, b, c, d in zip(e, e[1:], e[2:], e[3:]):
        for i in range(12):
            t = i / 12
            q.append(tuple(.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in (0, 1)))
    q.append(pts[-1])
    acc = [0]
    for a, b in zip(q, q[1:]):
        acc.append(acc[-1] + math.dist(a, b))
    out, j = [], 0
    for i in range(k):
        s = acc[-1] * i / (k - 1)
        while j < len(acc) - 2 and acc[j + 1] < s:
            j += 1
        t = (s - acc[j]) / ((acc[j + 1] - acc[j]) or 1)
        out.append((q[j][0] + (q[j + 1][0] - q[j][0]) * t, q[j][1] + (q[j + 1][1] - q[j][1]) * t))
    return out


def mneme(p):
    """A mind in profile. The same constellation runs through every earlier session into it."""
    r = random.Random(12)
    face = ((0, 0), (.14, .015), (.27, .07), (.36, .165), (.405, .27), (.418, .35), (.428, .392), (.398, .44), (.425, .495), (.478, .56), (.527, .618), (.515, .648), (.462, .664), (.446, .698), (.474, .73), (.466, .755), (.434, .767),
            (.462, .79), (.452, .818), (.42, .838), (.43, .88), (.415, .93), (.362, .968), (.27, .975), (.17, .968), (.105, .995), (.08, 1.07), (.085, 1.17), (.125, 1.3))
    nape = ((0, 0), (-.16, .02), (-.3, .085), (-.41, .195), (-.458, .335), (-.445, .47), (-.395, .585), (-.338, .675), (-.302, .765), (-.297, .88), (-.32, 1.02), (-.39, 1.17), (-.5, 1.3))
    X = lambda q: (262 + q[0] * 152, 11 + q[1] * 152)
    a, b = along(face, 150), along(nape, 150)
    sky(p, 40)
    mist(p, 278, 98, 104, 98, .7)
    d = ""
    for i in range(1, 27):
        s = (i / 26) ** 1.45
        d += line([X((u[0] + (v[0] - u[0]) * s, u[1] + (v[1] - u[1]) * s)) for u, v in zip(a, b)][::2])
    p += f'<path d="{d}" stroke="{rad(p, 344, 98, 190, (0, .75), (.3, .42), (.65, .16), (1, .1))}" stroke-width=".55"/>'
    lit(p, line([X(q) for q in a]), w=1.2)
    # one memory, five sessions
    nodes = []
    while len(nodes) < 24:
        x, y = r.uniform(-1, 1), r.uniform(-1, 1)
        if x * x + y * y < 1 and all(math.hypot(x - u, y - v) > .27 for u, v in nodes):
            nodes.append((x, y))
    links = sorted({tuple(sorted((i, j))) for i in range(24) for j in sorted(range(24), key=lambda j: math.dist(nodes[i], nodes[j]))[1:3]})
    planes = [(24, 126, .3, .3), (62, 114, .42, .4), (108, 100, .56, .52), (164, 86, .74, .7), (250, 69, 1, 1)]
    at = lambda k, i: (planes[k][0] + nodes[i][0] * 47 * planes[k][2], planes[k][1] + nodes[i][1] * 42 * planes[k][2])
    ink(p, "".join(curve([at(k, i) for k in range(5)]) for i in range(24)), .15, .5)
    for k, (_, _, z, o) in enumerate(planes):
        ink(p, "".join(line([at(k, i), at(k, j)]) for i, j in links), o * .5, .6)
        ink(p, dust([at(k, i) for i in range(24)]), o, 1 + 1.6 * z)
    for m, i in enumerate((3, 11, 17)):
        way = [at(k, i) for k in range(5)]
        ink(p, curve(way), .6, .7, "green")
        rush(p, curve(way), 260, 9, m * 3, "green", 1.1, 60)
        for k in range(5):
            spark(p, *way[k], .7 + 1.1 * planes[k][2], "green")
    veil(p, 0, 0, 0, 22)


def distributed_task_scheduler(p):
    """Servers stand on the hash ring, one of them leads, a graph of jobs hangs in the middle."""
    cx, cy, rx, q = W / 2, 142, 158, .27
    sky(p, 40)
    mist(p, cx, 74, 170, 74, .5)
    for k, o, w in ((1, .7, .8), (1.04, .25, .5), (.93, .25, .5), (.6, .13, .5), (.3, .12, .5)):
        ink(p, oval(cx, cy, rx * k, rx * k * q), o, w)
    ink(p, "".join(line([polar(cx, cy, rx * (.93 if t % 5 else .89), t * 4, q), polar(cx, cy, rx, t * 4, q)]) for t in range(90)), .3, .5)
    per = girth(rx, rx * q)
    key(p, "ky", f"to{{stroke-dashoffset:{-round(per / 34, 2)}}}", 2.6)
    p += f'<path class="ky" d="{oval(cx, cy, rx, rx * q)}" stroke-width="2.6" stroke-dasharray="0 {per / 34:.2f}"/>'
    # the graph of jobs
    dag = {0: (0, -48), 1: (-46, -24), 2: (0, -20), 3: (46, -24), 4: (-26, 6), 5: (28, 8), 6: (0, 34)}
    at = lambda i: (cx + dag[i][0] * 1.25, 64 + dag[i][1] * 1.08)
    way = "".join(bend(*at(a), at(a)[0], (at(a)[1] + at(b)[1]) / 2, at(b)[0], (at(a)[1] + at(b)[1]) / 2, *at(b)) for a, b in ((0, 1), (0, 2), (0, 3), (1, 4), (2, 4), (2, 5), (3, 5), (4, 6), (5, 6)))
    ink(p, way, .55, .7)
    rush(p, way, 62, 4.5, 0, w=1, dash=26)
    for i in dag:
        x, y = at(i)
        solid(p, oval(x, y, 5.4))
        ink(p, oval(x, y, 5.4), .85, .8)
        spark(p, x, y, 1.6)
    # servers; the leader is the one in front on the right
    angles = [-136, -44, -5, 38, 91, 141, 184]
    lead = 3
    lx, ly = polar(cx, cy, rx, angles[lead], q)
    beat = ""
    for i, a in enumerate(angles):
        if i != lead:
            x, y = polar(cx, cy, rx, a, q)
            beat += bend(lx, ly, lx + (cx - lx) * .55, ly - 12, x + (cx - x) * .55, y - 12, x, y)
    ink(p, beat, .32, .6, "green")
    rush(p, beat, 300, 6, 0, "green", 1, 60)
    p += f'<path d="{bend(*at(6), at(6)[0], cy - 6, lx - 40, ly - 14, lx, ly)}" stroke-width=".6" stroke-opacity=".5" stroke-dasharray="2 3"/>'
    for i in sorted(range(7), key=lambda i: math.sin(math.radians(angles[i]))):
        x, y = polar(cx, cy, rx, angles[i], q)
        z = 1 + .3 * math.sin(math.radians(angles[i]))
        c, h, w = ("green", 92, 9) if i == lead else ("white", 60 * z, 7.6 * z)
        beam = lin(p, 0, y, 0, y - h, (0, .95), (.4, .35), (1, 0), c=c)
        p += f'<path d="M{n(x)} {n(y)}V{n(y - h)}" stroke="{beam}" stroke-width="{1.4 if i == lead else 1}"/><path d="M{n(x - w)} {n(y)}V{n(y - h * .72)}M{n(x + w)} {n(y)}V{n(y - h * .72)}" stroke="{beam}" stroke-width=".6" stroke-opacity=".7"/>'
        for m in range(4):
            ink(p, oval(x, y - m * h * .12, w, w * q), .95 - .2 * m, .8, c)
        spark(p, x, y, 1.9 * z, c)
    halo(p, lx, ly, 60, 34, .6, "green")
    key(p, "ld", "0%,100%{transform:scale(.6);opacity:.9}70%{transform:scale(2.4);opacity:0}71%{transform:scale(.6);opacity:0}", 6, "ease-out")
    p += f'<g transform="translate({n(lx)} {n(ly)})"><path class="ld" d="{oval(0, 0, 13, 13 * q)}" stroke="{C["green"]}" stroke-width="1"/></g>'


def glaz_dyavola(p):
    """The devil's eye: fibres of light round a red slit, the lashes end in what it has found."""
    r, cx, cy, R = p.rnd, 192, 101, 66
    lid = lambda k, up: bend(26 - k * 5, 122 + k * (1.2 if up else 1.6), 92 - k * 3, (30 if up else 180) + (-6.2 if up else 4.6) * k, 262 + k * 3, (12 if up else 178) + (-6.0 if up else 4.6) * k, 360 + k * 5, 92 + k * (-1.6 if up else 1.2))
    eye = bend(26, 122, 92, 30, 262, 12, 360, 92) + "C" + seq([round(v * 10) for v in (262, 178, 92, 180, 26, 122)]) + "z"
    halo(p, cx, cy, 200, 130, .16, "red")
    # lashes
    ends, lash = [], ""
    P = lambda t: tuple((1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * b + 3 * (1 - t) * t * t * c + t ** 3 * d for a, b, c, d in ((26, 92, 262, 360), (122, 30, 12, 92)))
    for i in range(38):
        t = .04 + .92 * i / 37
        x, y = P(t)
        a = math.radians(-160 + 140 * t + r.uniform(-5, 5))
        m = r.uniform(20, 58)
        ex, ey = x + math.cos(a) * m, max(y + math.sin(a) * m * .8, r.uniform(7, 14))
        lash += bend(x, y, x + (cx - x) * -.05, y - 8, ex - math.cos(a) * 9, ey + 9, ex, ey)
        ends.append((ex, ey))
    p += f'<path d="{lash}" stroke="{rad(p, cx, cy, 190, (0, .7), (.45, .5), (1, .1))}" stroke-width=".55"/>'
    ink(p, dust(ends[::2]), .9, 1.8)
    ink(p, dust(ends[1::2]), .55, 1.3)
    for i in range(1, 7):
        ink(p, lid(i, True), .42 / i ** .7, .6)
        ink(p, lid(i, False), .36 / i ** .7, .6)
    p.define(f'<clipPath id="eye"><path d="{eye}"/></clipPath>')
    solid(p, eye)
    p += '<g clip-path="url(#eye)">'
    ink(p, "".join(bend(x, y, x + (cx - x) * .3, y + (v - y) * .75, x + (cx - x) * .55, v, cx, v) for x, y in ((26, 122), (360, 92)) for v in range(25, 181, 6)), .15, .5)
    sway(p, "gz", 9, 0, 14)
    p += '<g class="gz">'
    solid(p, oval(cx, cy, R))
    p += f'<g transform="translate({cx} {cy})"><g {spin(p, "ir", 160)}>'
    outer = inner = ""
    for i in range(210):
        a = i / 210 * 360 + r.uniform(-.6, .6)
        r0, r1 = r.uniform(24, 33), r.uniform(55, 65)
        w = r.uniform(-3, 3)
        outer += line([polar(0, 0, r0 + (r1 - r0) * t / 4, a + w * math.sin(t * .8)) for t in range(5)])
        if i % 2:
            inner += line([polar(0, 0, r.uniform(9, 15), a), polar(0, 0, r.uniform(24, 40), a + r.uniform(-3, 3))])
    p += f'<path d="{outer}" stroke="{rad(p, 0, 0, 66, (0, .1), (.38, .35), (.62, .95), (.85, .55), (1, .25))}" stroke-width=".55"/>'
    p += f'<path d="{inner}" stroke="{rad(p, 0, 0, 42, (0, 1), (.45, .95), (1, .1), c="red")}" stroke-width=".7"/>'
    p += "</g>"
    ink(p, oval(0, 0, R), .85, 1.2)
    ink(p, oval(0, 0, R - 3.5), .3, .6)
    halo(p, 0, 0, 74, o=.62, c="red")
    key(p, "pu", "0%,100%{transform:none}50%{transform:scaleX(.62)}", 9, "ease-in-out")
    slit = "M0 -42C9 -22 12 -10 12 0C12 10 9 22 0 42C-9 22 -12 10 -12 0C-12 -10 -9 -22 0 -42z"
    p += '<g class="pu">'
    lit(p, slit, "red", 1.6)
    solid(p, slit)
    p += "</g></g>"
    p += "</g>"
    flare(p, cx - 27, cy - 30, .8, size=.6)
    p.define(f'<linearGradient id="shade" x2="0" y2="1"><stop offset="0" stop-color="{BG}" stop-opacity=".95"/><stop offset=".32" stop-color="{BG}" stop-opacity="0"/></linearGradient>')
    p += f'<path d="{eye}" fill="url(#shade)" stroke="none"/></g>'
    lit(p, lid(0, True), w=1.7)
    lit(p, lid(0, False), w=1, o=.8)
    veil(p, 20, 12, 20, 12)


def web_data_pipeline(p):
    """A crawler walks a web of pages. Only the ones that changed light up."""
    r, cam = random.Random(21), Cam(136, 98, 300, 3.3, 0, 27)
    sky(p, 40, clear=(290, 24, 383, 180))
    mist(p, 136, 98, 180, 98, .55)
    m, turns = 21, 13
    ang = [(i + r.uniform(-.24, .24)) / m * math.tau for i in range(m)]
    reach = [1.62 + .5 * abs(math.cos(a)) + r.uniform(-.08, .1) for a in ang]
    at = lambda R, a: cam(R * math.cos(a) * 1.05, R * math.sin(a))
    spokes = "".join(line([at(.05, a), at(R * 1.5, a)]) for a, R in zip(ang, reach))
    p += f'<path d="{spokes}" stroke="{rad(p, 136, 98, 200, (0, .75), (.5, .4), (1, .12))}" stroke-width=".6"/>'
    knots, silk = [], "M" + "{} {}".format(*map(n, at(.12, ang[0])[:2]))
    g = lambda t: .12 + .0072 * t ** .97 * (reach[t % m] / 1.62)
    for t in range(turns * m):
        a, b = ang[t % m], ang[(t + 1) % m]
        b += math.tau if b < a else 0
        R0, R1 = g(t), g(t + 1)
        x1, y1, _ = at(R1, b)
        mx, my, _ = at((R0 + R1) / 2 * (.8 - .02 * r.random()), (a + b) / 2)
        silk += f"Q{n(mx)} {n(my)} {n(x1)} {n(y1)}"
        knots.append((x1, y1))
    p.define(f'<path id="silk" d="{silk}"/>')
    p += f'<use href="#silk" stroke="{rad(p, 136, 98, 180, (0, .85), (.5, .5), (1, .2))}" stroke-width=".55"/>'
    p += f'<use href="#silk" stroke="{sweep(p, 0, 0, W, 60, 9, .9)}" stroke-width=".8"/>'
    dew = [q for q in knots if r.random() < .42]
    ink(p, dust(dew[::2]), .9, 1.7)
    ink(p, dust(dew[1::2]), .6, 1.2)
    new = [knots[i] for i in (64, 97, 133, 158, 190, 214, 243)]
    key(p, "nw", "0%,100%{opacity:.45}50%{opacity:1}", 6, "ease-in-out")
    for i, (x, y) in enumerate(new):
        spark(p, x, y, 2, "green", a=f'class="nw" {late(i * .85)}')
    p += f'<g opacity="0"><set attributeName="opacity" to="1"/>{p.star(0, 0, "white", 2.2, 1, "stroke=" + chr(34) + "none" + chr(34))}<animateMotion dur="60s" repeatCount="indefinite" keyPoints="0;1;0" keyTimes="0;.5;1" calcMode="linear"><mpath href="#silk"/></animateMotion></g>'
    # clean rows come out along one spoke; one is new, the rest was already there
    way = [at(R / 40, ang[0]) for R in range(12, 160)]
    way = [q for q in way if q[0] < 284]
    (x0, y0, _), (fx, fy, _), d, out = way[0], way[-1], "", ""
    for i in range(9):
        y = 36 + i * 16
        w = bend(fx, fy, fx + 22, fy + 22 * (fy - y0) / (fx - x0), fx + 16, y, fx + 36, y)
        u = "".join(f"M{322 + a} {y}h{b}" for a, b in ((0, 12), (18, 9 + 7 * r.random() // 1), (40, 14)))
        if i == 5:
            new_way, new_row = w, u
        else:
            d, out = d + w, out + u
    ink(p, d + line([q for q in way if q[0] > 226]), .4, .6)
    ink(p, out, .55, 1.5)
    ink(p, new_way, .9, .8, "green")
    lit(p, new_row, "green", 1.7)
    rush(p, line(way) + new_way[new_way.index("C"):], 185, 7, 0, "green", 1.2, 50)
    veil(p, 12, 14, 0, 14)


def flutter_ble_heart_rate(p):
    """A heart of light beats, its trace runs through it and survives a gap in the signal."""
    cx, cy, k = W / 2, 88, 5.1
    sky(p, 40)
    mist(p, cx, 98, 190, 98, .45)
    out = [(16 * math.sin(t) ** 3, 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) for t in (i / 720 * math.tau for i in range(720))]
    # the flat outline is inflated like a balloon: a membrane over a grid of half units
    cols, rows = 68, 62
    X, Y = (lambda i: -16.75 + i * .5), (lambda j: 12.4 - j * .5)
    span = []
    for j in range(rows):
        xs = sorted(a[0] for a, b in zip(out, out[1:] + out[:1]) if (a[1] - Y(j)) * (b[1] - Y(j)) <= 0)
        cuts = [q for i, q in enumerate(xs) if not i or q - xs[i - 1] > .2]
        cuts = [q for q in cuts if len(cuts) % 2 == 0 or abs(q) > .2]     # the notch touches this row in one point
        span.append(list(zip(cuts[::2], cuts[1::2])))
    cells = [(j, i) for j in range(1, rows - 1) for i in range(1, cols - 1) if any(a < X(i) < b for a, b in span[j])]
    f = [[0.0] * cols for _ in range(rows)]
    for _ in range(110):
        for j, i in cells:
            f[j][i] += 1.8 * ((f[j - 1][i] + f[j + 1][i] + f[j][i - 1] + f[j][i + 1] + .25) / 4 - f[j][i])
    e = math.radians(20)
    at = lambda x, y, z: (x * k, -(y * math.cos(e) - z * math.sin(e)) * k)
    d = ""
    for j in range(1, rows - 1):
        for a, b in span[j]:
            if b - a < 6 and j < 9:
                continue
            run = [at(a, Y(j), 0)] + [at(X(i), Y(j), 2 * math.sqrt(max(0, f[j][i]))) for i in range(cols) if a < X(i) < b] + [at(b, Y(j), 0)]
            d += line(run)
    key(p, "ht", "0%,100%{transform:scale(1)}14%{transform:scale(1.035)}34%{transform:scale(1)}", 3.6, "ease-in-out")
    p.define(f'<path id="hrt" d="{d}"/>')
    rim = line([at(a, b, 0) for a, b in out[::6]], True)
    p.define(f'<clipPath id="hrc"><path d="{rim}"/></clipPath>')
    p += f'<g transform="translate({n(cx)} {cy})"><g class="ht"><g clip-path="url(#hrc)">'
    p += f'<use href="#hrt" stroke="{rad(p, -14, -40, 140, (0, 1), (.4, .8), (.75, .4), (1, .22))}" stroke-width=".65"/>'
    p += f'<use href="#hrt" stroke="{sweep(p, 0, -80, 0, 190, 7.2, .8)}" stroke-width=".9"/></g>'
    lit(p, rim, w=1.1)
    p += "</g></g>"
    beat = ((0, 0), (9, 0), (13, -6), (17, 0), (22, 0), (25, 6), (31, -52), (38, 30), (42, 0), (50, 0), (57, -11), (65, 0))
    pts = [(-4, 112)]
    for x0 in (30, 162, 296):
        pts += [(x0 + x, 112 + y * (1 if x0 == 162 else .8)) for x, y in beat]
    pts.append((W + 4, 112))
    lit(p, line([q for q in pts if q[0] < 250]), "green", 1.2, .85)
    lit(p, line([q for q in pts if q[0] > 292]), "green", 1.2, .85)
    ink(p, "M234 112H294", .9, 1.7, "green", 'stroke-dasharray="0 6"')
    rush(p, line(pts), sum(math.dist(a, b) for a, b in zip(pts, pts[1:])), 7.2, 0, "white", 1.7, 150, 1)
    veil(p, 30, 0, 30, 0)


def netprobe(p):
    """A satellite scans a turning globe of hosts, slice by slice."""
    r, cx, cy, R, tilt = p.rnd, 172, 102, 84, 14
    sky(p, 50)
    mist(p, cx, 100, 172, 98, .5)
    p += f'<g transform="translate({cx} {cy})rotate({tilt})">'
    solid(p, oval(0, 0, R))
    p += f'<path d="{oval(0, 0, R)}" stroke="{lin(p, 40, -90, -30, 90, (0, .95), (.5, .4), (1, .15))}" stroke-width="1"/>'
    par = lambda a: (R * math.cos(math.radians(a)), R * math.sin(math.radians(a)))
    ink(p, "".join(oval(0, -y, x, x * .17) for x, y in map(par, range(-75, 76, 15))), .13, .5)
    m, secs = 18, 44
    frames = "".join(f"{t / 24 * 100:.1f}%{{transform:scaleX({math.sin((t / 24 - .25) * math.tau):.3f});opacity:{1 if 0 < t < 12 else .22 if 12 < t < 24 else .5}}}" for t in range(25))
    key(p, "mr", frames, secs)
    hot = {2: 24, 7: -18, 11: 41, 15: 5}
    for i in range(m):
        a = i / m
        st = f'style="animation-delay:{-a * secs:.2f}s;transform:scaleX({math.sin((a - .25) * math.tau):.3f});opacity:{1 if a < .5 else .22}"'
        arc = line([(R * math.cos(math.radians(t)), R * math.sin(math.radians(t))) for t in range(-90, 91, 9)])
        hosts = [par(math.degrees(math.asin(r.uniform(-.96, .96)))) for _ in range(20)]
        p += f'<g class="mr" {st}>'
        flat = 'vector-effect="non-scaling-stroke"'
        ink(p, arc, .2, .6, x=flat)
        ink(p, dust(hosts[:8]), 1, 2.1, x=flat)
        ink(p, dust(hosts[8:]), .7, 1.4, x=flat)
        if i in hot:
            for wd, o in ((13, .12), (7.5, .25), (4, 1)):
                ink(p, dust([par(hot[i])]), o, wd, "red", flat)
        p += "</g>"
    # the slice that is being read
    lat = [72 - 144 * i / 12 for i in range(13)]
    way = lat + lat[-2::-1]
    key(p, "sl", "".join(f"{i / 24 * 100:.1f}%{{transform:translateY({n(-R * math.sin(math.radians(a)))}px) scale({math.cos(math.radians(a)):.3f})}}" for i, a in enumerate(way)), 16)
    a = 12
    p += f'<g class="sl" style="transform:translateY({n(-R * math.sin(math.radians(a)))}px) scale({math.cos(math.radians(a)):.3f})">'
    fill(p, oval(0, 0, R, R * .17), .16, "red")
    lit(p, oval(0, 0, R + 1, R * .17), "red", 1.2)
    p += "</g></g>"
    # the satellite and its fan
    sx, sy = 336, 34
    aim, t = [], math.radians(tilt)
    ct, st = math.cos(t), math.sin(t)
    for a in way:                                         # the fan touches the rim of the slice in two points
        y, A = -R * math.sin(math.radians(a)), R * math.cos(math.radians(a))
        dx, dy = cx - y * st - sx, cy + y * ct - sy
        u, v = -(dx * ct + dy * st) / A, (dx * st - dy * ct) / (A * .17)
        b, c = math.atan2(v, u), math.acos(1 / math.hypot(u, v))
        (x0, y0), (x1, y1) = sorted(((dx + A * math.cos(e) * ct - A * .17 * math.sin(e) * st, dy + A * math.cos(e) * st + A * .17 * math.sin(e) * ct) for e in (b - c, b + c)), key=lambda q: q[1])
        aim.append("matrix({:.1f},{:.1f},{:.1f},{:.1f},0,0)".format((x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2))
    key(p, "fn", "".join(f"{i / 24 * 100:.1f}%{{transform:{b}}}" for i, b in enumerate(aim)), 16)
    fan = lin(p, 0, 0, 1, 0, (0, .55), (.5, .3), (1, .1), c="red")
    p += f'<g transform="translate({sx} {sy})"><g class="fn" style="transform:{aim[5]}">'
    p += f'<path d="M0 0L1 -1V1z" fill="{fan}" fill-opacity=".6" stroke="none"/>'
    p += f'<path d="M0 0L1 -1M0 0L1 1M0 0L1 -.33M0 0L1 .33" stroke="{fan}" stroke-width=".7" vector-effect="non-scaling-stroke"/></g></g>'
    p += f'<g transform="translate({sx} {sy})rotate(-24)">'
    solid(p, "M-5 -5h10v10h-10z")
    ink(p, "M-5 -5h10v10h-10zM-5 0h-5M5 0h5M-26 -4.5h16v9h-16zM10 -4.5h16v9h-16zM-21 -4.5v9M-15.5 -4.5v9M15.5 -4.5v9M21 -4.5v9", .95, .8)
    p += "</g>"
    spark(p, sx, sy, 1.8, "red")


def email_deliverability_checker(p):
    """A letter flies through three gates. The one that would send it to spam is broken and red."""
    r, cam = p.rnd, Cam(144, 90, 298, 5, 0, 38)
    sky(p, 50, clear=(130, 128, 330, 200))
    mist(p, 116, 92, 116, 92, .4)
    mist(p, 296, 90, 87, 90, .7, "red")
    rim = lambda x, R, a0=0, a1=360, m=60: [cam(x, R * math.cos(math.radians(a0 + (a1 - a0) * t / m)), R * math.sin(math.radians(a0 + (a1 - a0) * t / m))) for t in range(m + 1)]
    way = [cam(-2.4 + 13 * i / 40, 0, 0) for i in range(41)]
    ink(p, line(way), .7, .8, x='stroke-dasharray=".5 4.5"')
    for x, name in ((6.1, "dmarc"), (3.35, "dkim"), (1.12, "spf")):
        bad = name == "dmarc"
        c, arc = ("red", (70, 392)) if bad else ("white", (0, 360))
        for R, dx, o, w in ((1.25, .2, .6, .6), (1.36, 0, .4, .6), (1.46, 0, .2, .5), (1.56, 0, .1, .5)):
            ink(p, line(rim(x + dx, R, *arc)), o, w, c)
        ink(p, "".join(line([cam(x, 1.25 * math.cos(math.radians(t)), 1.25 * math.sin(math.radians(t))), cam(x + .2, 1.25 * math.cos(math.radians(t)), 1.25 * math.sin(math.radians(t)))]) for t in range(0, 360, 5) if not bad or not 32 < t < 70), .5, .5, c)
        ink(p, "".join(line([cam(x, R * math.cos(math.radians(t)), R * math.sin(math.radians(t))) for R in (1.25, 1.36)]) for t in range(0, 360, 15) if not bad or not 32 < t < 70), .5, .6, c)
        lit(p, line(rim(x, 1.25, *arc)), c, 1.3, 1)
        if bad:
            for t in arc:
                spark(p, *cam(x, 1.25 * math.cos(math.radians(t)), 1.25 * math.sin(math.radians(t)))[:2], 1.7, "red")
        q = cam(x, -1.56, 0)
        label(p, q[0], q[1] + 15, name, "red" if bad else "ink")
    rush(p, line(way), math.dist(way[0][:2], way[-1][:2]), 9, 0, "white", 1.5, 80)
    # the letter
    at = lambda u, v: cam(-1.18 + u * .82, v * .54, 0)
    sway(p, "fl", 3.5, 1.5, 9)
    p += '<g class="fl">'
    for i in range(11):
        y = -.52 + i * .104
        a, b = cam(-2.95 + r.uniform(0, .55), y, 0), cam(-2.0, y, 0)
        p += f'<path d="{line([a, b])}" stroke="{lin(p, a[0], a[1], b[0], b[1], (0, 0), (1, .6))}" stroke-width=".7"/>'
    e = line([at(-1, -1), at(1, -1), at(1, 1), at(-1, 1)], True)
    solid(p, e)
    fill(p, e, .09)
    ink(p, line([at(-1, -1), at(-.14, .04)]) + line([at(1, -1), at(.14, .04)]), .55, .7)
    lit(p, e, w=1.2)
    lit(p, line([at(-1, 1), at(0, -.14), at(1, 1)]), w=1.1)
    p += "</g>"


def slot_math_demo(p):
    """Three drums roll and stop on the line, one after the other."""
    w, gap, cy, R, step = 92, 16, 100, 94, 56
    x0 = (W - 3 * w - 2 * gap) / 2
    mist(p, W / 2, cy, 190, 98, .5)
    icons = {
        "seven": "M-17 -26H17C8 -10 0 6 -3 27M-17 -26V-17",
        "cherry": oval(-11, 11, 9) + oval(12, 14, 9) + "M-9 2C-6 -9 0 -17 9 -21C11 -12 13 -4 13 5M9 -21C17 -25 24 -22 27 -16C20 -12 13 -14 9 -21",
        "gem": "M-24 -7L-13 -20H13L24 -7L0 22zM-24 -7H24M-13 -20L-8 -7L0 22L8 -7L13 -20M-8 -7L0 -20L8 -7",
        "bell": "M-20 14C-13 8 -15 -4 -11 -12C-8 -19 -4 -20 0 -20S8 -19 11 -12C15 -4 13 8 20 14zM-5 18A5.5 5.5 0 0 0 5 18M0 -20V-24",
        "star": line([polar(0, 1, 23 if i % 2 == 0 else 9.5, -90 + i * 36) for i in range(10)], True),
        "bar": "M-29 -13H29V13H-29zM-26 -10H26V10H-26z",
    }
    bar = p.t(0, 5.6, "BAR", 16, "white", "l", "middle", 60, attrs='stroke="none"')
    p.define("".join(f'<g id="{k}"><path d="{d}"/>{bar if k == "bar" else ""}</g>' for k, d in icons.items()))
    order = (("seven", "gem", "cherry", "bar", "bell", "star"), ("seven", "bar", "star", "cherry", "gem", "bell"), ("seven", "bell", "gem", "star", "cherry", "bar"))
    for c in range(3):
        hw = w / 2
        p += f'<g transform="translate({n(x0 + c * (w + gap) + hw)} {cy})">'
        # the drum: lines that close up towards its edges, two rims
        d = "".join(f"M{n(-hw)} {n(R * math.sin(math.radians(a)))}H{n(hw)}" for a in range(-84, 85, 6))
        p += f'<path d="{d}" stroke="{lin(p, 0, -R, 0, R, (0, .3), (.3, .13), (.5, .05), (.7, .13), (1, .3))}" stroke-width=".5"/>'
        for q, o, m in ((hw, 1, 1), (hw + 3, .5, .6)):
            p += f'<path d="M{n(-q)} {-R}V{R}M{n(q)} {-R}V{R}" stroke="{lin(p, 0, -R, 0, R, (0, .1), (.5, o), (1, .1))}" stroke-width="{m}"/>'
        key(p, f"d{c}", f"0%,40%{{transform:none}}{66 + 9 * c}%,100%{{transform:translateY({6 * step}px)}}", 16, "cubic-bezier(.45,0,.3,1)")
        p += f'<g class="d{c}" stroke-width="1.1" stroke-opacity=".8">'
        for k in range(-7, 2):
            p += f'<use href="#{order[c][k % 6]}" y="{k * step}"/>'
        p += "</g></g>"
    veil(p, 0, 48, 0, 48)
    key(p, "win", "0%,38%{opacity:1}43%,85%{opacity:0}90%,100%{opacity:1}", 16)
    p += f'<g class="win" stroke="{C["green"]}">'
    for c in range(3):
        x = n(x0 + c * (w + gap) + w / 2)
        for m, o in ((9, .1), (4.5, .22), (1.8, 1)):
            p += f'<use href="#seven" x="{x}" y="{cy}" stroke-width="{m}" stroke-opacity="{o}"' + (' stroke="#eafff6"/>' if o == 1 else "/>")
    p += "</g>"
    for a, b in ((5, x0 - 8), (x0 + w + 3.5, x0 + w + gap - 3.5), (x0 + 2 * w + gap + 3.5, x0 + 2 * w + 2 * gap - 3.5), (x0 + 3 * w + 2 * gap + 8, W - 5)):
        lit(p, f"M{n(a)} {cy}H{n(b)}", "green", 1.1)


def table_games_math(p):
    """A roulette wheel: every pocket is one of 37 equal chances."""
    cx, cy, q, m = W / 2, 104, .46, 37
    sky(p, 30)
    mist(p, cx, 98, 191, 98, .6)
    R = 168
    for h, o in ((9, .5), (5, .25)):                      # the bowl has a height
        ink(p, f"M{n(cx - R)} {cy}v{h}A{R} {n(R * q)} 0 0 0 {n(cx + R)} {cy + h}v-{h}", o, .8)
    p += f'<g transform="translate({n(cx)} {cy})scale(1 {q})">'
    solid(p, oval(0, 0, R))
    ink(p, oval(0, 0, R) + oval(0, 0, R - 5), .9, 1)
    ink(p, oval(0, 0, R - 24) + oval(0, 0, R - 27), .5, .8)
    for i in range(8):                                    # the diamonds on the bowl
        x, y = polar(0, 0, R - 15, i * 45 + 22.5)
        ink(p, f"M{n(x)} {n(y - 5)}l3.5 5l-3.5 5l-3.5 -5z", .8, .9)
    p += f'<g {spin(p, "wh", 36)}>'
    a0 = 360 / m
    seg = lambda r0, r1, i: line([polar(0, 0, r1, (i - .5) * a0 + a0 * t / 4) for t in range(5)] + [polar(0, 0, r0, (i + .5) * a0 - a0 * t / 4) for t in range(5)], True)
    zero = 8
    fill(p, "".join(seg(98, 136, i) for i in range(m) if i != zero and (i - zero) % m % 2), .17)
    fill(p, seg(98, 136, zero), .75, "green")
    ink(p, "".join(line([polar(0, 0, 74, (i + .5) * a0), polar(0, 0, 138, (i + .5) * a0)]) for i in range(m)), .85, .8)
    ink(p, oval(0, 0, 138) + oval(0, 0, 117) + oval(0, 0, 98) + oval(0, 0, 74), .7, .9)
    ink(p, "".join(line([polar(0, 0, 26, i * 10), polar(0, 0, 74, i * 10 + 14)]) for i in range(36)), .2, .7)
    lit(p, seg(98, 136, zero), "green", 1.2)
    p += "</g></g>"
    # the turret stands on the wheel
    ink(p, "".join(oval(cx, cy - h, w_, w_ * q) for h, w_ in ((0, 30), (4, 26), (12, 12), (30, 7), (38, 10), (41, 7))), .8, .8)
    ink(p, f"M{cx - 26} {cy - 4}C{cx - 14} {cy - 8} {cx - 9} {cy - 14} {cx - 7} {cy - 30}M{cx + 26} {cy - 4}C{cx + 14} {cy - 8} {cx + 9} {cy - 14} {cx + 7} {cy - 30}", .8, .8)
    p += f'<g transform="translate({cx} {cy - 34})"><g transform="scale(1 {q})"><g class="wh">'
    ink(p, "M-34 0H34M0 -34V34", .9, 1.4)
    p += "</g></g></g>"
    flare(p, cx, cy - 43, .9, size=.7)
    # the ball runs the other way
    rx, ry = R - 12, (R - 12) * q
    per = girth(rx, ry)
    back = f"M{n(cx + rx)} {cy}A{n(rx)} {n(ry)} 0 1 0 {n(cx - rx)} {cy}A{n(rx)} {n(ry)} 0 1 0 {n(cx + rx)} {cy}"
    rush(p, back, per, 9, 0, "green", 1.4, 210, .8, loop=True)
    bx, by = polar(cx, cy, rx, -115, q)
    p.define(f'<path id="bl" d="M{n(cx + rx - bx)} {n(cy - by)}a{n(rx)} {n(ry)} 0 1 0 {n(-2 * rx)} 0a{n(rx)} {n(ry)} 0 1 0 {n(2 * rx)} 0"/>')
    p += f'<g transform="translate({n(bx)} {n(by)})"><g>'
    halo(p, 0, 0, 13, o=.8, c="green")
    p += f'<circle r="2.6" fill="#fff" stroke="none"/><animateMotion dur="9s" begin="-{210 / per * 9:.2f}s" repeatCount="indefinite"><mpath href="#bl"/></animateMotion></g></g>'


def mt5_claude_bridge(p):
    """A bridge of closed trades: candles hang from its cable, one of them is being reviewed."""
    r = random.Random(231)
    deck, tops, sea, t1, t2 = 118, 22, 148, 96, 287
    sky(p, 40)
    mist(p, W / 2, sea - 4, 230, 52, .42)

    def cable(x):
        if t1 <= x <= t2:
            u = (x - (t1 + t2) / 2) / ((t2 - t1) / 2)
            return deck - 20 - (deck - 20 - tops) * u * u
        u = min(1, (t1 - x if x < t1 else x - t2) / 128)
        return tops + (deck - 8 - tops) * (1 - (1 - u) ** 2)
    road = lambda x: deck - 5 * (1 - ((x - W / 2) / (W / 2)) ** 2)
    main = [(x, cable(x)) for x in sorted({t1, t2, *range(-6, W + 7, 4)})]
    p += '<g id="br">'
    ink(p, line([(x + 7, y - 6) for x, y in main]), .32, .6)
    ink(p, "".join(f"M{x + 7} {n(cable(x) - 6)}V{n(road(x) - 5)}" for x in range(4, W, 9)), .13, .5)
    ink(p, line([(x, road(x) - 5) for x in range(-6, W + 7, 8)]), .4, .6)
    v, mark, wick, up, down = .35, None, "", "", ""
    xs = [x for x in range(6, W, 9) if not any(-6 < x - t < 13 for t in (t1, t2))]
    for i, x in enumerate(xs):
        a, b = cable(x), road(x)
        c = min(.8, max(.16, v + (.46 - v) * .22 + r.gauss(0, .2)))
        c += .09 if abs(c - v) < .06 else 0
        if b - a > 15:
            y0, y1 = b - (b - a) * v, b - (b - a) * c
            top, bot = min(y0, y1), max(y0, y1)
            d = f"M{n(x - 2.7)} {n(top)}h5.4v{n(bot - top)}h-5.4z"
            wick += f"M{x} {n(a)}V{n(top)}M{x} {n(bot)}V{n(b)}"
            if 128 < x < 170 and not mark and c > v and bot - top > 7:
                mark = (x, (top + bot) / 2, d)
            elif c > v:
                up += d
            else:
                down += d
        else:
            wick += f"M{x} {n(a)}V{n(b)}"
        v = c
    ink(p, wick, .45, .6)
    ink(p, up, 1, .9)
    fill(p, down, .62)
    lit(p, line(main), w=1.2)
    for x in (t1, t2):
        for dx, dy, o in ((7, -6, .4), (0, 0, 1)):
            ink(p, f"M{x - 4 + dx} {sea + dy}V{tops - 7 + dy}M{x + 4 + dx} {sea + dy}V{tops - 7 + dy}M{x - 4 + dx} {tops - 7 + dy}H{x + 4 + dx}", o, 1)
            ink(p, "".join(f"M{x - 4 + dx} {y + dy}l8 11.5m0 -11.5l-8 11.5m0 -11.5h8" for y in range(tops - 5, sea - 6, 12)), o * .5, .5)
    ink(p, line([(x, road(x)) for x in range(-6, W + 7, 8)]) + line([(x, road(x) + 3.4) for x in range(-6, W + 7, 8)]), .95, .8)
    ink(p, "".join(line([(x, road(x)), (x + 4.5, road(x) + 3.4), (x + 9, road(x))]) for x in range(-6, W, 9)), .4, .5)
    key(p, "tr", "to{stroke-dashoffset:-27}", 3)
    p += f'<path class="tr" d="{line([(x, road(x) - 2.6) for x in range(-6, W + 7, 8)])}" stroke-width="2" stroke-dasharray="0 27"/>'
    x, y, d = mark
    fill(p, d, .9, "green")
    lit(p, d, "green", 1)
    halo(p, x, y, 36, o=.6, c="green")
    p += "</g>"
    for t in (t1, t2):
        flare(p, t, tops - 9, .55, size=.5)
    # the same bridge in the water
    p += f'<use href="#br" transform="matrix(1 0 0 -.62 0 {n(sea * 1.62)})" opacity=".42"/>'
    p.define(f'<linearGradient id="wt" x2="0" y2="1"><stop offset="0" stop-color="{BG}" stop-opacity="0"/><stop offset="1" stop-color="{BG}" stop-opacity=".96"/></linearGradient>')
    p += f'<rect y="{sea}" width="{W}" height="{H - sea}" fill="url(#wt)" stroke="none"/>'
    for i in range(3):
        sway(p, f"rp{i}", 9 + 4 * i, 0, 9 + 2 * i)
        d = "".join(f"M{n(q.uniform(-10, W))} {sea + 3 + j * 4.5}h{n(q.uniform(18, 70))}" for q in (p.rnd,) for j in range(i % 2, 11) for _ in range(3))
        p += f'<path class="rp{i}" d="{d}" stroke="{BG if i else C["white"]}" stroke-opacity="{.75 if i else .2}" stroke-width="{1.7 if i else .6}"/>'
    ink(p, oval(x, y, 15), .95, .9, "green")
    p += f'<g transform="translate({x} {n(y)})"><g {spin(p, "lo", 20)}>'
    ink(p, "M0 -19V-23M0 19V23M19 0H23M-19 0H-23", .95, 1, "green")
    p += "</g></g>"
    veil(p, 16, 12, 16, 0)


# ---- the card ----------------------------------------------------------------------
def draw(d):
    sizes = []
    for name, about in TEXT.items():
        live, accent = d["projects"].get(name, {}), "red" if name in RED else "green"
        p = Panel(f"card-{name}", CW, CH, f"{name}: {about}")
        p.define(f'<clipPath id="win"><rect width="{W}" height="{H}"/></clipPath>')
        p += f'<rect width="{CW}" height="{CH}" rx="12" fill="{BG}"/><g transform="translate({M} {M})" clip-path="url(#win)" fill="none" stroke="#fff" stroke-linecap="round" stroke-linejoin="round">'
        globals()[name.replace("-", "_")](p)
        p += "</g>"
        p.corners(M, M, W, H, 9, .55, 1)
        p.text(M - 1, M + H + 36, name, min(28, 28 * W / width(name, 28, "u", -18)), "ink", "u", track=-18)
        lines = wrap(about, W, 14.3)
        assert len(lines) < 4, name
        for i, s in enumerate(lines):
            p.text(M, M + H + 60 + i * 19.5, s, 14.3, "ink2")
        # one line of live numbers; the gaps give way before the numbers do
        items = [live.get("language") or ""] + [f"{short(v)} {k}" for k, v in (("stars", live.get("stars", 0)), ("downloads", live.get("downloads", 0))) if v > 1]
        items = [(s, width(s.upper(), 13, "m", 90)) for s in items if s]
        gap = min(22, (W - 15 - sum(w for _, w in items)) / max(1, len(items) - 1))
        x = M + 15
        p.dot(M + 3, CH - 21.5, accent, 2.4)
        for i, (s, w) in enumerate(items):
            p.caps(x, CH - 17, s, 13, "ink3" if i else "ink2")
            x += w + gap
        p += f'<rect x=".5" y=".5" width="{CW - 1}" height="{CH - 1}" rx="11.5" fill="none" stroke="#fff" stroke-opacity=".11"/>'
        sizes.append(p.save())
    return sizes
