# © Cyber_Lord. All rights reserved, see LICENSE. https://github.com/vladimir120307-droid
"""Chapter titles: thin type above the edge of a planet, and on the right a small picture made of light."""
import math
import re

from .kit import C, Panel, n, width

TAU = 2 * math.pi
NS = 'vector-effect="non-scaling-stroke"'       # keeps dots round and lines thin inside squashed, turning groups


# ---- small helpers ------------------------------------------------------------------
def ramp(a, b, x):
    """0 below a, 1 above b, smooth between."""
    x = min(1, max(0, (x - a) / (b - a)))
    return x * x * (3 - 2 * x)


def dots(P):
    """Points as one path: every tiny piece is a round dot."""
    return "".join(f"M{n(x)} {n(y)}h.1" for x, y in P)


def poly(P, close=False):
    return "M" + "L".join(f"{n(x)} {n(y)}" for x, y in P) + ("Z" if close else "")


def curve(P, k=1 / 6):
    """A smooth line through the points."""
    d = f"M{n(P[0][0])} {n(P[0][1])}"
    for i in range(len(P) - 1):
        a, b, c, e = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
        d += f"C{n(b[0] + (c[0] - a[0]) * k)} {n(b[1] + (c[1] - a[1]) * k)} {n(c[0] - (e[0] - b[0]) * k)} {n(c[1] - (e[1] - b[1]) * k)} {n(c[0])} {n(c[1])}"
    return d


def stops(S, c):
    return "".join(f'<stop offset="{o:.3g}" stop-color="{C.get(c, c)}" stop-opacity="{a:.3g}"/>' for o, a in S)


def fade(p, key, x0, x1, *S, c="white", up=False, extra=""):
    """A paint whose light changes from x0 to x1 (or from y0 to y1), for lines that come out of the dark."""
    a, b = ('x1="0" x2="0" y1="', '" y2="') if up else ('y1="0" y2="0" x1="', '" x2="')
    p.define(f'<linearGradient id="{key}" gradientUnits="userSpaceOnUse" {a}{n(x0)}{b}{n(x1)}">{stops(S, c)}{extra}</linearGradient>')
    return f"url(#{key})"


def spot(p, key, x, y, r, *S, c="white", extra=""):
    p.define(f'<radialGradient id="{key}" gradientUnits="userSpaceOnUse" cx="{n(x)}" cy="{n(y)}" r="{n(r)}">{stops(S, c)}{extra}</radialGradient>')
    return f"url(#{key})"


def halo(p, x, y, rx, ry=None, c="white", o=1, attrs=""):
    """Soft light without a core; squeezed flat it is a lens streak."""
    p.define(f'<radialGradient id="o{c}">{stops([(0, .62), (.12, .34), (.3, .13), (.6, .035), (1, 0)], c)}</radialGradient>')
    return (f'<ellipse cx="{n(x)}" cy="{n(y)}" rx="{n(rx)}" ry="{n(rx if ry is None else ry)}" fill="url(#o{c})"'
            + (f' opacity="{o:.3g}"' if o < 1 else "") + (f" {attrs}" if attrs else "") + "/>")


def line(d, stroke="white", w=1, o=1, attrs=""):
    return (f'<path d="{d}" fill="none" stroke="{C.get(stroke, stroke)}" stroke-width="{w:.3g}"' + (f' stroke-opacity="{o:.3g}"' if o < 1 else "")
            + f' stroke-linecap="round" stroke-linejoin="round"{" " + attrs if attrs else ""}/>')


def shows(T, a, b, c):
    """Fades a moving light in and out. Motion and fade are both SMIL: CSS runs on another clock inside an <img>."""
    return f'<animate attributeName="opacity" dur="{T}s" repeatCount="indefinite" keyTimes="0;{a};{b};{c};1" values="0;1;1;0;0"/>'


def core(p, x, y, r, c="white", glow=6, o=1):
    """A point of light: halo, colour, white-hot middle."""
    return halo(p, x, y, r * glow, c=c, o=o) + f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(r)}" fill="{C[c]}"/>' + (f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(r * .5)}" fill="#fff"/>' if c != "white" else "")


def clear(p, x0, y0, x1, y1):
    """No stars behind the words."""
    inside = lambda m: x0 < float(m[1]) < x1 and y0 < float(m[2]) < y1
    for i, q in enumerate(p.out):
        q = re.sub(r"M([\d.]+) ([\d.]+)h0", lambda m: "" if inside(m) else m[0], q)
        m = re.match(r'<circle class="tw" cx="([\d.]+)" cy="([\d.]+)"', q)
        p.out[i] = "" if m and inside(m) else q


def rim(p):
    """The hairline frame, drawn last so that nothing covers it."""
    p += f'<rect x=".5" y=".5" width="{p.w - 1}" height="{p.h - 1}" rx="11.5" fill="none" stroke="#fff" stroke-opacity=".11"/>'


def horizon(p, x, y, o=1, r=5200):
    """The lit edge of a planet, brightest under the picture, gone under the first words."""
    W, H = p.w, p.h
    Y = lambda u: y + (u - x) ** 2 / (2 * r)
    a = max(0, x - math.sqrt(2 * r * (H + 2 - y)))
    d = f"M{n(a)} {n(Y(a))}Q{n((a + W) / 2)} {n(Y(a) + (a - x) / r * (W - a) / 2)} {W} {n(Y(W))}"
    m = (x - a) / (W - a)
    st = fade(p, "hz", a, W, (0, 0), (m * .55, .14), (m, .95), (1, .15))
    p += f'<g clip-path="url(#fr)"><path d="{d}V{H}H{n(a)}Z" fill="{C["bg"]}"/>{halo(p, x, y, W * .2, 13, o=.55 * o)}{line(d, st, 1, o)}{line(d, st, 3.4, .13 * o)}</g>'


