# © Cyber_Lord. All rights reserved, see LICENSE. https://github.com/vladimir120307-droid
"""Drawing kit for the profile panels: black space, thin light, one red and one green.

Red marks what gets taken apart, green marks what gets built, everything else is white.
Standard library only. Text is drawn as glyph outlines (glyphs.json, from Geist, OFL),
so a panel looks the same everywhere and needs no font files. Every panel has a wide
version for desktop and a narrow one ("-s") for phones.
"""
import html
import json
import math
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
OUT = ROOT / "img" / "panels"
FACES = json.loads((HERE / "glyphs.json").read_text(encoding="utf-8"))   # u ultralight, l light, r regular, m mono

C = {
    "bg": "#030405", "ink": "#f3f5f8", "ink2": "#aab0ba", "ink3": "#747b86", "ink4": "#3d424a", "line": "#1b1e23",
    "red": "#ff4b5c", "green": "#35e0a1", "ice": "#cfdfff", "white": "#ffffff",
}


def n(v):
    s = f"{v:.1f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def col(c):
    return C.get(c, c)


def width(t, size, face="r", track=0):
    f = FACES[face]
    w = sum(f["g"][c][0] + track + f["kern"].get(t[i:i + 2], 0) for i, c in enumerate(t))
    return (w - track) * size / 1000


def wrap(t, limit, size, face="r"):
    lines, cur = [], ""
    for word in t.split():
        nxt = f"{cur} {word}".strip()
        if cur and width(nxt, size, face) > limit:
            lines.append(cur)
            cur = word
        else:
            cur = nxt
    return lines + [cur] if cur else lines


def short(v):
    """1,090,282 -> 1.09M, 29,595 -> 29,595"""
    return f"{v / 1e6:.2f}M" if v >= 1e6 else f"{v:,}"


MARK = "\u00a9 CYBER_LORD"            # the visible signature; the author's data below goes into every file
META = ('<metadata><rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#" xmlns:dc="http://purl.org/dc/elements/1.1/"><rdf:Description rdf:about="">'
        "<dc:creator>Cyber_Lord</dc:creator><dc:rights>\u00a9 Cyber_Lord. All rights reserved.</dc:rights>"
        "<dc:source>https://github.com/vladimir120307-droid</dc:source></rdf:Description></rdf:RDF></metadata>")


