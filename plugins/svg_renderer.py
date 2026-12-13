"""
plugins/svg_renderer.py
Lightweight North Indian diamond chart renderer (ASCII for Termux CLI + standalone SVG string).
"""
from __future__ import annotations

from typing import Any, Dict, List

BODY_ABBR: Dict[str, str] = {
    "Lagna": "Asc", "Sun": "Su", "Moon": "Mo", "Mars": "Ma",
    "Mercury": "Me", "Jupiter": "Ju", "Venus": "Ve",
    "Saturn": "Sa", "Rahu": "Ra", "Ketu": "Ke",
}

HOUSE_COORDS: Dict[int, tuple[int, int]] = {
    1: (200, 105), 2: (100, 50), 3: (48, 105),
    4: (105, 200), 5: (48, 295), 6: (100, 355),
    7: (200, 295), 8: (300, 355), 9: (352, 295),
    10: (295, 200), 11: (352, 105), 12: (300, 50),
}


def _house_labels(houses: Dict[str, Any], d1: Dict[str, Any]) -> Dict[int, str]:
    labels: Dict[int, str] = {}
    for h in range(1, 13):
        h_info = houses.get(str(h)) or {}
        s_num = h_info.get("sign_num", "")
        occs: List[str] = h_info.get("occupants") or []
        tokens: List[str] = []
        for p in occs:
            abbr = BODY_ABBR.get(p, p[:2])
            if (d1.get(p) or {}).get("retrograde"):
                abbr += "*"
            tokens.append(abbr)
        occ_str = " ".join(tokens)
        labels[h] = f"[{s_num}] {occ_str}".strip()
    return labels


def render_ascii_north_indian(labels: Dict[int, str]) -> str:
    def c(h: int, width: int = 15) -> str:
        return labels.get(h, "").center(width)[:width]

    lines = [
        "+-------------------------------+-------------------------------+",
        f"| \\ {c(2, 15)} / \\ {c(12, 15)} / |",
        "|  \\               /   \\               /  |",
        f"|{c(3, 11)}\\ / {c(1, 15)} \\ /{c(11, 11)}|",
        "|    \\           /       \\           /    |",
        f"|  {c(4, 15)}   X   {c(10, 15)}  |",
        "|    /           \\       /           \\    |",
        f"|{c(5, 11)}/ \\ {c(7, 15)} / \\{c(9, 11)}|",
        "|  /               \\   /               \\  |",
        f"| / {c(6, 15)} \\ / {c(8, 15)} \\ |",
        "+-------------------------------+-------------------------------+",
    ]
    return "\n".join(lines)


def render_svg_north_indian(labels: Dict[int, str]) -> str:
    text_elements: List[str] = []
    for h, (x, y) in HOUSE_COORDS.items():
        raw = labels.get(h, "")
        parts = raw.split(" ", 1)
        sign_tag = parts[0] if parts else ""
        planets_tag = parts[1] if len(parts) > 1 else ""
        text_elements.append(
            f'<text x="{x}" y="{y - 6}" font-size="11" font-weight="bold" '
            f'text-anchor="middle" fill="#b45309">{sign_tag}</text>'
        )
        if planets_tag:
            text_elements.append(
                f'<text x="{x}" y="{y + 10}" font-size="11" '
                f'text-anchor="middle" fill="#1e293b">{planets_tag}</text>'
            )
    texts_joined = "\n  ".join(text_elements)
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400" width="400" height="400">\n'
        '  <rect x="4" y="4" width="392" height="392" fill="#fffbeb" stroke="#78350f" stroke-width="2"/>\n'
        '  <line x1="4" y1="4" x2="396" y2="396" stroke="#78350f" stroke-width="1.5"/>\n'
        '  <line x1="396" y1="4" x2="4" y2="396" stroke="#78350f" stroke-width="1.5"/>\n'
        '  <polygon points="200,4 396,200 200,396 4,200" fill="none" stroke="#78350f" stroke-width="1.5"/>\n'
        f'  {texts_joined}\n'
        '</svg>'
    )


def run(packet: Dict[str, Any]) -> Dict[str, Any]:
    houses = packet.get("houses") or {}
    d1 = packet.get("D1") or {}
    labels = _house_labels(houses, d1)
    return {
        "status": "ok",
        "ascii_north_indian": render_ascii_north_indian(labels),
        "svg_north_indian": render_svg_north_indian(labels),
    }