# ---- the pictures: x, y is the middle, s the scale ------------------------------------
def about(p, x, y, s, d):
    """The layers of a planet. A light rises through every one of them and becomes the sunrise."""
    H, r, half, T = p.h, p.rnd, 156 * s, 11
    R, top = 300 * s, y - 26 * s
    cy, rise = top + R, H - top
    p.define(f'<linearGradient id="ag"><stop offset="0" stop-color="#000"/><stop offset=".5" stop-color="#fff"/><stop offset="1" stop-color="#444"/></linearGradient>'
             f'<mask id="am"><rect x="{n(x - half)}" width="{n(2 * half)}" height="{H}" fill="url(#ag)"/></mask>')
    p.rule(f"@keyframes lit{{0%{{opacity:0}}2.5%{{opacity:1}}26%,100%{{opacity:0}}}}.lit{{opacity:0;animation:lit {T}s linear infinite}}")
    p.rule(f"@keyframes up{{0%{{transform:translateY({n(rise)}px);opacity:0}}5%,46%{{opacity:1}}50%,100%{{transform:none;opacity:0}}}}.up{{opacity:0;animation:up {T}s linear infinite}}")
    p.rule(f"@keyframes sun{{0%,40%,100%{{opacity:.5}}52%{{opacity:1}}}}.sun{{opacity:.75;animation:sun {T}s ease-in-out infinite}}")
    p.rule("@keyframes orb{from{transform:rotate(-5deg)}to{transform:rotate(5deg)}}.orb{animation:orb 34s ease-in-out infinite alternate}")
    air = spot(p, "air", x, cy, R * 1.24, (0, 0), (.74, 0), (.80, .10), (.806, .34), (.83, .12), (.88, .035), (1, 0))
    p += f'<g mask="url(#am)"><path d="M{n(x - half)} 0h{n(2 * half)}V{H}h{n(-2 * half)}Z" fill="{air}"/>'
    for i, k in enumerate((0, 14, 29, 47, 68, 92)):
        q, a = R - k * s, top + k * s
        h = math.sqrt(q * q - half * half)
        arc = f"M{n(x - half)} {n(cy - h)}A{n(q)} {n(q)} 0 0 1 {n(x + half)} {n(cy - h)}"
        if a > H - 3:
            break
        lights = [(q * math.sin(t), -q * math.cos(t)) for t in (r.uniform(-.62, .62) for _ in range(26 - 3 * i))]
        p += line(arc, "white", 1.3 if i == 0 else 1, (.95, .42, .34, .27, .21, .16)[i])
        p += f'<g transform="translate({n(x)} {n(cy)})"><g class="orb" style="animation-duration:{26 + 7 * i}s;animation-delay:-{n(r.uniform(3, 30))}s{";animation-direction:alternate-reverse" if i % 2 else ""}">{line(dots(lights[::2]), "white", 1.5, .75)}{line(dots(lights[1::2]), "white", 2.2, .95)}</g></g>'
        p += f'<g class="lit" style="animation-delay:{n(.48 * T * (H - a) / rise - T)}s">{line(arc, "white", 6, .13)}{line(arc, "white", 1.5)}</g>'
    p += f'</g><g clip-path="url(#fr)">{line(f"M{n(x)} {n(top)}V{H}", fade(p, "bm", top, H, (0, .8), (1, .1), up=True))}'
    p += f'<g class="sun">{halo(p, x, top, 62 * s, 54 * s)}{halo(p, x, top, 118 * s, 2.6)}{halo(p, x, top, 1.9, 46 * s)}</g>{core(p, x, top, 2.3)}'
    p += f'<g class="up">{core(p, x, top, 1.9, glow=7)}</g></g>'


def shell():
    """The 80 triangles of a round shell."""
    f = (1 + 5 ** .5) / 2
    V = [(-1, f, 0), (1, f, 0), (-1, -f, 0), (1, -f, 0), (0, -1, f), (0, 1, f), (0, -1, -f), (0, 1, -f), (f, 0, -1), (f, 0, 1), (-f, 0, -1), (-f, 0, 1)]
    unit = lambda v: tuple(c / math.hypot(*v) for c in v)
    mid = lambda a, b: unit([(q + w) / 2 for q, w in zip(a, b)])
    out = []
    for i, j, k in ((0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8),
                    (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)):
        a, b, c = unit(V[i]), unit(V[j]), unit(V[k])
        u, v, w = mid(a, b), mid(b, c), mid(c, a)
        out += [(a, u, w), (u, b, v), (w, v, c), (u, v, w)]
    return out


def spin(v, ax, ay):
    x, y, z = v
    x, z = x * math.cos(ay) + z * math.sin(ay), -x * math.sin(ay) + z * math.cos(ay)
    y, z = y * math.cos(ax) - z * math.sin(ax), y * math.sin(ax) + z * math.cos(ax)
    return x, y, z


def breaking(p, x, y, s, d):
    """A closed shell comes apart and lets the red light out."""
    R, r, D = 50 * s, p.rnd, (-.86, .16, .48)
    whole, frags = {True: set(), False: set()}, []
    for t in shell():
        t = [spin(v, .35, .30) for v in t]
        c = [sum(q) / 3 for q in zip(*t)]
        a = sum(q * w for q, w in zip(c, D)) / math.hypot(*c)
        P = [(R * q[0], -R * q[1]) for q in t]
        if a > .48:
            frags.append((((a - .48) / .52) ** 1.1, c, P))
        else:
            for i in range(3):
                whole[c[2] > 0].add(tuple(sorted((tuple(round(q, 1) for q in P[i]), tuple(round(q, 1) for q in P[(i + 1) % 3])))))
    ed = lambda E: "".join(f"M{n(a[0])} {n(a[1])}L{n(b[0])} {n(b[1])}" for a, b in sorted(E))
    p.rule("@keyframes bk{from{transform:none}to{transform:translate(var(--x),var(--y)) rotate(var(--r))}}.bk{animation:bk 9s ease-in-out infinite alternate}")
    p.rule("@keyframes co{0%,100%{opacity:.7}50%{opacity:1}}.co{animation:co 5s ease-in-out infinite}")
    warm = spot(p, "wa", 0, 0, 1.25 * R, (0, 1), (.5, .5), (1, .1), c="red")
    p += f'<g transform="translate({n(x)} {n(y)})"><g class="co">{halo(p, 0, 0, 96 * s, c="red", o=.8)}{halo(p, 0, 0, 40 * s, c="red")}</g>{line(ed(whole[False]), warm, 1, .75)}'
    beams = [(math.pi - .19 + (i - 5) * .135 + r.uniform(-.04, .04), r.uniform(74, 150)) for i in range(11)]
    beams = [(a, min(L, (50 if math.sin(a) > 0 else 60) / max(abs(math.sin(a)), .01))) for a, L in beams]
    p += line("".join(f"M{n(7 * s * math.cos(a))} {n(7 * s * math.sin(a))}L{n(L * s * math.cos(a))} {n(L * s * math.sin(a))}" for a, L in beams), spot(p, "ry", 0, 0, 150 * s, (0, .95), (.4, .4), (1, 0), c="red"), .9)
    p += line(ed(whole[True]), fade(p, "sl", -R, R, (0, .25), (.45, .5), (1, .85)), 1)
    for k, c, P in sorted(frags, key=lambda q: q[1][2]):
        m = [sum(q) / 3 for q in zip(*P)]
        L = (7 + 84 * k ** 1.25) * s
        dx, dy = L * c[0] * 1.05 - 6 * k * s, -L * c[1] * .8 + r.uniform(-7, 7) * s
        go, sh = r.uniform(.18, .42), 1 - .35 * k
        if p.small:                                                                   # the long eyebrow runs above
            dy, go = max(dy, 48 - y - m[1]), go * .6
        T = "L".join(f"{n((a - m[0]) * sh)} {n((b - m[1]) * sh)}" for a, b in P)
        hot = k < .42
        p += (f'<g transform="translate({n(m[0] + dx)} {n(m[1] + dy)})rotate({r.uniform(-50, 50) * k:.0f})"><path class="bk" d="M{T}Z" fill="{C["red"]}" fill-opacity="{.13 * (1 - k) + .02:.2g}" stroke="{C["red"] if hot else "#fff"}" '
              f'stroke-opacity="{(.95 if hot else .8) * (1 if c[2] > 0 else .5) * (1 - .4 * k):.2g}" stroke-linejoin="round" style="--x:{n(dx * go)}px;--y:{n(dy * go)}px;--r:{r.uniform(-34, 34):.0f}deg;animation-duration:{n(r.uniform(7, 12))}s;animation-delay:-{n(r.uniform(0, 9))}s"/></g>')
    p += core(p, 0, 0, 3.2 * max(s, .85), "red", 5) + "</g>"


