# © Cyber_Lord. All rights reserved, see LICENSE. https://github.com/vladimir120307-droid
"""Vital signs: five daily series over one time axis, read by one cursor; the date and the numbers run with it."""
import json
from collections import Counter
from datetime import date, timedelta

from .kit import C, FACES, ROOT, Panel, n, width
from .orbits import hush

HOLD = 18                               # the cursor rests this many days' worth of time on the last day
MOST = 365                              # days on the axis at most, so the file keeps its size
NOTE = "Square-root scales"


def series(d):
    """The five series and their days, from the first day of the traffic history to the last full day."""
    hist = json.loads((ROOT / "data" / "traffic_history.json").read_text(encoding="utf-8"))
    count = {k: Counter() for k in ("views", "visitors", "clones", "cloners")}
    for kinds in hist.values():
        for kind, people in (("views", "visitors"), ("clones", "cloners")):
            for day, row in kinds.get(kind, {}).items():
                count[kind][day] += row["count"]
                count[people][day] += row["uniques"]
    today = date.fromisoformat(d["updated"][:10])                    # the day of the update is not over yet
    last = min(date.fromisoformat(max(count["views"])), today - timedelta(days=1))
    first = max(date.fromisoformat(min(count["views"])), last - timedelta(days=MOST - 1))
    span = [first + timedelta(days=i) for i in range((last - first).days + 1)]
    count["contributions"] = d["days"]
    return span, [(k, [count[k].get(s.isoformat(), 0) for s in span]) for k in ("contributions", "views", "visitors", "clones", "cloners")]


class Reels:
    """Running text without scripts: a column of words behind a window, moved in steps by the clock of the cursor.

    Everything is turned by 90 degrees and drawn at a tenth, so that one short number is one step down the column.
    """
    def __init__(self, p, name, words, size, face, fill, dur, at="start"):
        self.name, self.words, self.dur, self.k = name, words, dur, size / 7
        self.wide = max(width(w, 7, face) for w in words)
        cap = 7 * FACES[face]["cap"] / 1000
        p.define(f'<g id="{name}" transform="rotate(-90)scale(.1)">' + "".join(p.t(0, -10 * i, w, 7, fill, face, at=at) for i, w in enumerate(words) if w.strip()) + "</g>"
                 f'<clipPath id="{name}w"><rect x="{-(cap + 1) / 10:.3f}" y="-9" width="{(cap + 2.6) / 10:.3f}" height="18"/></clipPath>')

    def column(self, x, words, times=None):
        """One reel at x and the words it shows, one after the other."""
        at = [str(self.words.index(w)) for w in words]
        keys = f' keyTimes="{";".join(times)}"' if times else ""
        return (f'<use href="#{self.name}" y="{-x / 10:.3f}" transform="translate({at[-1]})">'
                f'<animateTransform attributeName="transform" type="translate" calcMode="discrete" values="{";".join(at)}"{keys} {self.dur}/></use>')

    def number(self, vals):
        """The number of each day, from the left, and its width on screen."""
        size = len(f"{max(vals):,}")
        text = [f"{v:,}".ljust(size) for v in vals]
        return "".join(self.column(q * self.wide, [v[q] for v in text]) for q in range(size)), size * self.wide * self.k

    def show(self, x, y, body):
        return f'<g transform="translate({n(x)} {n(y)})scale({self.k * 10:.2f})rotate(90)" clip-path="url(#{self.name}w)">{body}</g>'


def trace(xs, ys):
    """A line in short relative steps, rounded so that the error never adds up."""
    xs, ys = [round(x, 1) for x in xs], [round(y, 1) for y in ys]
    num = lambda v: n(v).replace("0.", ".", 1) if abs(v) < 1 else n(v)
    out = f"M{n(xs[0])} {n(ys[0])}l"
    for i in range(1, len(xs)):
        a, b = num(xs[i] - xs[i - 1]), num(ys[i] - ys[i - 1])
        out += f"{' ' if i > 1 and a[0] != '-' else ''}{a}{'' if b[0] == '-' else ' '}{b}"
    return out


def above(high, steps, days):
    """Height for a label that glides over a curve: it knows the highest day ahead, so it never touches the line."""
    last = len(high) - 1
    top = lambda t: max(high[max(0, min(last, int(t - days * .45))):min(last, int(t + days * 1.45)) + 1])
    env = [top((last + HOLD) * q / steps) for q in range(-1, steps + 2)]
    return [sum(env[q:q + 3]) / 3 for q in range(steps + 1)]


