# © Cyber_Lord. All rights reserved, see LICENSE. https://github.com/vladimir120307-droid
"""Live totals: thin numbers on black that decode themselves every few seconds."""
from .kit import Panel, active_days, n, short, width


def draw(d):
    items = [
        ("public repos", d["public"]), ("lines of code", d["lines"]), ("languages", len(d["languages"])),
        ("contributions / yr", sum(d["days"].values())), ("active days / yr", active_days(d["days"])), ("stars", d["stars"]),
        ("repository views", d["views"]), ("visitors, daily sum", d["visitors"]), ("clones", d["clones"]),
        ("cloners, daily sum", d["cloners"]), ("release downloads", d["downloads"]), ("forks", d["forks"]),
    ]
    out = []
    for small in (False, True):
        cols, W, ch, top, size, cap, px = (2, 440, 104, 14, 46, 12, 24) if small else (6, 880, 96, 12, 37, 9.6, 22)
        rows = -(-len(items) // cols)
        band = 186 if small else 116                 # the headline above the counters
        H = rows * ch + 2 * top + band
        p = Panel("counters-s" if small else "counters", W, H, "500K+ projects", "Live numbers from GitHub: " + ", ".join(f"{b} {a}" for a, b in items))
        p.space(stars=.7)
        if small:
            p.flicker(px - 7, 92, "500K+", 104, track=-30)
            p.text(px - 3, 160, "projects.", 66, "ink", "l", track=-20)
        else:
            p.flicker(px - 4, 90, "500K+", 90, track=-30)
            p.text(px + 22 + width("500K+", 90, "u", -30), 90, "projects.", 90, "ink", "u", track=-30)
        p.sign(W - px, 160 if small else 30)
        top += band
        p.hair(f"M{px} {n(top - 2)}H{W - px}", .09)
        cw = (W - 2 * 8) / cols
        for r in range(1, rows):
            p.hair(f"M{px} {n(top + r * ch)}H{W - px}", .09)
        for c in range(1, cols):
            for r in range(rows):
                p.hair(f"M{n(8 + c * cw)} {n(top + r * ch + 22)}v{ch - 44}", .09)
        for i, (label, value) in enumerate(items):
            x, y = 8 + (i % cols) * cw + (px - 8 if small else 14), top + (i // cols) * ch
            p.flicker(x - size * .04, y + ch * .53, short(value), size, delay=(i % cols) * .28 + (i // cols) * .5)
            p.caps(x, y + ch * .53 + (25 if small else 22), label, cap, "ink2")
        out.append(p.save())
    return out