def building(p, x, y, s, d):
    """Loose points fly in and become a lattice."""
    r, T, a, cam = p.rnd, 13, 29 * s, 400 * s
    far = (x - 262) / s - 70 if p.small else 150                                      # how far the loose points reach towards the words
    nx, ny, nz = 5, 3, 3

    def at(q):
        v = spin(((q[0] - 1.9) * a, (1 - q[1]) * a, (1 - q[2]) * a), .40, -.56)
        k = cam / (cam - v[2])
        return x + v[0] * k, y - v[1] * k, v[2]
    sites = [(i, j, k) for i in range(nx) for j in range(ny) for k in range(nz)]
    late = {q: 0 for q in sites if q[0] == 0 or q in ((1, 0, 0), (1, 2, 1), (1, 0, 2), (1, 1, 2))}
    order = sorted(late, key=lambda q: -q[0] + r.random() * 1.6)
    late = {q: i / len(order) for i, q in enumerate(order)}
    pos = {q: at(q) for q in sites}
    near = lambda z: ramp(-70 * s, 70 * s, z)
    links = [(q, w) for q in sites for w in ((q[0] + 1, q[1], q[2]), (q[0], q[1] + 1, q[2]), (q[0], q[1], q[2] + 1)) if w in pos]
    p.rule(f"@keyframes in{{0%{{transform:translate(var(--x),var(--y));opacity:0}}5%{{opacity:.9}}22%{{transform:none;opacity:1}}26%,100%{{transform:none;opacity:0}}}}.in{{opacity:0;animation:in {T}s cubic-bezier(.2,.5,.3,1) infinite}}")
    p.rule(f"@keyframes ok{{0%,20%{{opacity:0}}24%,92%{{opacity:1}}100%{{opacity:0}}}}.ok{{animation:ok {T}s linear infinite}}")
    p.rule(f"@keyframes hit{{0%,20%{{opacity:0}}23%{{opacity:1}}38%,100%{{opacity:0}}}}.hit{{opacity:0;animation:hit {T}s linear infinite}}")
    p += halo(p, x + 22 * s, y, 120 * s, 70 * s, "green", .22)
    for lo, hi, o in ((0, .34, .14), (.34, .66, .30), (.66, 1.01, .58)):
        p += line("".join(poly([pos[q][:2], pos[w][:2]]) for q, w in links if q not in late and w not in late and lo <= near((pos[q][2] + pos[w][2]) / 2) < hi), "white", 1, o)
    for lo, hi, w, o in ((0, .34, 1.8, .5), (.34, .66, 2.3, .8), (.66, 1.01, 2.9, 1)):
        P = dots(pos[q][:2] for q in sites if q not in late and lo <= near(pos[q][2]) < hi)
        p += line(P, "green", w * 4, .07) + line(P, "green", w * 2.3, .17) + line(P, "green", w, o)
    for q, u in late.items():
        X, Y, z = pos[q]
        ends = [(w, .5 if w in late else 1) for e in links if q in e for w in e if w != q]            # two loose points share a line, half each
        own = "".join(poly([(X, Y), (X + (pos[w][0] - X) * k, Y + (pos[w][1] - Y) * k)]) for w, k in ends)
        wait = f"animation-delay:-{n((1 - u) * T)}s"
        dx, dy = -r.uniform(40 if p.small else 70, far * .5 + 70) * s, r.uniform(-60, 60) * s
        p += (f'<g class="ok" style="{wait}">{line(own, "white", 1, .16 + .34 * near(z))}<circle cx="{n(X)}" cy="{n(Y)}" r="{n(1 + .4 * near(z))}" fill="{C["green"]}"/></g>{halo(p, X, Y, 13 * max(s, .8), c="green", attrs=f"class={chr(34)}hit{chr(34)} style={chr(34)}{wait}{chr(34)}")}'
              f'<g class="in" style="--x:{n(dx)}px;--y:{n(dy)}px;{wait}">{line(f"M{n(X)} {n(Y)}l{n(dx * .13)} {n(dy * .13)}", "white", 1, .4)}<circle cx="{n(X)}" cy="{n(Y)}" r="1.3" fill="#fff"/></g>')
    dust = [(x - (70 + far * r.random() ** 1.4) * s, y + r.gauss(0, 27) * s) for _ in range(24 if p.small else 40)]
    p += line(dots(dust[::3]), "white", 1.6, .55) + line(dots(dust[1::3]), "white", 1.1, .35) + line(dots(dust[2::3]), "green", 1.7, .7)


CAR = [(.10, .22), (.03, .40), (.015, .60), (.045, .80), (.02, .915), (.20, .925), (.55, .95), (.95, 1.035), (1.38, 1.125), (1.80, 1.165), (2.20, 1.135),
       (2.62, .98), (2.98, .835), (3.25, .785), (3.55, .79), (3.85, .725), (4.14, .59), (4.36, .43), (4.45, .30), (4.42, .17)]     # metres, tail to nose
GLASS = [(1.28, .90), (1.52, 1.055), (1.84, 1.10), (2.16, 1.07), (2.52, .935), (2.84, .80)]


