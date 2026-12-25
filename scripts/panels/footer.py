"""The bottom of the page: the board ends in a gold edge connector."""
from .kit import C, Panel, n


def draw(_):
    out = []
    for small in (False, True):
        W, H = (440, 190) if small else (880, 172)
        lines = ["Building systems that trade,", "monitor, and control,", "from silicon to cloud."] if small else ["Building systems that trade, monitor, and control,", "from silicon to cloud."]
        p = Panel("footer-s" if small else "footer", W, H, " ".join(lines))
        count = 18 if small else 38
        pitch = (W - 60) / count
        fy = H - 46
        p.defs.append(f'<linearGradient id="bd" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#22104b"/><stop offset="1" stop-color="{C["mask0"]}"/></linearGradient>'
                      '<linearGradient id="fg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#c98a27"/><stop offset=".25" stop-color="#ffe3a0"/><stop offset="1" stop-color="#e0a63a"/></linearGradient>')
        notch = round(30 + pitch * (count * .32 // 1))
        p += (f'<path d="M14 .75H{W - 14}Q{W - .75} .75 {W - .75} 14V{H - 60}H{W - 22}V{H - 6}L{W - 27} {H - .75}H{n(notch + pitch - 1)}V{H - 34}H{n(notch + 1)}V{H - .75}H27L22 {H - 6}V{H - 60}H.75V14Q.75 .75 14 .75Z" '
              f'fill="url(#bd)" stroke="{C["trace"]}" stroke-width="1.5"/>')
        fingers, traces = "", []
        k = 0
        for i in range(count):
            x = 30 + i * pitch
            if abs(x - notch) < 1.5:
                continue
            fingers += f'<rect x="{n(x + pitch * .16)}" y="{fy}" width="{n(pitch * .68)}" height="40" rx="2" fill="url(#fg)"/>'
            traces.append((x + pitch / 2, k))
            k += 1
        for i, s in enumerate(lines):
            p.text(W / 2, 42 + i * 27, s, 21 if small else 22, "silk", "d", at="middle")
        d = [f"M{n(x)} {fy}V{fy - 14 - (j * 7 % 3) * 5}" for x, j in traces]
        p += f'<path d="{"".join(d)}" stroke="{C["trace2"]}" stroke-width="3" stroke-linecap="round"/>' + fingers
        p.rule("@keyframes fin{0%,9%,100%{opacity:0}3%{opacity:.9}}.fin{opacity:0;animation:fin 5s linear infinite}")
        for x, j in traces:
            p += f'<rect class="fin" x="{n(x - pitch * .34)}" y="{fy}" width="{n(pitch * .68)}" height="40" rx="2" fill="#fff" style="animation-delay:{(j * 11 % 37) * .135 - 5:.2f}s"/>'
        out.append(p.save())
    return out
