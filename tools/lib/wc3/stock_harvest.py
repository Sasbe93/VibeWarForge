#!/usr/bin/env python3
"""Derive WC3 harvest, lumber-only, gold-mine, and resource-return abilities from stock SLK data.

Reads external/wc3data/warpack-stock-data-0.0.1/data/units/abilitydata.slk (or $WC3_STOCK_DATA)
instead of maintaining hand-copied ability lists that can drift from Warcraft III.
"""
from __future__ import annotations

import os
import re
from functools import lru_cache

_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
_DEFAULT_STOCK = os.path.join(_ROOT, "external", "wc3data", "warpack-stock-data-0.0.1", "data")

GOLD_HARVEST_CODES = frozenset({"Ahar", "Aaha", "Awha"})
LUMBER_ONLY_CODES = frozenset({"Ahrl"})
GOLD_MINE_CODES = frozenset({"Agld", "Abgm", "Aegm"})
PLAYER_OWNED_MINE_CODES = frozenset({"Abgm", "Aegm"})
RETURN_CODES = frozenset({"Artn"})


def stock_data_dir() -> str:
    return os.environ.get("WC3_STOCK_DATA") or _DEFAULT_STOCK


def _read_slk_rows(path: str) -> list[dict[str, str]]:
    headers: dict[int, str] = {}
    rows: dict[int, dict[str, str]] = {}
    x: int | None = None
    y: int | None = None
    with open(path, encoding="latin1", errors="replace") as f:
        for line in f:
            if not line.startswith("C;"):
                continue
            xm = re.search(r";X(\d+)", line)
            ym = re.search(r";Y(\d+)", line)
            km = re.search(r";K(.*)", line.rstrip("\r\n"))
            if xm:
                x = int(xm.group(1))
            if ym:
                y = int(ym.group(1))
            if not km or x is None or y is None:
                continue
            val = km.group(1)
            if val.startswith('"') and val.endswith('"'):
                val = val[1:-1]
            if y == 1:
                headers[x] = val
            else:
                rows.setdefault(y, {})[headers.get(x, str(x))] = val
    return [rows[k] for k in sorted(rows)]


@lru_cache(maxsize=4)
def load_harvest_data(stock_dir: str | None = None) -> dict[str, object]:
    """Return derived ability sets from abilitydata.slk and unitabilities.slk.

    Keys:
      - source: 'slk' or 'fallback'
      - gold_harvest: sorted list of gold-harvesting ability IDs (e.g. Aaha, Ahar, ANha, Awha, Awh2)
      - lumber_only: sorted list of lumber-only ability IDs (e.g. Ahr2, Ahr3, Ahrl)
      - gold_mine: sorted list of gold-mine ability IDs (e.g. Abgm, Aegm, Agld)
      - player_owned_mine: sorted list of player-owned mine ability IDs (e.g. Abgm, Aegm)
      - return_gold: sorted list of return abilities accepting gold
      - return_lumber: sorted list of return abilities accepting lumber
      - worker_units: dict mapping stock unit ID -> list of gold_harvest abilities
      - lumber_only_units: dict mapping stock unit ID -> list of lumber_only abilities
      - mine_units: dict mapping stock unit ID -> list of gold_mine abilities
    """
    sdir = stock_dir or stock_data_dir()
    ab_path = os.path.join(sdir, "units", "abilitydata.slk")
    ua_path = os.path.join(sdir, "units", "unitabilities.slk")
    if not os.path.isfile(ab_path):
        # Minimal fallback only when stock SLK data is not installed; callers can inspect source == 'fallback'.
        return {
            "source": "fallback",
            "gold_harvest": ["ANha", "Aaha", "Ahar", "Awh2", "Awha"],
            "lumber_only": ["Ahr2", "Ahr3", "Ahrl"],
            "gold_mine": ["Abgm", "Aegm", "Agld"],
            "player_owned_mine": ["Abgm", "Aegm"],
            "return_gold": ["Argd", "Argl"],
            "return_lumber": ["Argl", "Arlm"],
            "worker_units": {"hpea": ["Ahar"], "opeo": ["Ahar"], "uaco": ["Aaha"], "ewsp": ["Awha"]},
            "lumber_only_units": {"ugho": ["Ahrl"]},
            "mine_units": {"ngol": ["Agld"], "ugol": ["Abgm"], "egol": ["Aegm"]},
        }

    gold_harvest: set[str] = set()
    lumber_only: set[str] = set()
    gold_mine: set[str] = set()
    player_owned_mine: set[str] = set()
    return_gold: set[str] = set()
    return_lumber: set[str] = set()

    for r in _read_slk_rows(ab_path):
        aid = r.get("alias", "")
        code = r.get("code", "")
        if not aid:
            continue
        if code in GOLD_HARVEST_CODES:
            gold_harvest.add(aid)
        if code in LUMBER_ONLY_CODES:
            lumber_only.add(aid)
        if code in GOLD_MINE_CODES:
            gold_mine.add(aid)
        if code in PLAYER_OWNED_MINE_CODES:
            player_owned_mine.add(aid)
        if code in RETURN_CODES:
            try:
                if float(r.get("DataA1", "0") or 0) > 0:
                    return_gold.add(aid)
            except ValueError:
                pass
            try:
                if float(r.get("DataB1", "0") or 0) > 0:
                    return_lumber.add(aid)
            except ValueError:
                pass

    worker_units: dict[str, list[str]] = {}
    lumber_only_units: dict[str, list[str]] = {}
    mine_units: dict[str, list[str]] = {}
    if os.path.isfile(ua_path):
        for r in _read_slk_rows(ua_path):
            uid = r.get("unitAbilID", "")
            abils = [a for a in (r.get("abilList", "") or "").split(",") if a and a != "_"]
            if not uid or not abils:
                continue
            gh = [a for a in abils if a in gold_harvest]
            lo = [a for a in abils if a in lumber_only]
            gm = [a for a in abils if a in gold_mine]
            if gh:
                worker_units[uid] = gh
            if lo and not gh:
                lumber_only_units[uid] = lo
            if gm:
                mine_units[uid] = gm

    return {
        "source": "slk",
        "gold_harvest": sorted(gold_harvest),
        "lumber_only": sorted(lumber_only),
        "gold_mine": sorted(gold_mine),
        "player_owned_mine": sorted(player_owned_mine),
        "return_gold": sorted(return_gold),
        "return_lumber": sorted(return_lumber),
        "worker_units": worker_units,
        "lumber_only_units": lumber_only_units,
        "mine_units": mine_units,
    }


def jass_abil_or(var: str, abils: list[str]) -> str:
    """Build JASS boolean expression: GetUnitAbilityLevel(var, 'A...') > 0 or ..."""
    return " or ".join(f"GetUnitAbilityLevel({var}, '{a}') > 0" for a in abils)