def cars(p, x, y, s, d):
    """A low sports car drawn with one line; the computer inside talks to every corner."""
    S = 50 * s
    gy = y + 53 * s
    at = lambda q: (x + (q[0] - 2.23) * S, gy - q[1] * S)
    ar, rear, front, ecu = .39, (.90, .335), (3.58, .33), (2.62, .60)
    arch = lambda c: [(c[0] + ar * math.cos(math.radians(a)), c[1] + ar * math.sin(math.radians(a))) for a in range(-24, 205, 38)]
    body = curve([at(q) for q in CAR]) + "L" + curve([at(q) for q in arch(front)])[1:] + "L" + curve([at(q) for q in arch(rear)])[1:] + "Z"
    top = lambda u: next((a[1] + (b[1] - a[1]) * (u - a[0]) / (b[0] - a[0]) for a, b in zip(CAR[4:], CAR[5:]) if a[0] <= u <= b[0]), 0)
    left = x - 2.75 * S
    air = fade(p, "aw", left, x + 3 * S, (0, 0), (.3, .7), (.7, .6), (1, 0))
    p.rule("@keyframes ad{to{stroke-dashoffset:-240}}.ad{animation:ad 9s linear infinite}")
    G = [(g / 2, math.exp(-g * g / 8)) for g in range(-4, 5)]
    for i in range(5):                                                                # air over the roof
        P = []
        for j in range(-11, 13):
            u = 2.2 + j * .26
            v = sum(top(u + g * (.30 + i * .16)) * e for g, e in G) / sum(e for _, e in G)
            P.append(at((u, max(v, .62 * ramp(2.4, .4, u)) * (1 - i * .10) + .13 + i * .15 + i * i * .012)))
        p.define(f'<path id="a{i}" d="{curve(P[::2] + P[-1:])}"/>')
        p += f'<use href="#a{i}" fill="none" stroke="{air}" stroke-opacity="{.42 - i * .05:.2g}"/>'
        if i % 2 == 0:
            p += f'<use href="#a{i}" class="ad" fill="none" stroke="{air}" stroke-width="1.5" stroke-linecap="round" stroke-dasharray="24 216" style="animation-duration:{8 + i}s;animation-delay:-{i * 2.3 + 1:g}s"/>'
    a, b = 236 if p.small else x - 9 * S, p.w                                          # the road is the horizon here
    p += f'<g clip-path="url(#fr)">{halo(p, x, gy, 3.6 * S, 9 * s, o=.6)}{line(f"M{n(a)} {n(gy + .6)}H{b}", fade(p, "gr", a, b, (0, 0), ((x - a) / (b - a), .9), (1, .1)))}</g>'
    p += f'<path d="{body}" fill="{C["bg"]}"/>{line(curve([at(q) for q in GLASS]) + "Z", "white", .9, .3)}'
    net = [poly([at(ecu), at((q[0], ecu[1])), at(q)]) for q in (rear, front, (4.25, .42), (.12, .74))]
    p += line("".join(net), "red", 1, .5)
    p.rule("@keyframes bus{to{stroke-dashoffset:-90}}.bus{animation:bus 4s linear infinite}")
    for i, q in enumerate(net):
        p += line(q, "red", 1.9, 1, f'class="bus" stroke-dasharray="7 83" style="animation-delay:-{i * 1.1:g}s"')
    p.rule("@keyframes wh{to{transform:rotate(360deg)}}.wh{animation:wh 8s linear infinite}")
    for c in (rear, front):
        X, Y = at(c)
        spokes = "".join(f"M{n(.07 * S * math.cos(a))} {n(.07 * S * math.sin(a))}L{n(.23 * S * math.cos(a))} {n(.23 * S * math.sin(a))}" for a in (TAU * i / 7 for i in range(7)))
        p += f'<g transform="translate({n(X)} {n(Y)})"><circle r="{n(.325 * S)}" fill="none" stroke="#fff" stroke-opacity=".7"/><circle r="{n(.235 * S)}" fill="none" stroke="#fff" stroke-opacity=".28"/><g class="wh">{line(spokes, "white", .9, .42)}</g><circle r="1.3" fill="#fff"/></g>'
    p.define(f'<path id="cb" d="{body}" pathLength="100"/>')
    p.rule("@keyframes sw{to{stroke-dashoffset:-50}}.sw{animation:sw 9s linear infinite}")
    for w, o, k in ((9, .035, ""), (4.4, .10, ""), (1.35, .86, ""), (4.4, .22, "9 41"), (1.9, 1, "9 41")):
        p += f'<use href="#cb" fill="none" stroke="#fff" stroke-width="{w}" stroke-opacity="{o}" stroke-linejoin="round" stroke-linecap="round"' + (f' class="sw" stroke-dasharray="{k}"' if k else "") + "/>"
    p += core(p, *at((4.25, .42)), 1.6, glow=8) + core(p, *at((.12, .74)), 1.4, "red", 7)
    p.rule("@keyframes co{0%,100%{opacity:.6}50%{opacity:1}}.co{animation:co 3.6s ease-in-out infinite}")
    p += f'<g class="co">{halo(p, *at(ecu), 40 * s, c="red")}</g>{core(p, *at(ecu), 2.7, "red", 5)}'


def demos(p, x, y, s, d):
    """Windows come out of the depth one after another; the cursor opens each of them."""
    N, q, step = 6, .765, 4.2
    w, h = 180 * s, 104 * s
    vx, vy = x + 30 * s, y - 9 * s
    L, U = -w / 2 - 30 * s, -h / 2 + 9 * s                                            # the front window, seen from the vanishing point
    ez = "animation-timing-function:cubic-bezier(.333,.29,.667,.62)"
    lum = [1, .55, .36, .24, .15, .08]
    kf = "".join(f"{100 * (N - 1 - k) / N:.2f}%{{transform:scale({q ** k:.4f});opacity:{lum[k]};{ez}}}" for k in range(N - 1, -1, -1))
    p.rule(f"@keyframes fly{{{kf}100%{{transform:scale({1 / q:.4f});opacity:0}}}}.fly{{animation:fly {n(N * step)}s linear infinite}}")
    a, b = 100 * (N - 1.35) / N, 100 * (N - .45) / N
    p.rule(f"@keyframes run2{{0%,{a:.1f}%{{opacity:0}}{a + 4:.1f}%,{b:.1f}%{{opacity:1}}{b + 5:.1f}%,100%{{opacity:0}}}}.r2{{opacity:0;animation:run2 {n(N * step)}s linear infinite}}")
    mx, my = L + w / 2, U + h * .58
    unit = 30 * s
    ball = f"M{n(mx - unit)} {n(my)}a{n(unit)} {n(unit)} 0 1 0 {n(2 * unit)} 0a{n(unit)} {n(unit)} 0 1 0 {n(-2 * unit)} 0" + "".join(f"M{n(mx - k * unit)} {n(my)}a{n(k * unit)} {n(unit)} 0 1 0 {n(2 * k * unit)} 0a{n(k * unit)} {n(unit)} 0 1 0 {n(-2 * k * unit)} 0" for k in (.38, .76)) + "".join(f"M{n(mx - unit * math.sqrt(1 - v * v))} {n(my + v * unit)}h{n(2 * unit * math.sqrt(1 - v * v))}" for v in (-.5, 0, .5))
    G = lambda u, v: (L + w * u, U + h * v)
    show = [curve([G(.1 + .05 * i, .60 - .26 * math.sin(i * .95) * math.exp(-((i - 8) / 4.6) ** 2)) for i in range(17)]),
            ball,
            "".join(poly([G(.12 + .054 * i, .86), G(.12 + .054 * i, .86 - .16 - .42 * abs(math.sin(i * .9 + .6)) * (.45 + i / 22))]) for i in range(15)),
            curve([G(.1 + .08 * i, .84 - .5 * (i / 10) ** 2.1) for i in range(11)]) + dots(G(.1 + .08 * i, .84 - .5 * (i / 10) ** 2.1 + (-1) ** i * .07) for i in range(1, 10)),
            "".join(poly([G(.5 + (i - 2) * .13 - j * .05, .36 + j * .2), G(.5 + (i - 1.62) * .13 - j * .05 + (.0 if j else 0), .36 + j * .2)]) for i in range(5) for j in range(3)),
            curve([G(.1 + .8 * i / 40, .60 - .22 * math.sin(i * .62) * math.sin(i / 40 * math.pi)) for i in range(41)])]
    c = 5 * s
    frame = f"M{n(L + c)} {n(U)}h{n(w - 2 * c)}a{n(c)} {n(c)} 0 0 1 {n(c)} {n(c)}v{n(h - 2 * c)}a{n(c)} {n(c)} 0 0 1 {n(-c)} {n(c)}h{n(-w + 2 * c)}a{n(c)} {n(c)} 0 0 1 {n(-c)} {n(-c)}v{n(2 * c - h)}a{n(c)} {n(c)} 0 0 1 {n(c)} {n(-c)}M{n(L)} {n(U + 16 * s)}h{n(w)}M{n(L + 11 * s)} {n(U + 8 * s)}h{n(46 * s)}"
    p.define(f'<path id="wn" d="{frame}"/>')
    p += f'<g transform="translate({n(vx)} {n(vy)})" fill="none" stroke="#fff" stroke-linecap="round" stroke-linejoin="round">'
    for k in range(N - 1, -1, -1):
        wait = f"animation-delay:{n(-(N - 1 - k) * step)}s"
        p += (f'<g class="fly" transform="scale({q ** k:.4f})" opacity="{lum[k]}" style="{wait}"><use href="#wn" stroke-width="4" stroke-opacity=".12" {NS}/><use href="#wn" stroke-width="1.1" {NS}/>'
              f'<path class="r2" d="{show[k]}" stroke-width="1.3" style="{wait}{";opacity:1" if k == 0 else ""}"/></g>')
    p += "</g>"
    X, Y = vx + L + w * .70, vy + U + h * .66
    p.rule(f"@keyframes ck{{0%,58%{{transform:scale(.15);opacity:0}}60%{{opacity:.95}}84%,100%{{transform:scale(1);opacity:0}}}}.ck{{opacity:0;animation:ck {step}s ease-out infinite}}")
    p.rule(f"@keyframes cu{{0%,100%{{transform:translate({n(16 * s)}px,{n(12 * s)}px)}}46%,66%{{transform:none}}}}.cu{{animation:cu {step}s ease-in-out infinite}}")
    p += f'<g transform="translate({n(X)} {n(Y)})"><circle class="ck" r="{n(21 * s)}" fill="none" stroke="{C["green"]}" stroke-width="1.5"/><g class="cu">{halo(p, 0, 0, 34 * s)}<path d="M0 0V15.5L4.1 12L6.9 18.2L9.4 17.1L6.7 11.1H12Z" fill="#fff" stroke="{C["bg"]}" stroke-width="1.4" stroke-linejoin="round"/></g></g>'


