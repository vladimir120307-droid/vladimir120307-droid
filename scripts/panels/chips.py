# © Cyber_Lord. All rights reserved, see LICENSE. https://github.com/vladimir120307-droid
"""Small things that sit in the text: buttons, menu links, colour dots."""
from .kit import C, OUT, Panel, n, width

BUTTONS = [("email", "Email me", "white"), ("upwork", "Hire me on Upwork", "green")]
MENU = [("break", "Hacking", "red"), ("build", "Development", "green"), ("cars", "Cars", None), ("demos", "Live demos", None), ("skills", "Skills", None),
        ("stack", "Tech stack", None), ("projects", "Projects", None), ("activity", "Activity", None)]
BADGES = [("automotive", "Automotive", "Pro", "red"), ("reversing", "Reverse Engineering", "Binary Wizard", "red"), ("firmware", "Embedded Firmware", "RTOS", "green"), ("quant", "Quant & HFT", "Production", "white"), ("value", "Projects", "500K+", "green")]
LEGEND = [("apart", "I take it apart", "red"), ("built", "I build it", "green"), ("measured", "I measure and compute it", "white"), ("private", "Private repository, ask me about it", None)]
HEADS = {"red": ["Automotive ECU & Tuning", "Reverse Engineering & Binary", "Security & Compliance", "ECU Tuning & Flashing", "Firmware Reversing", "Automotive Protocols"],
         "white": ["Algorithmic Trading & HFT", "AI / ML / Data Science", "Computer & Machine Vision", "Math, Statistics & Simulation", "Wireless & Sensing", "Audio & DSP", "Machine Vision for the Line",
                   "Engines That Count Nanoseconds"],
         "green": ["Embedded & IoT", "Blockchain & DeFi", "Full-Stack & Mobile", "DevOps & Infrastructure", "3D, CAD & Geometry", "Industrial & PLC", "Desktop & Windows", "Systems & Performance",
                   "Bots, Scraping & Integrations", "Connected Devices"]}
MIDDLE = {"ECU Tuning & Flashing", "Firmware Reversing", "Automotive Protocols", "Machine Vision for the Line", "Connected Devices", "Engines That Count Nanoseconds"}


def slug(t):
    return "-".join("".join(c if c.isalnum() else " " for c in t.lower()).split())


def head(name, c):
    """The black strip on top of a card. Seven units of air above it: a table cell has less room on top than at the sides."""
    W, H, air, size = 390, 48, 7, 21
    w, p = width(name, size, "l"), Panel(f"h-{slug(name)}", W, H, name)
    p += f'<g transform="translate(0 {air})">'
    p.space(stars=.8, clouds=False, rx=9)
    x = (W - w - 26) / 2 if name in MIDDLE else 18
    if name in MIDDLE and x > 50:
        p.hair(f"M18 24H{n(x - 15)}", .2)
        p.dot(18, 24, "white", 1)
    p.dot(x + 4, 24, c, 3.6)
    p.text(x + 26, 31.2, name, size, "ink", "l")
    if x + w + 41 < W - 32:
        p.hair(f"M{n(x + w + 41)} 24H{W - 18}", .2)
        p.dot(W - 18, 24, "white", 1)
    p += "</g>"
    p.h = H + air
    return p.save()


def draw(_):
    out = []
    for key, label, c in BUTTONS:
        w = round(width(label, 17, "r", 5) + 74)
        p = Panel(f"chip-{key}", w, 46, label)
        solid = c == "white"
        p += f'<rect x=".75" y=".75" width="{w - 1.5}" height="44.5" rx="22.2" fill="{"#fff" if solid else C["bg"]}" stroke="{"#c6ccd4" if solid else "#fff"}" stroke-opacity="{1 if solid else .4}" stroke-width="1.5"/>'
        p.dot(27, 23, "green", 3.4)
        p.text(44, 28.9, label, 17, "#000" if solid else "ink", "r", track=5)
        out.append(p.save())
    for key, label, c in MENU:
        w = round(width(label.upper(), 12, "m", 90) + (44 if c else 30))
        p = Panel(f"chip-{key}", w, 34, label)
        p += f'<rect x=".5" y=".5" width="{w - 1}" height="33" rx="16.5" fill="{C["bg"]}" stroke="#fff" stroke-opacity=".24"/>'
        if c:
            p.dot(17, 17, c, 2.8)
        p.caps(29 if c else 15, 21.3, label, 12, "ink")
        out.append(p.save())
    for key, label, value, c in BADGES:
        a, b = width(label, 14.5, "r"), width(value, 14.5, "r")
        w = round(a + b + 66)
        p = Panel(f"badge-{key}", w, 36, f"{label}: {value}")
        p += f'<rect x=".5" y=".5" width="{w - 1}" height="35" rx="8" fill="{C["bg"]}" stroke="#fff" stroke-opacity=".20"/><path d="M{n(a + 27)} 9V27" stroke="#fff" stroke-opacity=".20"/>'
        p.text(15, 23, label, 14.5, "ink2")
        p.dot(a + 41, 18, c, 2.6)
        p.text(a + 52, 23, value, 14.5, "ink")
        out.append(p.save())
    out += [head(name, c) for c, names in HEADS.items() for name in names]
    lock = '<rect x="2" y="7" width="10" height="7.6" rx="1.8"/><path d="M4.2 7V4.8a2.8 2.8 0 0 1 5.6 0V7"/></g>'
    for key, label, c in LEGEND:
        w = round(width(label, 14.5, "r") + 48)
        p = Panel(f"legend-{key}", w, 36, label)
        p += f'<rect x=".5" y=".5" width="{w - 1}" height="35" rx="8" fill="{C["bg"]}" stroke="#fff" stroke-opacity=".20"/>'
        if c:
            p.dot(18, 18, c, 3)
        else:
            p += f'<g transform="translate(11 9.4)" fill="none" stroke="{C["ink2"]}" stroke-width="1.4">{lock}'
        p.text(33, 23, label, 14.5, "ink")
        out.append(p.save())
    p = Panel("lock", 14, 16, "private")          # readable on a white page and on a black one
    p += '<g fill="none" stroke="#8b949e" stroke-width="1.5"><rect x="2" y="7" width="10" height="7.6" rx="1.8"/><path d="M4.2 7V4.8a2.8 2.8 0 0 1 5.6 0V7"/></g>'
    out.append(p.save())
    for c in ("green", "white"):
        p = Panel(f"dot-{c}", 24, 24, "")
        p += f'<circle cx="12" cy="12" r="11.5" fill="{C["bg"]}" stroke="#fff" stroke-opacity=".28"/>'
        p.dot(12, 12, c, 3.4)
        out.append(p.save())
    return out