class Panel:
    def __init__(self, name, w, h, title, desc=""):
        self.name, self.w, self.h, self.title, self.desc = name, w, h, title, desc
        self.out, self.css, self.defs, self.used = [], [], [], {}
        self.small = name.endswith("-s")
        self.rnd = random.Random(name.removesuffix("-s"))     # same stars every day: no diff without news

    def __iadd__(self, x):
        self.out.append(x)
        return self

    def rule(self, css):
        if css not in self.css:
            self.css.append(css)

    def define(self, x):
        if x not in self.defs:
            self.defs.append(x)

    # ---- text -------------------------------------------------------------------
    def t(self, x, y, text, size=13, fill="ink", face="r", at="start", track=0, o=1, attrs=""):
        """Text as a string of <use> glyphs; (x, y) is the baseline, track is in 1/1000 em."""
        f, pen, uses = FACES[face], 0, []
        for i, c in enumerate(text):
            adv, d = f["g"][c]
            if d:
                self.used[f"{face}{ord(c):x}"] = d
                uses.append(f'<use href="#{face}{ord(c):x}"' + (f' x="{round(pen)}"' if pen else "") + "/>")
            pen += adv + track + f["kern"].get(text[i:i + 2], 0)
        x -= {"start": 0, "middle": .5, "end": 1}[at] * (pen - track) * size / 1000
        op = f' fill-opacity="{o:g}"' if o < 1 else ""
        return f'<g transform="translate({n(x)} {n(y)})scale({size / 1000:g})" fill="{col(fill)}"{op}{" " + attrs if attrs else ""}>{"".join(uses)}</g>'

    def text(self, *a, **k):
        self.out.append(self.t(*a, **k))

    def caps(self, x, y, text, size=11, fill="ink3", at="start", **k):
        """Small mono capitals: axis names, eyebrows, units."""
        self.out.append(self.t(x, y, text.upper(), size, fill, "m", at, 90, **k))

    def head(self, eyebrow, title, sub="", x=36, y=44, size=30, room=None, mark=None, sign=True):
        """Mono eyebrow, a thin title, a line of context. Returns the y below them."""
        room = room or self.w - 2 * x
        if self.small:
            x, y, size, room = 24, 38, 27, self.w - 48
        if mark:
            self.dot(x + 3, y - 4, mark, 2.6)
        self.caps(x + (15 if mark else 0), y, eyebrow, 13.5 if self.small else 11, "ink3")
        if sign:
            self.sign(self.w - x, y)
        y += size * 1.18
        for ln in wrap(title, room, size, "u"):
            self.text(x - size * .05, y, ln, size, "ink", "u", track=-18)
            y += size * 1.16
        y -= size * .28
        for ln in wrap(sub, room, 14 if self.small else 13.5) if sub else []:
            self.text(x, y, ln, 14 if self.small else 13.5, "ink2")
            y += 19
        return y

    def sign(self, x, y, at="end", size=None):
        self.caps(x, y, MARK, size or (12.5 if self.small else 11), "ink3", at=at, o=.8)

    def along(self, pts, text, size=9, fill="ink3", o=.8, track=160):
        """Small capitals that follow a line of points, set in its middle. The line has to run from left to right."""
        f, run, used = FACES["m"], [0], ""
        for a, b in zip(pts, pts[1:]):
            run.append(run[-1] + math.dist(a, b))
        adv = [(f["g"][c][0] + track) * size / 1000 for c in text]
        s, i = (run[-1] - sum(adv)) / 2, 0
        for c, w in zip(text, adv):
            mid = s + w / 2
            while i < len(pts) - 2 and run[i + 1] < mid:
                i += 1
            (x0, y0), (x1, y1), q = pts[i], pts[i + 1], (mid - run[i]) / (run[i + 1] - run[i])
            if f["g"][c][1]:
                self.used[f"m{ord(c):x}"] = f["g"][c][1]
                turn = math.degrees(math.atan2(y1 - y0, x1 - x0))
                used += f'<use href="#m{ord(c):x}" transform="translate({n(x0 + (x1 - x0) * q)} {n(y0 + (y1 - y0) * q)})rotate({n(turn)})scale({size / 1000:g})translate({-f["g"][c][0] // 2})"/>'
            s += w
        self += f'<g fill="{col(fill)}" fill-opacity="{o:g}">{used}</g>'

    # ---- space --------------------------------------------------------------------
    def space(self, stars=1.0, clouds=True, frame=True, rx=12):
        """The black everything floats in: faint clouds, stars, a hairline frame."""
        w, h, r = self.w, self.h, self.rnd
        self.define(f'<clipPath id="fr"><rect width="{w}" height="{h}" rx="{rx}"/></clipPath>')
        self += f'<rect width="{w}" height="{h}" rx="{rx}" fill="{C["bg"]}"/><g clip-path="url(#fr)">'
        if clouds:
            self.define('<radialGradient id="cl"><stop offset="0" stop-color="#b9c8e6" stop-opacity=".085"/><stop offset=".55" stop-color="#b9c8e6" stop-opacity=".03"/><stop offset="1" stop-color="#b9c8e6" stop-opacity="0"/></radialGradient>')
            for _ in range(3):
                self += f'<ellipse cx="{n(r.uniform(0, w))}" cy="{n(r.uniform(0, h))}" rx="{n(r.uniform(.25, .5) * w)}" ry="{n(r.uniform(.3, .6) * h)}" fill="url(#cl)"/>'
        k = int(w * h / 3400 * stars)
        far = "".join(f"M{n(r.uniform(0, w))} {n(r.uniform(0, h))}h0" for _ in range(k))
        mid = "".join(f"M{n(r.uniform(0, w))} {n(r.uniform(0, h))}h0" for _ in range(k // 3))
        self += f'<g fill="none" stroke="#fff" stroke-linecap="round"><path d="{far}" stroke-width=".8" stroke-opacity=".28"/><path d="{mid}" stroke-width="1.2" stroke-opacity=".45"/></g>'
        self.rule("@keyframes tw{0%,100%{opacity:.95}50%{opacity:.2}}.tw{animation:tw 5s ease-in-out infinite}")
        for _ in range(max(3, k // 14)):
            self += f'<circle class="tw" cx="{n(r.uniform(0, w))}" cy="{n(r.uniform(0, h))}" r="{n(r.uniform(.7, 1.15))}" fill="#fff" style="animation-delay:-{n(r.uniform(0, 5))}s;animation-duration:{n(r.uniform(3.5, 7))}s"/>'
        self += "</g>"
        if frame:
            self += f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="11.5" fill="none" stroke="#fff" stroke-opacity=".11"/>'

    # ---- light ----------------------------------------------------------------------
    def glow(self, d, c="white", w=1.3, o=1, cls="", attrs=""):
        """A thin line of light: two wide faint strokes under a bright one."""
        a = f'{" class=" + chr(34) + cls + chr(34) if cls else ""}{" " + attrs if attrs else ""}'
        self += f'<g fill="none" stroke="{col(c)}" stroke-linejoin="round" stroke-linecap="round"{a}><path d="{d}" stroke-width="{n(w * 7)}" stroke-opacity="{.045 * o:.3g}"/><path d="{d}" stroke-width="{n(w * 3)}" stroke-opacity="{.13 * o:.3g}"/><path d="{d}" stroke-width="{n(w)}" stroke-opacity="{o:g}"/></g>'

    def hair(self, d, o=.12, w=1, dash=""):
        """Hairlines: axes, grid, leaders."""
        self += f'<path d="{d}" fill="none" stroke="#fff" stroke-opacity="{o:g}" stroke-width="{w}"' + (f' stroke-dasharray="{dash}"' if dash else "") + "/>"

    def star(self, x, y, c="white", r=2.2, o=1, attrs=""):
        """A point of light with its halo, as a string."""
        k = col(c)
        g = "h" + k.lstrip("#")
        self.define(f'<radialGradient id="{g}"><stop offset="0" stop-color="{k}" stop-opacity=".55"/><stop offset=".25" stop-color="{k}" stop-opacity=".17"/><stop offset="1" stop-color="{k}" stop-opacity="0"/></radialGradient>')
        core = "#fff" if c in ("white", "ice") else k
        return f'<g{" " + attrs if attrs else ""}{f" opacity={chr(34)}{o:g}{chr(34)}" if o < 1 else ""}><circle cx="{n(x)}" cy="{n(y)}" r="{n(r * 5.5)}" fill="url(#{g})"/><circle cx="{n(x)}" cy="{n(y)}" r="{n(r)}" fill="{core}"/></g>'

    def dot(self, *a, **k):
        self.out.append(self.star(*a, **k))

    def corners(self, x, y, w, h, k=11, o=.5, sw=1.2):
        """Four corner brackets round a box."""
        self += (f'<path d="M{n(x)} {n(y + k)}V{n(y)}H{n(x + k)}M{n(x + w - k)} {n(y)}H{n(x + w)}V{n(y + k)}M{n(x + w)} {n(y + h - k)}V{n(y + h)}H{n(x + w - k)}M{n(x + k)} {n(y + h)}H{n(x)}V{n(y + h - k)}" '
                 f'fill="none" stroke="#fff" stroke-opacity="{o:g}" stroke-width="{sw}"/>')

    def pulse(self, d, secs, delay=0, c="white", w=1.6, dash=4, o=1):
        """A bit of light running along a path, over and over."""
        self.rule("@keyframes run{from{stroke-dashoffset:var(--d)}to{stroke-dashoffset:-100}}")
        self.rule(".p{fill:none;stroke-linecap:round;stroke-linejoin:round;animation:run linear infinite}")
        for wd, a in ((w * 5, .10), (w * 2.6, .30), (w, 1)):
            self += (f'<path class="p" d="{d}" pathLength="100" stroke="{col(c)}" stroke-width="{n(wd)}" stroke-opacity="{a * o:.3g}" stroke-dasharray="{dash} 400" stroke-dashoffset="{dash}" '
                     f'style="--d:{dash};animation-duration:{n(secs)}s;animation-delay:{n(delay)}s"/>')

    def flicker(self, x, y, text, size, face="u", fill="ink", at="start", track=-20, cycle=13, delay=0):
        """A number that decodes itself once per cycle: wrong digits flash by, then the right ones stay."""
        self.rule(f"@keyframes on{{0%{{opacity:0}}1.6%,100%{{opacity:1}}}}@keyframes g1{{0%,.7%{{opacity:.55}}.8%,100%{{opacity:0}}}}@keyframes g2{{0%,.75%{{opacity:0}}.8%,1.5%{{opacity:.55}}1.6%,100%{{opacity:0}}}}.on{{animation:on {cycle}s step-end infinite}}.g1{{opacity:0;animation:g1 {cycle}s linear infinite}}.g2{{opacity:0;animation:g2 {cycle}s linear infinite}}")
        x -= {"start": 0, "middle": .5, "end": 1}[at] * width(text, size, face, track)
        f = FACES[face]
        for i, c in enumerate(text):
            st = f'style="animation-delay:{n(delay + i * .09)}s"'
            self.out.append(self.t(x, y, c, size, fill, face, attrs=f'class="on" {st}' if c.isdigit() else ""))
            if c.isdigit():
                for q in ("g1", "g2"):
                    self.out.append(self.t(x, y, str(self.rnd.randrange(10)), size, fill, face, attrs=f'class="{q}" {st}'))
            x += (f["g"][c][0] + track + f["kern"].get(text[i:i + 2], 0)) * size / 1000

    # ---- file -------------------------------------------------------------------------
    def save(self):
        glyphs = "".join(f'<path id="{k}" d="{d}"/>' for k, d in sorted(self.used.items()))
        css = "".join(self.css) + "@media(prefers-reduced-motion:reduce){*{animation:none!important}}"
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" viewBox="0 0 {self.w} {self.h}" role="img">'
               f"<title>{html.escape(self.title)}</title>{META}" + (f"<desc>{html.escape(self.desc)}</desc>" if self.desc else "")
               + f"<style>{css}</style><defs>{''.join(self.defs)}{glyphs}</defs>{''.join(self.out)}</svg>")
        OUT.mkdir(parents=True, exist_ok=True)
        (OUT / f"{self.name}.svg").write_text(svg, encoding="utf-8", newline="\n")
        return len(svg)


def active_days(days):
    """Days with a contribution among the last 365. The calendar starts on a Sunday, so it is a few days longer."""
    return sum(1 for _, v in sorted(days.items())[-365:] if v)