def skills(p, x, y, s, d):
    """A globe of points turning slowly: red for what I take apart, green for what I build."""
    R, tilt, r, rows = 57 * s, math.radians(24), p.rnd, 17
    st, ct = math.sin(tilt), math.cos(tilt)
    p.define('<clipPath id="fh"><rect x="-99" width="198" height="99"/></clipPath><clipPath id="bh"><rect x="-99" y="-99" width="198" height="99"/></clipPath>')
    p.rule("@keyframes sp{to{transform:rotate(360deg)}}.sp{animation:sp 54s linear infinite}")
    p += halo(p, x + R * .34, y - R * .34, R * 1.75, o=.9) + f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(R)}" fill="{C["bg"]}" fill-opacity=".9"/>'
    limb = fade(p, "lb", x - R, x + R, (0, .16), (.6, .3), (.93, 1), (1, .8))
    ring = f"M{n(x - R)} {n(y)}a{n(R)} {n(R)} 0 1 1 {n(2 * R)} 0a{n(R)} {n(R)} 0 1 1 {n(-2 * R)} 0"
    p += line(ring, limb, 1) + line(ring, limb, 3.6, .14)
    back, front = "", ""
    for i in range(rows):
        lat = math.asin(-1 + 2 * (i + .5) / rows)
        q, k, off = R * math.cos(lat), max(4, round(19 * math.cos(lat))), r.random() * TAU
        P = [(off + TAU * (j + r.uniform(-.38, .38)) / k, r.random()) for j in range(k)]
        body = ""
        for lo, hi, c, w in ((.34, 1, "white", 1.6), (.13, .34, "green", 2.2), (0, .13, "red", 2.2)):
            S = [(q * math.cos(a), q * math.sin(a)) for a, t in P if lo <= t < hi]
            body += line(dots(S), c, w, 1, NS) if S else ""
        p.define(f'<g id="q{i}">{body}</g>')
        pos = f'<g transform="translate({n(x)} {n(y - R * math.sin(lat) * ct)})scale(1 {st:.3f})" clip-path="url(#'
        back += f'{pos}bh)"><use href="#q{i}" class="sp" opacity=".3"/></g>'
        front += f'{pos}fh)"><use href="#q{i}" class="sp"/></g>'
    p += back + front
    a, b = 92 * s, 20 * s
    way = lambda k: f"M{n(-a)} 0A{n(a)} {n(b)} 0 0 {k} {n(a)} 0"
    p.rule("@keyframes sh{0%,100%{opacity:1}}.sh{animation:sh 9s infinite}")
    p += (f'<g transform="translate({n(x)} {n(y)})rotate(-17)">{line(way(1), "white", .8, .14)}{line(way(0), "white", .9, .5)}'
          f'<g class="sh" opacity="0">{core(p, 0, 0, 1.7, glow=7)}<animateMotion dur="21s" repeatCount="indefinite" path="{way(0)}A{n(a)} {n(b)} 0 0 0 {n(-a)} 0"/></g></g>')


def measured(p, x, y, s, d):
    """A vernier: the lower scale creeps, the light sits where both scales agree."""
    R, T, amp = 470 * s, 18, 14
    cy = y + 12 * s + R
    pt = lambda a, r: (x + r * math.sin(a), cy - r * math.cos(a))
    u = math.radians(.86 / max(s, .8))
    N = int(math.asin(min(.9, 190 * s / R)) / u)
    base = fade(p, "sc", x - 190 * s, x + 190 * s, (0, 0), (.4, .5), (.75, .6), (1, .4))
    deg = lambda k: f"{amp * k * math.degrees(u):.3f} {n(x)} {n(cy)}"
    an = lambda k, what="transform": (f'<animateTransform attributeName="{what}" type="rotate" dur="{T}s" repeatCount="indefinite" calcMode="spline" keyTimes="0;.5;1" '
                                      f'keySplines=".45 0 .55 1;.45 0 .55 1" values="{deg(-k)};{deg(k)};{deg(-k)}"/>')
    X, Y = pt(0, R)
    long = lambda i: 27 if i % 10 == 0 else 18 if i % 5 == 0 else 10.5
    p.define('<path id="va" d="' + "".join(poly([pt(i * u, R + 3 * s), pt(i * u, R + (3 + long(i)) * s)]) for i in range(-N, N + 1)) + '"/>')
    p.define('<path id="vb" d="' + "".join(poly([pt(i * u * .9, R - 3 * s), pt(i * u * .9, R - (3 + long(i) * .8) * s)]) for i in range(-N - 2, N + 3)) + '"/>')
    S = [(0, 1), (.3, .9), (.62, .3), (1, 0)]
    g1, g2 = spot(p, "v1", X, Y, 74 * s, *S, extra=an(1, "gradientTransform")), spot(p, "v2", X, Y, 74 * s, *S, extra=an(.9, "gradientTransform"))
    a, b = pt(-N * u, R), pt(N * u, R)
    arc = f"M{n(a[0])} {n(a[1])}A{n(R)} {n(R)} 0 0 1 {n(b[0])} {n(b[1])}"
    p += f'<g clip-path="url(#fr)" fill="none" stroke-linecap="round">{line(arc, base, 1, .8)}{line(arc, g1, 1.4)}<use href="#va" stroke="{base}" stroke-opacity=".6"/><use href="#va" stroke="{g1}" stroke-width="1.5"/>'
    p += f'<g>{an(.1)}<use href="#vb" stroke="{base}" stroke-opacity=".6"/><use href="#vb" stroke="{g2}" stroke-width="1.5"/></g>'
    p += f'<g>{an(1)}{halo(p, X, Y, 56 * s, c="green")}{halo(p, X, Y, 1.5, 62 * s, "green")}{halo(p, X, Y, 1.1, 40 * s)}{core(p, X, Y, 2.6, "green", 4)}</g></g>'


