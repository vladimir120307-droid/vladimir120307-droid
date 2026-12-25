"""Drawing kit for the profile panels: colours, outlined text, the board they sit on.

Standard library only. Text is drawn as glyph outlines (glyphs.json), so a panel
looks the same everywhere and needs no font files. Every panel has a wide version
for desktop and a narrow one ("-s") for phones.
"""
import html
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
OUT = ROOT / "img" / "panels"
FACES = json.loads((HERE / "glyphs.json").read_text(encoding="utf-8"))
for f in "mb":
    FACES[f]["g"]["→"] = [600, "M50-370H400L280-490L340-550L560-330L340-110L280-170L400-290H50Z"]
for f in "ds":
    FACES[f]["g"]["µ"] = FACES["b"]["g"]["µ"]

C = {
    "mask0": "#10062a", "mask": "#1b0d3d", "mask2": "#28155a", "cell": "#0c0520",
    "trace": "#3d2380", "trace2": "#6b46d0",
    "gold": "#f0bf4c", "gold2": "#ffe9b0", "gold3": "#a9761d",
    "silk": "#f6f2ff", "silk2": "#c0b3e6", "silk3": "#9384c4",
    "data": "#a684ff", "data2": "#d9caff", "off": "#2c1a5e", "hot": "#ffffff",
}


def n(v):
    s = f"{v:.1f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def col(c):
    return C.get(c, c)


def width(t, size, face="m", track=0):
    f = FACES[face]
    w = sum(f["g"][c][0] + track + f["kern"].get(t[i:i + 2], 0) for i, c in enumerate(t))
    return (w - track) * size / 1000


def wrap(t, limit, size, face="m"):
    lines, cur = [], ""
    for word in t.split():
        nxt = f"{cur} {word}".strip()
        if cur and width(nxt, size, face) > limit:
            lines.append(cur)
            cur = word
        else:
            cur = nxt
    return lines + [cur] if cur else lines


class Panel:
    def __init__(self, name, w, h, title, desc=""):
        self.name, self.w, self.h, self.title, self.desc = name, w, h, title, desc
        self.out, self.css, self.defs, self.used = [], [], [], {}
        self.small = name.endswith("-s")

    def __iadd__(self, x):
        self.out.append(x)
        return self

    def t(self, x, y, text, size=13, fill="silk", face="m", at="start", track=0, attrs=""):
        """Text as a string of <use> glyphs; (x, y) is the baseline."""
        f, pen, uses = FACES[face], 0, []
        for i, c in enumerate(text):
            adv, d = f["g"][c]
            if d:
                self.used[f"{face}{ord(c):x}"] = d
                uses.append(f'<use href="#{face}{ord(c):x}"' + (f' x="{round(pen)}"' if pen else "") + "/>")
            pen += adv + track + f["kern"].get(text[i:i + 2], 0)
        x -= {"start": 0, "middle": .5, "end": 1}[at] * (pen - track) * size / 1000
        return f'<g transform="translate({n(x)} {n(y)})scale({size / 1000:g})" fill="{col(fill)}"{" " + attrs if attrs else ""}>{"".join(uses)}</g>'

    def text(self, *a, **k):
        self.out.append(self.t(*a, **k))

    def rule(self, css):
        if css not in self.css:
            self.css.append(css)

    def board(self, holes=True, pour=True, bottom=True):
        w, h = self.w, self.h
        self.defs.append(
            f'<linearGradient id="bd" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#22104b"/><stop offset="1" stop-color="{C["mask0"]}"/></linearGradient>'
            f'<pattern id="pour" width="9" height="9" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><path d="M0 4.5H9" stroke="{C["trace"]}" stroke-opacity=".28"/></pattern>')
        self += f'<rect x=".75" y=".75" width="{w - 1.5}" height="{h - 1.5}" rx="14" fill="url(#bd)" stroke="{C["trace"]}" stroke-width="1.5"/>'
        if pour:
            self += f'<rect x="8" y="8" width="{w - 16}" height="{h - 16}" rx="9" fill="url(#pour)"/>'
        if holes:
            for x in (19, w - 19):
                for y in (19, h - 19) if bottom else (19,):
                    self += f'<circle cx="{x}" cy="{y}" r="6.2" fill="{C["mask0"]}" stroke="{C["gold"]}" stroke-width="3"/>'

    def head(self, title, sub="", x=40, y=43, size=21, room=None):
        """Panel title and a line of context. Returns the y below them."""
        room = room or self.w - 2 * x
        size = 19 if self.small else size
        for line in wrap(title, room, size, "d"):
            self.text(x, y, line, size, "silk", "d")
            y += size * 1.24
        for line in wrap(sub, room, 12.5) if sub else []:
            self.text(x, y - 2, line, 12.5, "silk2")
            y += 17.5
        return y

    def pulse(self, d, secs, delay=0, w=2.6, color="hot", halo="data", dash=5):
        """A bright bit of signal running along a path."""
        self.rule(f"@keyframes run{{from{{stroke-dashoffset:{100 + dash}}}to{{stroke-dashoffset:0}}}}")
        self.rule(".p{fill:none;stroke-linecap:round;stroke-linejoin:round;animation:run linear infinite}")
        for wd, c, o in ((w * 3.4, halo, .33), (w, color, 1)):
            self += (f'<path class="p" d="{d}" pathLength="100" stroke="{col(c)}" stroke-width="{n(wd)}" stroke-opacity="{o}" '
                     f'stroke-dasharray="{dash} {100 + dash}" stroke-dashoffset="{100 + dash}" style="animation-duration:{secs}s;animation-delay:{n(delay)}s"/>')

    def save(self):
        glyphs = "".join(f'<path id="{k}" d="{d}"/>' for k, d in sorted(self.used.items()))
        css = "".join(self.css) + "@media(prefers-reduced-motion:reduce){*{animation:none!important}}"
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" viewBox="0 0 {self.w} {self.h}" role="img">'
               f"<title>{html.escape(self.title)}</title>" + (f"<desc>{html.escape(self.desc)}</desc>" if self.desc else "")
               + f"<style>{css}</style><defs>{''.join(self.defs)}{glyphs}</defs>{''.join(self.out)}</svg>")
        OUT.mkdir(parents=True, exist_ok=True)
        (OUT / f"{self.name}.svg").write_text(svg, encoding="utf-8", newline="\n")
        return len(svg)


def active_days(days):
    """Days with a contribution among the last 365. The calendar starts on a Sunday, so it is a few days longer."""
    return sum(1 for _, v in sorted(days.items())[-365:] if v)
