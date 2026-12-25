# © Cyber_Lord. All rights reserved, see LICENSE. https://github.com/vladimir120307-droid
"""Languages as a planetary system: a small sun, thin orbits, every planet lit from the sun's side.

Two named planets share a lane and stay opposite each other. Neighboring lanes are in resonance
(4:3 or 3:2), so they meet only in front of the sun and behind it, where there is room for the names.
"""
import math
import re

from .kit import C, MARK, Panel, n, width

LOOP = 360                              # seconds until all named planets are back where they started
STEPS = 36                              # samples of one turn
DOT = r"M([-\d.]+) ([-\d.]+)h0"           # one star of the kit
WIDE = dict(at=(302, 304), tilt=37, dist=640, roll=-13, lanes=(76, 112, 150, 192, 230, 264), turns=(12, 8, 6, 4, 3, 2), order=(3, 2, 3, 2, 4, 1, 4, 1, 5, 0, 5, 0),
            phase=(86, 314, 163, 127, 19, 96), size=13.5, label=12.5, out=430, haze=(60, 520, 500))
SMALL = dict(at=(190, 306), tilt=44, dist=640, roll=-13, lanes=(60, 98, 135, 170), turns=(12, 9, 6, 4), order=(2, 2, 3, 1, 1, 3, 0, 0),
             phase=(320, 215, 350, 200), size=10.5, label=14, out=280, haze=(0, 256, 256))


class Sky:
    """The plane of the orbits, as a camera above it sees it."""
    def __init__(self, at, tilt, dist, roll, **_):
        self.x, self.y, self.d, self.deg = *at, dist, roll
        self.s, self.c = math.sin(math.radians(tilt)), math.cos(math.radians(tilt))
        self.cr, self.sr = math.cos(math.radians(roll)), math.sin(math.radians(roll))

    def screen(self, u, v):
        return self.x + u * self.cr - v * self.sr, self.y + u * self.sr + v * self.cr

    def at(self, r, a):
        """Screen position of a planet and its scale: over 1 in front, under 1 behind."""
        z = self.d / (self.d + r * math.sin(a) * self.c)
        return *self.screen(r * math.cos(a) * z, -r * math.sin(a) * self.s * z), z

    def ellipse(self, r):
        """A circle in perspective is an ellipse again, only its center moves towards the camera."""
        q = self.d ** 2 - (r * self.c) ** 2
        return self.screen(0, r * r * self.s * self.c * self.d / q), r * self.d / math.sqrt(q), r * self.s * self.d ** 2 / q

    def ring(self, r, a, zero=False):
        """The orbit as a path that starts at the planet, or at 0 0 for a planet that is already in place."""
        (cx, cy), rx, ry = self.ellipse(r)
        x, y, _ = self.at(r, a)
        half = f"{n(rx)} {n(ry)} {self.deg} 0 0"
        dx, dy = 2 * (cx - x), 2 * (cy - y)
        return f"M{'0 0' if zero else n(x) + ' ' + n(y)}a{half} {n(dx)} {n(dy)}a{half} {n(-dx)} {n(-dy)}"

    def travel(self, r, a):
        """Share of the ring covered at each sample: a steady turn is not a steady pace in perspective."""
        k = 8
        pts = [self.at(r, a + math.tau * i / STEPS / k)[:2] for i in range(STEPS * k + 1)]
        run = [0]
        for q, w in zip(pts, pts[1:]):
            run.append(run[-1] + math.dist(q, w))
        return [run[i * k] / run[-1] for i in range(STEPS + 1)]

    def night(self, a):
        """Where the dark side sits on the disc, in radii from its center."""
        x, y, behind = math.cos(a), -math.sin(a) * self.s, math.sin(a)      # x, y point away from the sun
        q = (.95 + (.75 if behind > 0 else .5) * behind) / math.hypot(x, y)
        return (x * self.cr - y * self.sr) * q, (x * self.sr + y * self.cr) * q


def amount(b):
    return f"{b / 1e9:.1f} GB" if b >= 999.5e6 else f"{b / 1e6:.1f} MB" if b >= 999500 else f"{b / 1e3:.0f} KB" if b >= 1000 else f"{b} B"


def power(b):
    """0 to 1 on a log scale from 300 bytes to 25 MB, bent a little so that the big ones stand out."""
    return max(0, math.log(max(b, 300) / 300) / math.log(25e6 / 300)) ** 2


