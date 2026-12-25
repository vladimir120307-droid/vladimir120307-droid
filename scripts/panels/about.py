"""About me, as a terminal window. The same words as in the README's alt text."""
from .kit import C, Panel, n, width, wrap

TEXT = [
    "I'm an independent engineer with a lot of interesting projects of my own on GitHub: embedded firmware, automotive ECU work, binary reverse engineering, algorithmic trading, AI agents, DeFi, full-stack apps. Seventy-plus repos and counting.",
    "Pick anything below, there's something fun in every folder.",
    "From silicon to cloud, hex bytes to React components: I build what works.",
]


def draw(_):
    out = []
    for small in (False, True):
        W, size, x, lead = (440, 14, 32, 22.5) if small else (880, 15.4, 54, 25)
        lines = []
        for i, para in enumerate(TEXT):
            lines += ([""] if i else []) + wrap(para, W - 2 * x, size)
        H = round(92 + len(lines) * lead + (26 if small else 30))
        p = Panel("about-s" if small else "about", W, H, "About me", " ".join(TEXT))
        p.board(holes=False)
        for g, sw in ((13, 2.4), (18.5, 1.2)):
            p += f'<rect x="{g}" y="{g}" width="{n(W - 2 * g)}" height="{n(H - 2 * g)}" rx="{n(15 - g / 2)}" fill="none" stroke="{C["gold"]}" stroke-width="{sw}"/>'
        p += f'<rect x="25" y="25" width="{W - 50}" height="{H - 50}" rx="4" fill="{C["cell"]}" fill-opacity=".72"/>'
        p.pulse(f"M{W / 2} 13H28A15 15 0 0 0 13 28V{H - 28}A15 15 0 0 0 28 {H - 13}H{W - 28}A15 15 0 0 0 {W - 13} {H - 28}V28A15 15 0 0 0 {W - 28} 13H{W / 2}", 9, w=2.4, halo="gold", dash=7)
        for i, c in enumerate(("#ff6b6b", C["gold"], "#4bc98d")):
            p += f'<circle cx="{W - x - 40 + i * 18}" cy="49" r="5" fill="{c}"/>'
        p.text(x, 54, "$", size, "gold", "b")
        cmd = "whoami"
        for i, ch in enumerate(cmd):
            p.rule(f"@keyframes w{i}{{0%,{3 + i * 2}%{{opacity:0}}{3 + i * 2 + .2:.1f}%,100%{{opacity:1}}}}.w{i}{{animation:w{i} 10s linear infinite}}")
            p += f'<g class="w{i}">{p.t(x + width("$ ", size) + width(cmd[:i], size), 54, ch, size, "silk", "b")}</g>'
        y = 92
        for s in lines:
            if s:
                p.text(x, y, s, size, "silk")
            y += lead
        p.rule("@keyframes bk{0%,49%{opacity:1}50%,100%{opacity:0}}.bk{animation:bk 1.1s linear infinite}")
        p += f'<rect class="bk" x="{n(x + width(lines[-1], size) + 6)}" y="{n(y - lead - size * .82)}" width="{n(size * .58)}" height="{n(size)}" fill="{C["gold"]}"/>'
        out.append(p.save())
    return out