def stack(p, x, y, s, d):
    """A tree of light; every fibre ends in one of the languages."""
    r, k, groups = p.rnd, max(12, min(30, len(d["languages"]))), 5
    x0, x1, x2, x3 = x - 196 * s, x - 92 * s, x + 14 * s, x + 108 * s
    p.rule("@keyframes tp{0%,100%{opacity:.35}50%{opacity:1}}.tp{animation:tp 6s ease-in-out infinite}")
    st = fade(p, "tr", x0, x3, (0, 0), ((x1 - x0) / (x3 - x0), 1), (.75, .8), (1, .55))
    fibres, tips = [], []
    mid = lambda g: (x2 + (12 - 10 * abs(g - (groups - 1) / 2)) * s, y + (g - (groups - 1) / 2) * 25 * s)
    j = lambda q: r.uniform(-q, q) * s
    for i in range(k):
        g = i * groups // k
        ly = y + (i - (k - 1) / 2) * 124 * s / k
        lx = x3 + (r.uniform(-15, 15) - 26 * abs((i + .5) / k * 2 - 1) ** 2) * s
        (gx, gy), hy = mid(g), y + j(1.3)
        gy += j(1.5)
        fibres.append(f"M{n(x0)} {n(y + j(11))}C{n(x0 + 50 * s)} {n(y + j(7))} {n(x1 - 34 * s)} {n(hy)} {n(x1)} {n(hy)}S{n(gx - 48 * s)} {n(gy)} {n(gx)} {n(gy)}S{n(lx - 44 * s)} {n(ly)} {n(lx)} {n(ly)}")
        tips.append((lx, ly))
    p.define(f'<path id="fb" d="{"".join(fibres)}"/>')
    p += halo(p, x1, y, 64 * s, 54 * s)
    p += f'<g fill="none" stroke="{st}"><use href="#fb" stroke-width="6" stroke-opacity=".035"/><use href="#fb" stroke-width="2.6" stroke-opacity=".10"/></g>' + "".join(line(q, st, .9, .40) for q in fibres)
    for g in range(groups):
        p += halo(p, *mid(g), 21 * s, o=.75)
    p += core(p, x1, y, 2.6) + halo(p, x1, y, 90 * s, 1.8) + halo(p, x1, y, 1.6, 44 * s, o=.8)
    p += line(dots(tips), "white", 2.4, .85) + line(dots(tips), "white", 6, .13)
    for a, b in tips[::2]:
        p += halo(p, a, b, 11 * max(s, .8), attrs=f'class="tp" style="animation-delay:-{n(r.uniform(0, 6))}s"')
    p.rule("@keyframes sap{from{stroke-dashoffset:18}to{stroke-dashoffset:-400}}.sap{animation:sap 7s linear infinite}")
    for i in range(7):
        p += line(fibres[(i * 11 + 2) % k], "white", 1.9, .95, f'class="sap" stroke-dasharray="{n(15 * s)} 900" stroke-dashoffset="18" style="animation-duration:{n(6 + i * .6)}s;animation-delay:-{n(i * 1.7)}s"')


def special(p, x, y, s, d):
    """Rings that sink into a well, and a light that goes down with them."""
    q, k, T, tilt = .80, 12, 6, .25
    R0, top = 132 * s, y - 28 * s
    deep = lambda r: top + 104 * s * (1 - (r / R0) ** .5) / (1 - q ** (k * .5))
    R = [R0 * q ** i for i in range(k + 1)]
    walls = {True: "", False: ""}
    for a in ((j + .5) * TAU / 28 for j in range(28)):
        walls[math.sin(a) < 0] += curve([(x + r * math.cos(a), deep(r) + r * math.sin(a) * tilt) for r in R[::3] + [R[-1]]])
    st = fade(p, "wm", top - R0 * tilt, y + 78 * s, (0, .55), (.4, .28), (1, .10), up=True)
    p += halo(p, x, deep(R[-1]), 70 * s, 44 * s, o=.8)
    p += line(walls[True], st, .8, .8) + line(walls[False], st, .8, .3)
    side = fade(p, "sd", 226 if p.small else x - 1.9 * R0, x + 2 * R0, (0, 0), (.45, 1), (1, .3))
    for g, o in ((1.86, .16), (1.5, .24), (1.22, .34))[p.small:]:                                # the flat space round the well
        p += f'<ellipse cx="{n(x)}" cy="{n(top - 1.5 * g * s)}" rx="{n(R0 * g)}" ry="{n(R0 * g * tilt)}" fill="none" stroke="{side}" stroke-opacity="{o}" clip-path="url(#fr)"/>'
    p.rule(f"@keyframes sk{{to{{transform:translateY(var(--y)) scale({q})}}}}.sk{{animation:sk {T}s cubic-bezier(.333,.37,.667,.7) infinite}}")
    for i in range(k):
        r, o = R[i], .85 * (1 - i / k) ** 1.1 + .10
        p += f'<g transform="translate({n(x)} {n(deep(r))})"><ellipse{"" if i == 0 else " class=" + chr(34) + "sk" + chr(34)} rx="{n(r)}" ry="{n(r * tilt)}" fill="none" stroke="#fff" stroke-opacity="{o:.2f}" stroke-width="{1.3 if i == 0 else 1}" {NS} style="--y:{n(deep(R[i + 1]) - deep(r))}px"/></g>'
        if i == 0:                                                                    # one ring always leaves the rim
            p += f'<g transform="translate({n(x)} {n(deep(r))})"><ellipse class="sk" rx="{n(r)}" ry="{n(r * tilt)}" fill="none" stroke="#fff" stroke-opacity=".85" {NS} style="--y:{n(deep(R[1]) - deep(r))}px"/></g>'
    W = [(R0 * (1 - u) ** 1.2, -2.2 + TAU * 2.7 * u ** .9) for u in (i / 30 for i in range(29))]
    way = curve([(x + r * math.cos(t), deep(max(r, R[-1])) + r * math.sin(t) * tilt) for r, t in W])
    p += f'<g opacity="0">{halo(p, 0, 0, 30 * s)}{core(p, 0, 0, 2.3)}<animateMotion dur="13s" repeatCount="indefinite" path="{way}"/>{shows(13, .05, .84, .97)}</g>'