def seats(names, size, order):
    """name: (lane, side). `order` holds the lanes from the longest name to the shortest."""
    longest = sorted(names, key=lambda q: (-width(q, size), q))
    return {q: (k, order[:i].count(k)) for i, (q, k) in enumerate(zip(longest, order))}


def hush(p, *boxes, calm=()):
    """Take the stars out from behind the text; in the calm boxes only the bright ones go."""
    def keep(boxes):
        return lambda m: "" if any(a <= float(m[1]) <= c and b <= float(m[2]) <= d for a, b, c, d in boxes) else m[0]
    for i, q in enumerate(p.out):
        far, cut, near = re.sub(r'<circle class="tw" cx="([-\d.]+)" cy="([-\d.]+)"[^>]*/>', keep((*boxes, *calm)), q).partition('" stroke-width=".8"')
        p.out[i] = re.sub(DOT, keep(boxes), far) + cut + re.sub(DOT, keep((*boxes, *calm)), near)


def fall(name, *stops, more=""):
    """A radial gradient of light: pairs of offset and opacity."""
    return f'<radialGradient id="{name}"{more}>' + "".join(f'<stop offset="{q}" stop-color="{"#fff" if o > .6 else "#dbe6ff"}" stop-opacity="{o}"/>' for q, o in stops) + "</radialGradient>"


def sun(p, x, y, k=1):
    """A white point, a corona of fine rays that turn against each other, two long needles of light."""
    r = p.rnd
    p.define(fall("s1", (0, .6), (.05, .4), (.1, .2), (.19, .085), (.32, .033), (.55, .009), (1, 0)) + fall("s2", (0, 1), (.24, .95), (.36, .4), (.6, .1), (1, 0))
             + fall("s3", (.1, .7), (.35, .22), (1, 0), more=' gradientUnits="userSpaceOnUse" cx="0" cy="0" r="74"') + fall("s4", (0, 1), (.1, .7), (.35, .22), (1, 0)))
    p.rule("@keyframes br{0%,100%{opacity:.55}50%{opacity:1}}.br{animation:br 8s ease-in-out infinite}@keyframes sp{to{transform:rotate(360deg)}}.sp{animation:sp 160s linear infinite}.sq{animation-duration:230s;animation-direction:reverse}")
    p += f'<g transform="translate({n(x)} {n(y)})scale({k})"><circle r="230" fill="url(#s1)"/>'
    for cls in ("sp", "sp sq"):
        rays = ""
        for i in range(44):
            a, q = math.tau * (i + r.uniform(-.45, .45)) / 44, 20 + 54 * r.random() ** 3
            rays += f"M{n(6 * math.cos(a))} {n(6 * math.sin(a))}L{n(q * math.cos(a))} {n(q * math.sin(a))}"
        p += f'<path class="{cls}" d="{rays}" stroke="url(#s3)" stroke-width=".6" fill="none"/>'
    p += ('<g class="br"><path d="M-250 0L0-.9L250 0L0 .9Z" fill="url(#s4)"/><path d="M0-165L.7 0L0 165L-.7 0Z" fill="url(#s4)"/><circle r="44" fill="url(#s2)" fill-opacity=".4"/></g>'
          '<circle r="21" fill="url(#s2)"/><circle r="6" fill="#fff"/></g>')