def draw(d):
    span, rows = series(d)
    first, last, N = span[0], span[-1], len(span)
    say = lambda s: f"{s:%b} {s.day}"
    desc = "; ".join(f"{k}: {v[-1]:,} on {say(last)}, {sum(v):,} in total, {max(v):,} at most" for k, v in rows)
    months = [i for i, s in enumerate(span) if i == 0 or s.day == 1]
    M = N - 1 + HOLD                                                 # steps of the loop, one a day and then the rest
    dur = f'dur="{round(M / 5)}s" repeatCount="indefinite"'
    move = f'keyTimes="0;{(N - 1) / M:.4f};1" {dur}'
    rest = lambda v: v + [v[-1]] * HOLD
    glow = lambda k, *layers: "".join(f'<use href="#v{k}" stroke-width="{w}" stroke-opacity="{o}"/>' for w, o in layers)
    out = []
    for small in (False, True):
        W, H = (440, 674) if small else (880, 532)
        fs, cap = (14, 14) if small else (12.5, 11)
        p = Panel("vitals-s" if small else "vitals", W, H, "Vital signs", desc)
        p.space(stars=.9, clouds=False)
        top = p.head(f"Daily, {say(first)} to {say(last)}", "Vital signs.", "Contributions and traffic, day by day. Light falls on the days with contributions.")
        left = [(k.capitalize(), f"peak {max(v):,} / day") for k, v in rows]
        totals = [f"{sum(v):,} total" for _, v in rows]
        x0, xr = (24, W - 24) if small else (36 + max(width(b.upper(), cap, "m", 90) for b in (NOTE, *(b for _, b in left))) + 26, W - 36 - max(width(b.upper(), cap, "m", 90) for b in totals))
        x1 = W - 66 if small else xr - 62
        y0, pitch, h = (top + 76, 90, 43) if small else (top + 42, 67, 49)       # top of the first line, step, height of a line
        base = [y0 + pitch * k + h for k in range(5)]
        low = base[-1]
        words = [(0, b - h - 44, W, b - h - 18) for b in base] if small else [(0, y0 - 30, x0 - 4, H)]
        hush(p, (0, 0, W, top + 6), (0, low + 4, W, H), (x1 + 4, y0 - 64, W, H), *words, calm=[(0, 0, W, H)])
        X = lambda i: x0 + (x1 - x0) * i / (N - 1)
        bars = [(b - h - 14, b + 5) for b in base] if small else [(y0 - 16, low + 8)]     # vertical lines stay off the names

        # every day with contributions sends a faint column of light through all lines
        work = rows[0][1]
        many = sorted(q for q in work if q)[len([q for q in work if q]) * 2 // 3:] or [1]
        fades = ((0, 0), (.45, .085), (1, 0)) if small else ((0, 0), (.12, .08), (1, .02))
        p.define('<linearGradient id="cb" x1="0" y1="0" x2="0" y2="1">' + "".join(f'<stop offset="{q}" stop-color="#dbe6ff" stop-opacity="{o}"/>' for q, o in fades) + "</linearGradient>")
        a, b = bars[0]
        for q, (o, days) in enumerate(((.5, [i for i, q in enumerate(work) if 0 < q < many[0]]), (1, [i for i, q in enumerate(work) if q >= many[0]]))):
            p.define(f'<path id="c{q}" d="{"".join(f"M{n(X(i))} {n(a)}V{n(min(b, low))}" for i in days)}"/>')
            p += f'<g stroke="url(#cb)" stroke-opacity="{o}" stroke-width="{n((x1 - x0) / (N - 1))}">' + "".join(f'<use href="#c{q}" y="{n(z[0] - a)}"/>' for z in bars) + "</g>"
        p.define(f'<linearGradient id="sw" gradientUnits="userSpaceOnUse" x1="{-.45 * (x1 - x0):.0f}" y1="0" x2="0" y2="0" gradientTransform="translate({n(x1)})"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".55" stop-color="#fff" stop-opacity=".25"/><stop offset=".85" stop-color="#fff" stop-opacity=".65"/><stop offset=".997" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>'
                 f'<animateTransform attributeName="gradientTransform" type="translate" values="{n(x0)};{n(x1)};{n(x1)}" {move}/></linearGradient>')
        sweep, riders = "", ""
        for k, (name, v) in enumerate(rows):
            peak, b, c = max(max(v), 1), base[k], "green" if name == "contributions" else "white"
            high, col = [(q / peak) ** .5 for q in v], C[c]
            p.define(f'<path id="v{k}" d="{trace([X(i) for i in range(N)], [b - h * q for q in high])}"/><linearGradient id="g{k}" gradientUnits="userSpaceOnUse" x1="0" y1="{n(b)}" x2="0" y2="{n(b - h)}"><stop offset="0" stop-color="{col}" stop-opacity=".26"/><stop offset=".3" stop-color="{col}" stop-opacity=".6"/><stop offset=".7" stop-color="{col}"/></linearGradient>')
            p.hair(f"M{n(x0)} {n(b)}H{n(x1)}", .1)
            p += f'<g fill="none" stroke="url(#g{k})" stroke-linejoin="round" stroke-linecap="round">{glow(k, (11, .025), (6.5, .045), (3.4, .12), (1.15, 1))}</g>'
            if max(v):
                p.dot(X(v.index(max(v))), b - h * max(high), c, 1.6)
            sweep += glow(k, (12, .04), (7, .07), (3.6, .2), (1.5, 1))
            a, note = left[k]
            if small:
                y = b - h - 24
                p.text(x0, y, a, 15, "ink")
                p.caps(x0 + width(a, 15) + 11, y, totals[k], cap)
                p.text(xr, y, f"{v[-1]:,}", 21, "ink", "l", at="end")
            else:
                p.text(36, b - 18, a, 14.5, "ink")
                p.caps(36, b - 1, note, cap)
                p.text(xr - 1, b - 16, f"{v[-1]:,}", 25, "ink", "u", track=-10)
                p.caps(xr, b - 1, totals[k], cap)
            # turned by 90 degrees, so that one number moves the point up and down; its halo flares on busy days
            dip, lit = [n(h - h * q) for q in rest(high)], [f"{q ** 1.5:.2f}".replace("0.", ".") for q in rest(high)]
            riders += (f'<g transform="translate(0 {n(b - h)})rotate(90)"><g transform="translate({dip[-1]})"><animateTransform attributeName="transform" type="translate" values="{";".join(dip)}" {dur}/>'
                       f'<circle r="34" fill="url(#h{col[1:]})" opacity="{lit[-1]}"><animate attributeName="opacity" values="{";".join(lit)}" {dur}/></circle>{p.star(0, 0, c, 2.4)}</g></g>')
        fade = f'<animate attributeName="opacity" values="0;1;1;0" keyTimes="0;.02;.975;1" {dur}/>'
        p.rule("@media(prefers-reduced-motion:reduce){.run{display:none}}")
        p += f'<g class="run" fill="none" stroke="url(#sw)" stroke-linejoin="round" stroke-linecap="round">{sweep}{fade}</g>'

        # the cursor: a line of light, a point on every curve, the numbers of the day above them
        p.define('<linearGradient id="cu" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".14" stop-color="#fff" stop-opacity=".62"/><stop offset=".85" stop-color="#fff" stop-opacity=".45"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>')
        p += f'<g class="run" transform="translate({n(x1)} 0)"><animateTransform attributeName="transform" type="translate" values="{n(x0)} 0;{n(x1)} 0;{n(x1)} 0" {move}/>{fade}'
        for a, b in bars:
            p += "".join(f'<rect x="{n(-q / 2)}" y="{n(a)}" width="{q}" height="{n(b - a)}" fill="url(#cu)" fill-opacity="{o}"/>' for q, o in ((9, .07), (4, .14), (1, 1)))
        p += riders
        digits = Reels(p, "rl", " 1234567890,", fs, "m", "ink", dur)
        for (name, v), b in zip(rows, base):
            body, wide = digits.number(rest(v))
            ys = [f"0 {n(b - h * q - 5)}" for q in above([(q / max(max(v), 1)) ** .5 for q in v], 48, (wide + 12) / (x1 - x0) * (N - 1))]
            p += (f'<g transform="translate({ys[-1]})"><animateTransform attributeName="transform" type="translate" values="{";".join(ys)}" {dur}/>'
                  f'{digits.show(9, 0, body)}</g>')
        p += "</g>"

        # the date runs in the title row
        size, y = (27, 38 + 27 * 1.18) if small else (30, 44 + 30 * 1.18)
        names = list(dict.fromkeys(f"{s:%b}" for s in span))
        month, day = Reels(p, "mo", names, size, "u", "ink2", dur, at="end"), Reels(p, "dy", [str(q) for q in range(1, 32)], size, "u", "ink2", dur)
        x = W - (24 if small else 36) - day.wide * day.k
        p += f'<g class="run">{fade}' + month.show(x - size * .26, y, month.column(0, [f"{span[i]:%b}" for i in months], [f"{i / (M + 1):.4f}" if i else "0" for i in months]))
        p += day.show(x, y, day.column(0, rest([str(s.day) for s in span]))) + "</g>"
        p.caps(xr, y0 - (50 if small else 18), say(last), cap, at="end" if small else "start")

        # months and the scale
        word = width("MAY", cap, "m", 90)
        every = 1 if 28 * (x1 - x0) / (N - 1) > word * 1.4 else 2
        for q, (i, nxt) in enumerate(zip(months, months[1:] + [2 * N])):          # the last name has free space on its right
            if (X(nxt) - X(i)) * every > word + 4 and (len(months) - 1 - q) % every == 0:
                p.hair(f"M{n(X(i))} {n(low + 6)}v7", .3)
                p.caps(X(i) + (6 if i else 0), low + 25, f"{span[i]:%b}", cap)
        p.caps(24 if small else 36, low + (48 if small else 25), NOTE, cap)
        out.append(p.save())
    return out
