"""A hint only phones see: the skills table has a second column off screen. The wide version is an empty line."""
from .kit import C, OUT, Panel


def draw(_):
    p = Panel("swipe-s", 440, 44, "Swipe the table sideways for the second column")
    p += f'<rect x="1" y="1" width="438" height="42" rx="10" fill="{C["mask"]}" stroke="{C["trace"]}" stroke-width="1.5"/>'
    p.text(20, 27, "swipe the table sideways, there's more", 14.4, "silk")
    p.rule("@keyframes sw{0%{transform:translateX(-8px);opacity:0}35%,70%{opacity:1}100%{transform:translateX(8px);opacity:0}}.sw{animation:sw 1.6s ease-in-out infinite}")
    p += f'<path class="sw" d="M384 22H412M403 13L412 22L403 31" fill="none" stroke="{C["gold"]}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'
    size = p.save()
    (OUT / "swipe.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" width="880" height="1" viewBox="0 0 880 1"/>', encoding="utf-8", newline="\n")
    return [size]
