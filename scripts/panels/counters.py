"""Live totals on seven-segment displays."""
from .kit import C, Panel, active_days, n

SEG = {"a": "M1.6 0H8.4", "b": "M10 1.6V8.4", "c": "M10 11.6V18.4", "d": "M1.6 20H8.4", "e": "M0 11.6V18.4", "f": "M0 1.6V8.4", "g": "M1.6 10H8.4"}
ON = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abcdfg"}
ALL = "".join(SEG.values())


def display(p, right, y, value, k, i):
    p.rule("@keyframes lamp{0%,2.4%{opacity:1}2.6%,100%{opacity:0}}.lamp{opacity:0;animation:lamp 13s linear infinite}")
    p.defs.append(f'<path id="all" d="{ALL}"/>') if not any('id="all"' in d for d in p.defs) else None
    x, digits = right, str(value)[::-1]
    off, on = [], []
    for j, c in enumerate(digits):
        x -= 10 * k if j == 0 else 14.2 * k + (4 * k if j % 3 == 0 else 0)
        off.append(f'<use href="#all" transform="translate({n(x)} {n(y)})scale({k})"/>')
        on.append(f'<path d="{"".join(SEG[s] for s in ON[c])}" transform="translate({n(x)} {n(y)})scale({k})"/>')
    g = '<g fill="none" stroke-linecap="round" stroke-width="2.7" '
    p += g + f'stroke="{C["off"]}">{"".join(off)}</g>' + g + f'stroke="{C["gold"]}">{"".join(on)}</g>'
    p += g + f'class="lamp" stroke="{C["gold2"]}" style="animation-delay:{i * .11:.2f}s">{"".join(off)}</g>'


def draw(d):
    items = [
        ("GitHub projects", d["repos"]), ("languages", len(d["languages"])), ("~ lines of code", round(d["lines"], -4)),
        ("contributions/year", sum(d["days"].values())), ("stars", d["stars"]), ("forks", d["forks"]),
        ("release downloads", d["downloads"]), ("repository views", d["views"]), ("visitors, daily sum", d["visitors"]),
        ("repository clones", d["clones"]), ("cloners, daily sum", d["cloners"]), ("active days/year", active_days(d["days"])),
    ]
    out = []
    for small in (False, True):
        cols, w, h, gap, W, k = (2, 188, 84, 12, 440, 1.5) if small else (6, 129, 76, 8, 880, .95)
        rows = -(-len(items) // cols)
        H = rows * (h + gap) - gap + 2 * (26 if small else 30)
        p = Panel("counters-s" if small else "counters", W, H, "Totals across all repositories", ", ".join(f"{b} {a}" for a, b in items))
        p.board(holes=False)
        x0 = (W - cols * w - (cols - 1) * gap) / 2
        for i, (label, value) in enumerate(items):
            x, y = x0 + (i % cols) * (w + gap), (26 if small else 30) + (i // cols) * (h + gap)
            p += f'<rect x="{n(x)}" y="{n(y)}" width="{w}" height="{h}" rx="8" fill="{C["cell"]}" stroke="{C["trace"]}"/>'
            display(p, x + w - 14, y + (14 if small else 16), value, k, i % cols + i // cols)
            p.text(x + w - 12, y + h - 14, label, 14.5 if small else 12.4, "silk2", "s", at="end")
        out.append(p.save())
    return out