STARS = [(-196, 22), (-152, -20), (-104, 14), (-66, -34), (-34, 24), (4, -10), (34, -46), (64, 10), (100, -28), (126, 24), (50, 44), (-18, 52)]
LINKS = [(0, 1), (1, 2), (2, 3), (3, 5), (2, 4), (4, 5), (5, 6), (6, 8), (5, 7), (7, 8), (8, 9), (7, 10), (10, 11), (11, 4), (9, 10)]


def projects(p, x, y, s, d):
    """A constellation of working things: the green ones run, light goes between them."""
    r = p.rnd
    at = lambda i: (x + STARS[i][0] * s, y + STARS[i][1] * s)
    st = fade(p, "cn", x - 196 * s, x + 126 * s, (0, .05), (.4, .5), (1, .7))
    p.rule("@keyframes pn{from{transform:translate(-4px,1.5px)}to{transform:translate(4px,-1.5px)}}.pn{animation:pn 12s ease-in-out infinite alternate}")
    small = [(x + r.uniform(-190, 134) * s, y + r.gauss(0, 30) * s) for _ in range(64)]
    p += f'<g class="pn" style="animation-direction:alternate-reverse">{line(dots(small[::2]), "white", 1.1, .34)}{line(dots(small[1::3]), "white", 1.6, .55)}</g><g class="pn">'
    segs = [poly([at(a), at(b)]) for a, b in LINKS]
    p += line("".join(segs), st, 1) + line("".join(segs), st, 3.4, .10)
    p.rule("@keyframes hop{0%{stroke-dashoffset:14}55%,100%{stroke-dashoffset:-90}}.hop{animation:hop 5s ease-in-out infinite}")
    for i, w in enumerate((1, 3, 6, 8, 9, 11, 13)):
        p += line(segs[w], "white", 1.7, .95, f'class="hop" stroke-dasharray="11 300" stroke-dashoffset="14" style="animation-duration:{n(4.4 + i * .5)}s;animation-delay:-{n(i * 1.6)}s"')
    p.rule("@keyframes tp{0%,100%{opacity:.4}50%{opacity:1}}.tp{animation:tp 5s ease-in-out infinite}")
    for i in range(len(STARS)):
        X, Y = at(i)
        g = i in (3, 5, 8, 10)
        o = ramp(-240, -80, STARS[i][0]) * .85 + .15
        if g:
            p += halo(p, X, Y, (30 if i in (5, 8) else 22) * s, c="green", attrs=f'class="tp" style="animation-delay:-{n(i * 1.3)}s"') + core(p, X, Y, 2.6 if i in (5, 8) else 2.2, "green", 4)
        else:
            p += f'<g opacity="{o:.2g}">{core(p, X, Y, 1.9 if i % 2 else 1.6, glow=8)}</g>'
    p += "</g>"


def archive(p, x, y, s, d):
    """An endless plain of points under a horizon; the light finds one of them."""
    top, near, gap, T = y - 34 * s, 100 * s, 37 * s, 10
    rows = [1.02 * 1.19 ** i for i in range(16)]
    x0, x1 = 206 if p.small else x - 215, p.w
    p.rule(f"@keyframes fd{{to{{transform:translateX(var(--x))}}}}.fd{{animation:fd {T}s linear infinite}}")
    p.define(f'<linearGradient id="fm" gradientUnits="userSpaceOnUse" x1="{n(x0)}" y1="0" x2="{n(x)}" y2="0"><stop offset="0" stop-color="#000"/><stop offset="1" stop-color="#fff"/></linearGradient><mask id="fk"><rect width="{p.w}" height="{p.h}" fill="url(#fm)"/></mask>')
    hz = fade(p, "hz", x0, x1, (0, 0), ((x + 30 * s - x0) / (x1 - x0), 1), (1, .3))
    p += f'<g clip-path="url(#fr)">{halo(p, x + 30 * s, top, 190 * s, 20 * s, o=.8)}{line(f"M{n(x0)} {n(top)}H{x1}", hz, 1, .85)}<g mask="url(#fk)">'
    for i, z in reversed(list(enumerate(rows))):
        Y, g = top + near / z, gap / z
        P = [(x + j * g, Y) for j in range(int((x0 - x) / g) - 1, int((x1 - x) / g) + 3)]
        if Y < p.h + 2:
            p += f'<g class="fd" style="--x:{n(-g)}px">{line(dots(P), "white", max(.7, 3.0 / z ** .66), min(1, .16 + .95 / z))}</g>'
    p += "</g>"
    p.rule(f"@keyframes fl{{0%{{opacity:0}}5%,48%{{opacity:1}}53%,100%{{opacity:0}}}}.fl{{animation:fl {4 * T}s linear infinite}}")
    for i, col, wait in ((3, 2, -2 * T), (6, 0, 0)):
        Y, g = top + near / rows[i], gap / rows[i]
        X, k = x + col * g, 1.2 / rows[i] ** .5
        p += f'<g class="fd" style="--x:{n(-4 * g)}px;animation-duration:{4 * T}s;animation-delay:{wait}s"><g class="fl" style="animation-delay:{wait}s"{"" if wait else " opacity=" + chr(34) + "0" + chr(34)}>{halo(p, X, Y, 52 * k * s, 26 * k * s, "green")}{halo(p, X, Y, 1.6, 70 * k * s, "green")}{core(p, X, Y, 3 * k * max(s, .85), "green", 4)}</g></g>'
    p += "</g>"


def year(p, x, y, s, d):
    """The last 365 days as a galaxy: a day is a place on the spiral, its stars are the contributions."""
    days = [v for _, v in sorted(d["days"].items())[-365:]]
    r, N, turns, R = p.rnd, len(days), 3.6, 134 * s
    arm, P, last = [], [[], [], []], None
    stars = [min(7, round(v ** .62)) if v else 0 for v in days]
    thin = min(1, 800 / max(sum(stars), 1))                                           # a busy year must not make a heavy file
    for i, v in enumerate(days):
        u = ((i + 9) / (N + 8)) ** .60
        a = TAU * turns * u + .5
        arm.append((R * u * math.cos(a), R * u * math.sin(a)))
        for j in range(max(1, round(stars[i] * thin)) if v else 0):
            q, b = R * u + (r.gauss(0, 3.4 * s) if j else 0), a + (r.gauss(0, 3.0) / max(R * u, 12) if j else 0)
            P[0 if j > 2 else 1 if j or v < 6 else 2].append((q * math.cos(b), q * math.sin(b)))
        last = arm[-1]
    p.rule("@keyframes ga{to{transform:rotate(-360deg)}}.ga{animation:ga 120s linear infinite}")
    place = f'transform="translate({n(x)} {n(y)})rotate(-13)scale(1 .42)"'
    p += halo(p, x, y, 128 * s, 54 * s, o=.45, attrs=f'transform="rotate(-13 {n(x)} {n(y)})"') + halo(p, x, y, 40 * s, 24 * s, attrs=f'transform="rotate(-13 {n(x)} {n(y)})"')
    p += f'<g {place}><g class="ga">{line(curve(arm[::7]), "white", .8, .16, NS)}{line(dots(arm[::2]), "white", .9, .34, NS)}'
    g = .8 if p.small else 1                                                          # these widths do not shrink with the picture
    p.define(f'<path id="big" d="{dots(P[2])}" {NS}/>')
    p += line(dots(P[0]), "white", 1.1 * g, .62, NS) + line(dots(P[1]), "white", 1.5 * g, .85, NS)
    for w, o in ((8, .045), (6, .055), (4.2, .10), (2.3, 1)):
        p += f'<use href="#big" stroke="#fff" stroke-width="{n(w * g)}" stroke-opacity="{o}" stroke-linecap="round"/>'
    p.rule("@keyframes ag{to{transform:rotate(360deg)}}.ag{animation:ag 120s linear infinite}")
    p += f'<g transform="translate({n(last[0])} {n(last[1])})"><g class="ag"><g transform="scale(1 {1 / .42:.3f})">{core(p, 0, 0, 2.7, "green", 8)}</g></g></g></g></g>{core(p, x, y, 1.6, glow=7)}'


