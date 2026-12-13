"""
plugins/numerology.py
Chaldean Numerology calculator (Psychic / Mulank, Destiny / Bhagyank, Name Number).
Consumes `packet["birth_meta"]` directly.
"""
from __future__ import annotations

from datetime import datetime
from typing import Any, Dict

CHALDEAN_MAP: Dict[str, int] = {
    "A": 1, "I": 1, "J": 1, "Q": 1, "Y": 1,
    "B": 2, "K": 2, "R": 2,
    "C": 3, "G": 3, "L": 3, "S": 3,
    "D": 4, "M": 4, "T": 4,
    "E": 5, "H": 5, "N": 5, "X": 5,
    "U": 6, "V": 6, "W": 6,
    "O": 7, "Z": 7,
    "F": 8, "P": 8,
}

NUMBER_PLANET: Dict[int, str] = {
    1: "Sun", 2: "Moon", 3: "Jupiter", 4: "Rahu", 5: "Mercury",
    6: "Venus", 7: "Ketu", 8: "Saturn", 9: "Mars",
}


def _reduce_number(n: int, preserve_master: bool = False) -> int:
    val = abs(int(n))
    while val > 9:
        if preserve_master and val in (11, 22, 33):
            return val
        val = sum(int(d) for d in str(val))
    return val


def _chaldean_name_score(name: str) -> Dict[str, Any]:
    cleaned = "".join(ch for ch in name.upper() if ch in CHALDEAN_MAP)
    if not cleaned:
        return {"compound": 0, "root": 0, "planet": ""}
    compound = sum(CHALDEAN_MAP[ch] for ch in cleaned)
    root = _reduce_number(compound, preserve_master=False)
    return {
        "compound": compound,
        "root": root,
        "planet": NUMBER_PLANET.get(root, ""),
    }


def run(packet: Dict[str, Any]) -> Dict[str, Any]:
    meta = packet.get("birth_meta") or {}
    dt_str = str(meta.get("datetime") or "").strip()
    name_str = str(meta.get("name") or "").strip()
    if not dt_str:
        return {"status": "skipped", "reason": "missing birth_meta.datetime"}

    dt = datetime.fromisoformat(dt_str)
    psychic_root = _reduce_number(dt.day)
    full_digits = f"{dt.year:04d}{dt.month:02d}{dt.day:02d}"
    destiny_compound = sum(int(d) for d in full_digits)
    destiny_root = _reduce_number(destiny_compound)
    name_info = _chaldean_name_score(name_str)

    return {
        "status": "ok",
        "psychic_number": psychic_root,
        "psychic_planet": NUMBER_PLANET.get(psychic_root, ""),
        "destiny_compound": destiny_compound,
        "destiny_number": destiny_root,
        "destiny_planet": NUMBER_PLANET.get(destiny_root, ""),
        "chaldean_name": name_info,
    }
