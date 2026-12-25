"""Languages as level meters. Each lamp stands for twice the code of the one before it."""
import math

from .kit import C, Panel, n, width

LINE = {"Python": 35, "JavaScript": 30, "TypeScript": 32, "Rust": 35, "Go": 30, "C": 28, "C++": 30, "Java": 35, "Dart": 32, "C#": 35, "HTML": 50, "CSS": 35, "Shell": 28,
        "Ruby": 28, "Swift": 35, "Kotlin": 35, "Dockerfile": 30, "PowerShell": 35}


def short(v):
    return f"{v / 1e6:.1f}M" if v >= 999500 else f"{v / 1e3:.0f}k" if v >= 9950 else f"{v / 1e3:.1f}k" if v >= 1000 else str(round(v))


def draw(d):
    langs = sorted(([a, b / LINE.get(a, 33), r] for a, b, r in d["languages"]), key=lambda q: -q[1])
    lamps = lambda v: max(1, round(math.log2(max(v, 1) / 10)) + 1)
    top = max(lamps(v) for _, v, _ in langs)
    title = f"{len(langs)} languages, {langs[0][0]} the loudest"
    sub = "Each lamp is twice the code of the one before it. Numbers are lines, estimated from file sizes."
    desc = "; ".join(f"{a}: about {short(v)} lines in {r} repositories" for a, v, r in langs)
    out = []
    for small in (False, True):
        cols = 1 if small else 2
        rows = -(-len(langs) // cols)
        pitch = 25 if small else 22
        p = Panel("meters-s" if small else "meters", 440 if small else 880, 10, title, desc)
        p.h = 2000
        probe = Panel("x", p.w, 1, "")
        probe.small = small
        y0 = probe.head(title, sub) + 18
        p.h = round(y0 + rows * pitch + 14)
        p.board()
        p.head(title, sub)
        lw, lh, gap = (10.4, 12, 2.4) if small else (11.2, 11, 2.8)
        p.rule("@keyframes vu{0%,38%,62%,100%{opacity:1}44%,56%{opacity:.18}}.vu{animation:vu linear infinite}")
        off, on, peak = "", "", [""] * 6
        for i, (name, b, _) in enumerate(langs):
            c, r = divmod(i, rows)
            x = (28 if small else 40) + c * 408
            y = y0 + r * pitch
            fs = 13.5 if small else 12.5
            p.text(x, y + 10, name, min(fs, fs * (108 if small else 100) / width(name, fs)), "silk")
            lx = x + (114 if small else 106)
            k = lamps(b)
            for j in range(top):
                box = f"M{n(lx + j * (lw + gap))} {n(y)}h{lw}v{lh}h-{lw}z"
                if j < k - 1:
                    on += box
                elif j == k - 1:
                    peak[i % 6] += box
                else:
                    off += box
            p.text(lx + top * (lw + gap) + (36 if small else 40), y + 10, short(b), fs, "silk2", at="end")
        p += f'<path d="{off}" fill="{C["off"]}"/><path d="{on}" fill="{C["data"]}"/>'
        for i, q in enumerate(peak):
            p += f'<path d="{q}" fill="{C["gold"]}" fill-opacity=".28"/><path class="vu" d="{q}" fill="{C["gold"]}" style="animation-duration:{1.7 + i * .43:.2f}s;animation-delay:{-i * .37:.2f}s"/>'
        out.append(p.save())
    return out