def live(p, x, y, s, d):
    """The horizon itself is the signal: flat under the title, then the last weeks of work as a pulse."""
    v = [q for _, q in sorted(d["days"].items())[-34:]]
    top, base, T = max(max(v), 1), 121 if p.small else 131, 9
    x0, x1 = x - 78 * s, x + 88 * s
    a, W = (0 if p.small else 260), p.w
    P = [(a, base), (x0 - 12 * s, base)] + [(x0 + (x1 - x0) * i / (len(v) - 1), base - 92 * s * (q / top) ** .75) for i, q in enumerate(v)]
    P += [(x1 + 6 * s, base), (W, base)] if x1 + 6 * s < W else []
    q = poly(P)
    m = (x - a) / (W - a)
    st = fade(p, "pl", a, W, (0, 0), (m * .6, .25), (m, .9), (1, .6))
    p.define(f'<path id="pu" d="{q}" pathLength="100"/>')
    body = spot(p, "pb", x, base, 100 * s, (0, .20), (1, 0))
    p += f'<g clip-path="url(#fr)" fill="none" stroke-linejoin="round" stroke-linecap="round">{halo(p, x, base, 150 * s, 13 * s, o=.8)}<path d="{q}V{p.h}H{a}Z" fill="{body}" stroke="none"/>'
    p += f'<use href="#pu" stroke="{st}" stroke-width="4" stroke-opacity=".12"/><use href="#pu" stroke="{st}" stroke-width="1.2" stroke-opacity=".75"/>'
    for L, w, o in ((24, 1.3, .14), (20, 1.4, .17), (16, 1.5, .2), (12.5, 1.6, .26), (9.5, 1.7, .33), (6.5, 1.9, .5), (3.5, 2, 1), (6.5, 4, .10), (3.5, 6.5, .10)):
        p += (f'<use href="#pu" stroke="#fff" stroke-width="{w}" stroke-opacity="{o}" stroke-dasharray="{L} 200" stroke-dashoffset="{L + 1}">'
              f'<animate attributeName="stroke-dashoffset" dur="{T}s" repeatCount="indefinite" from="{L}" to="{L - 100}"/></use>')
    p += f'</g><g opacity="0">{halo(p, 0, 0, 24 * max(s, .8), c="green")}{core(p, 0, 0, 2.6, "green", 3)}<animateMotion dur="{T}s" repeatCount="indefinite" path="{q}"/>{shows(T, .06, .95, .999)}</g>'


CH = [  # key, eyebrow, title (| breaks it on the phone), accent, picture, its place wide, its place narrow, height of the horizon
    ("about", "who", "One engineer.| Every layer.", None, about, (750, 76, 1), (356, 66, .74), 0),
    ("break", "reverse engineering, security", "I break| it open.", "red", breaking, (770, 70, 1), (372, 78, .74), 134),
    ("build", "development", "I build| it better.", "green", building, (752, 68, 1), (360, 62, .88), 136),
    ("cars", "automotive", "Under| the hood.", None, cars, (758, 74, 1), (354, 76, .66), 0),
    ("demos", "open in the browser", "Try them| live.", None, demos, (744, 72, 1), (352, 66, .74), 140),
    ("skills", "skills", "I do all| of it.", None, skills, (762, 68, 1), (350, 61, .88), 140),
    ("measured", "measured, not promised", "Speed on| the clock.", None, measured, (720, 74, 1), (344, 66, .66), 0),
    ("stack", "tech stack", "The whole| toolbox.", None, stack, (742, 69, .94), (346, 60, .70), 141),
    ("special", "specializations", "Where I| go deep.", None, special, (738, 68, 1), (336, 60, .72), 0),
    ("projects", "selected work", "Built and| running.", None, projects, (740, 66, 1), (350, 60, .62), 138),
    ("all", "the archive", "More| on GitHub.", None, archive, (726, 72, 1), (346, 66, .82), 0),
    ("year", "activity", "A year| of work.", None, year, (740, 68, 1), (330, 61, .80), 139),
    ("live", "telemetry", "Numbers that| update themselves.", None, live, (788, 74, 1), (374, 66, .72), 0),
]

FILM = {"break", "build", "skills", "projects"}     # a film follows right below: no frame, square corners, one black scene


def draw(d):
    out = []
    for small in (False, True):
        W, H = (440, 130) if small else (880, 150)
        for i, (key, eyebrow, title, mark, motif, wide, narrow, ground) in enumerate(CH, 1):
            p = Panel(f"t-{key}" + "-s" * small, W, H, title.replace("|", ""))
            p.space(stars=.8, frame=False, rx=0 if key in FILM else 12)
            lines = [q.strip() for q in title.split("|")] if small else [title.replace("|", "")]
            tx, size, room = (24, 36, 262) if small else (36, 48, 632)
            size = min([size] + [size * room / width(q, size, "u", -18) for q in lines])
            lead = size * 1.06
            ty = (H + 10) / 2 + size * .36 - lead * (len(lines) - 1) / 2 + (6 if small else 9)
            ey, cs = ty - size * .71 - (16 if small else 21), 14 if small else 11
            clear(p, 0, ey - 16, tx + max(width(q, size, "u", -18) for q in lines) + 24, H)
            x, y, s = narrow if small else wide
            if ground:
                horizon(p, x, ground - 20 * small)
            motif(p, x, y, s, d)
            if mark:
                p += core(p, tx + 3, ey - 4, 2.4, mark, 5)
            ex = tx + (15 if mark else 0)
            p.caps(ex, ey, f"{i:02}", cs, "ink2")
            p.caps(ex + width("00 ", cs, "m", 90) + cs * .09, ey, f"/ {eyebrow}", cs, "ink3")
            for q in lines:
                p.text(tx - size * .05, ty, q, size, "ink", "u", track=-18)
                ty += lead
            if key not in FILM:
                rim(p)
            out.append(p.save())
    return out