def draw(d):
    langs = d["languages"]
    title = f"{len(langs)} languages in orbit."
    sub = "Every planet is a language. Its size is the amount of code in all my repositories, on a log scale."
    everything = sum(b for _, b in langs)
    share = lambda b: f"{100 * b / everything:.{0 if b > everything / 10 else 1 if b > everything / 1000 else 2}f}%"
    desc = "; ".join(f"{a}: {amount(b)}, {share(b)}" for a, b in langs)
    out = []
    for small in (False, True):
        W, H = (440, 760) if small else (880, 600)
        cfg = SMALL if small else WIDE
        fs, lanes, sky = cfg["label"], cfg["lanes"], Sky(**cfg)
        rx, ly, step, rows = (W - 24, 528, 25.5, langs[:9]) if small else (W - 36, 166, 32, langs[:12])    # the list
        code = min(rx - 38 - max(width(share(q[1]), fs) for q in rows), rx - (66 if small else 58))
        wide = max(width(amount(q[1]), fs) for q in rows) + 14
        lx = 24 if small else max(638, min(664, code - wide - max(width(q[0], fs) for q in rows)))
        p = Panel("orbits-s" if small else "orbits", W, H, title, desc)
        p.space(stars=.9, clouds=False)
        hush(p, (0, 20, 440 if small else 400, 132), (lx - 8, ly - step - 12, rx + 8, ly + step * len(rows)), calm=[(0, 132, W if small else lx - 8, ly - step if small else H)])

        # the plane: a pool of light, lines brighter in front than behind, faint lines that fade before the text
        (cx, cy), ex, ey = sky.ellipse(lanes[-1])
        (x1, y1), (x2, y2) = sky.at(lanes[-1], math.pi / 2)[:2], sky.at(lanes[-1], -math.pi / 2)[:2]
        ends = f'gradientUnits="userSpaceOnUse" x1="{n(x1)}" y1="{n(y1)}" x2="{n(x2)}" y2="{n(y2)}"'
        for name, *stops in (("o1", (0, .13), (.4, .2), (1, .42)), ("o2", (0, .07), (1, .2)), ("o4", (0, .4), (.5, 1))):
            p.define(f'<linearGradient id="{name}" {ends}>' + "".join(f'<stop offset="{q}" stop-color="#fff" stop-opacity="{o}"/>' for q, o in stops) + "</linearGradient>")
        hx, hy, hr = cfg["haze"]
        p.define(fall("pl", (0, .12), (.25, .05), (.6, .012), (1, 0)) + "".join(fall(q, *w, more=f' gradientUnits="userSpaceOnUse" cx="{hx}" cy="{hy}" r="{hr}"') for q, *w in (("o3", (0, .34), (.45, .2), (1, 0)), ("o5", (0, 1), (.6, .9), (1, 0)))))
        p += f'<ellipse cx="{n(cx)}" cy="{n(cy)}" rx="{n(ex)}" ry="{n(ey)}" transform="rotate({sky.deg} {n(cx)} {n(cy)})" fill="url(#pl)"/>'

        # small languages: specks on faint orbits between the lanes and outside
        big, rest = langs[:len(lanes) * 2], langs[len(lanes) * 2:]
        free = [r for r in range(34, cfg["out"], 7) if all(abs(r - q) > 11 for q in lanes)]
        rings, specks = "", ["", "", ""]
        for i, (name, b) in enumerate(rest):
            r, wd = free[int((i + .5) * len(free) / len(rest))], 1.6 + 6 * power(b)
            far = r > lanes[-1]
            path = f'<path pathLength="100" d="{sky.ring(r, p.rnd.uniform(0, math.tau))}"'      # no <use> here: animated dashes on it cost twice the time
            rings += f'{path} stroke="url(#{"o3" if far else "o2"})"/>'
            specks[i % 3] += f'<g stroke="{"url(#o5)" if far else "#fff"}">' + "".join(f'{path} stroke-width="{n(wd * q)}" stroke-opacity="{o}"/>' for q, o in ((5.4, .014), (4.2, .022), (3.1, .04), (2.2, .08), (1.5, .2), (1, 1))) + "</g>"
        p += f'<g clip-path="url(#fr)" fill="none" stroke-width=".8">{rings}</g>'

        # lanes and trails
        seat, planets = seats([q[0] for q in big], fs, cfg["order"]), []
        for i, (name, b) in enumerate(big):
            k, side = seat[name]
            r, a, secs = lanes[k] + (4 if side else -4), math.radians(cfg["phase"][k] + 180 * side), n(LOOP / cfg["turns"][k])
            run = sky.travel(r, a)
            path = f'<path pathLength="100" d="{sky.ring(r, a)}"'
            p += f'{path} fill="none" stroke="url(#o1)" stroke-width=".9"/><g fill="none" stroke="url(#o4)">'
            for q, w, o in ((36, .9, .09), (27, .9, .1), (19, 1, .12), (12.5, 1.1, .16), (7.5, 1.2, .22), (3.8, 1.4, .34)):
                p += f'{path} stroke-width="{w}" stroke-opacity="{o}" stroke-dasharray="0 {100 - q:g} {q} 0"/>'
            p += f'<animate attributeName="stroke-dashoffset" values="{";".join(f"{-100 * q:.2f}" for q in run)}" dur="{secs}s" repeatCount="indefinite"/></g>'
            planets.append((k, name, b, r, a, secs, run))
        for g, secs in zip(specks, (75, 110, 160)):
            p += f'<g clip-path="url(#fr)"><g fill="none" stroke-linecap="round" stroke-dasharray="0 100">{g}<animate attributeName="stroke-dashoffset" from="0" to="-100" dur="{secs}s" repeatCount="indefinite"/></g></g>'
        sun(p, sky.x, sky.y, .85 if small else 1)

        # planets: a dark ball, its lit side turned to the sun; the name travels along
        p.define('<radialGradient id="nt"><stop offset="0" stop-color="#07090c"/><stop offset=".6" stop-color="#07090c"/><stop offset=".78" stop-color="#76808f"/><stop offset="1" stop-color="#fff"/></radialGradient>'
                 + fall("ha", (0, .26), (.38, .12), (.62, .035), (1, 0)))
        keys = ";".join(f"{i / STEPS:.4f}".rstrip("0").rstrip(".") for i in range(STEPS + 1))
        for i, (k, name, b, r, a, secs, run) in enumerate(sorted(planets, reverse=True)):
            size, loop = 1.5 + cfg["size"] * power(b), f'dur="{secs}s" repeatCount="indefinite"'
            turn = [a + math.tau * j / STEPS for j in range(STEPS + 1)]
            pos = [sky.at(r, q) for q in turn]
            lo, hi = min(q[2] for q in pos), max(q[2] for q in pos)
            dark = [f"{n(q * size)} {n(w * size)}" for q, w in map(sky.night, turn)]
            seen = [f"{.5 + .5 * (q[2] - lo) / (hi - lo):.2f}" for q in pos]
            grow = [f"{q[2]:.3f}" for q in pos]
            p.define(f'<radialGradient id="n{i}" href="#nt" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="{n(size * 1.42)}" gradientTransform="translate({dark[0]})">'
                     f'<animateTransform attributeName="gradientTransform" type="translate" values="{";".join(dark)}" {loop}/></radialGradient>')
            rim, label = (p.t(size * hi + 6, fs * .35, name, fs, c) for c in ("bg", "ink"))
            p += (f'<g transform="translate({n(pos[0][0])} {n(pos[0][1])})">'
                  f'<animateMotion path="{sky.ring(r, a, True)}" calcMode="linear" keyPoints="{";".join(f"{q:.4f}" for q in run)}" keyTimes="{keys}" {loop}/>'
                  f'<g transform="scale({grow[0]})"><animateTransform attributeName="transform" type="scale" values="{";".join(grow)}" {loop}/>'
                  f'<circle r="{n(size * 2.8)}" fill="url(#ha)"/><circle r="{n(size + 1.5)}" fill="{C["bg"]}"/><circle r="{n(size)}" fill="url(#n{i})" stroke="#fff" stroke-opacity=".28" stroke-width=".5"/></g>'
                  f'<g stroke="{C["bg"]}" stroke-width="{round(3000 / fs)}" stroke-linejoin="round">{rim}</g>'
                  f'<g opacity="{seen[0]}"><animate attributeName="opacity" values="{";".join(seen)}" {loop}/>{label}</g></g>')
        p.head("Languages", title, sub, room=None if small else 330, sign=False)
        p.along([sky.at(lanes[-1] + (30 if small else 24), math.radians(q))[:2] for q in range(-150, -29, 2)], MARK, 11.5, "ink2", .75)       # the name stands on the outer orbit

        # the list
        low = math.floor(math.log10(max(rows[-1][1], 10))) - 1
        for x, word, at in ((lx, "Language", "start"), (code, "Code", "end"), (rx, "Share", "end")):
            p.caps(x, ly - step * .9, word, 14 if small else 11, at=at)
        for i, (name, b) in enumerate(rows):
            y, q = ly + i * step, (math.log10(max(b, 1)) - low) / (math.log10(rows[0][1]) - low) * (rx - lx)
            while " " in name and width(name, fs) > code - wide - lx:
                name = name.rpartition(" ")[0]
            p.text(lx, y, name, min(fs, fs * (code - wide - lx) / width(name, fs)), "ink")
            p.text(code, y, amount(b), fs, "ink2", at="end")
            p.text(rx, y, share(b), fs, "ink2", at="end")
            p.hair(f"M{lx} {n(y + 9)}H{rx}", .07)
            p.hair(f"M{lx} {n(y + 9)}h{n(q)}", .5)
            p.dot(lx + q, y + 9, "white", 1.2)
        out.append(p.save())
    return out
