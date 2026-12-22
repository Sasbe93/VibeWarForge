#!/usr/bin/env python3
"""Selftest for tools/wc3/check_jass_calls.py including regression fixtures.

Run from the repository root:
  python3 tools/wc3/selftest_jass_calls.py
"""
from __future__ import annotations

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import check_jass_calls as CJC  # noqa: E402

ERRORS: list[str] = []


def need(cond: bool, msg: str) -> None:
    if not cond:
        ERRORS.append(msg)


def main() -> int:
    fx_dir = os.path.join(ROOT, "tests", "fixtures", "jass_calls")
    meta = json.load(open(os.path.join(fx_dir, "expected_cases.json"), encoding="utf-8"))
    for case in meta["cases"]:
        fp = os.path.join(fx_dir, case["file"])
        text = open(fp, encoding="utf-8").read()
        fails, _warns = CJC.check_jass_sources({case["file"]: text}, stock_decls=set())
        if case["expected"] == "FAIL":
            need(bool(fails), f"{case['file']} expected FAIL, got PASS")
            joined = "\n".join(fails)
            need(case["must_contain"] in joined, f"{case['file']} missing {case['must_contain']!r} in: {joined}")
        else:
            need(not fails, f"{case['file']} expected PASS, got FAIL: {fails}")

    # Synthetic header-vs-trigger drift test (editor regenerates war3map.j from war3map.wct).
    header = "function ReglsterUnit takes nothing returns nothing\nendfunction\n"
    trigger = "function InitTrig_Setup takes nothing returns nothing\n    call RegisterUnit()\nendfunction\n"
    fails_drift, _ = CJC.check_jass_sources(
        {"war3map.wct (header)": header, "war3map.wct (Setup)": trigger},
        stock_decls=set(),
        header_decls=CJC.extract_declarations(header),
        war3map_j_decls=set(),
    )
    need(
        any("did you mean 'ReglsterUnit'" in f for f in fails_drift),
        f"header lookalike drift check missed ReglsterUnit suggestion: {fails_drift}",
    )

    # Function present only in stale war3map.j, missing from war3map.wct header.
    fails_only_j, _ = CJC.check_jass_sources(
        {"war3map.wct (Setup)": "function InitTrig_Setup takes nothing returns nothing\n    call OnlyInJ()\nendfunction\n"},
        stock_decls=set(),
        header_decls=set(),
        war3map_j_decls={"OnlyInJ"},
    )
    need(
        any("jass_header_drift" in f and "OnlyInJ" in f for f in fails_only_j),
        f"header-only-in-war3map.j drift check failed: {fails_only_j}",
    )

    # Function reference via Filter(function ...) and ExecuteFunc("...")
    ref_src = (
        "function RealFilter takes nothing returns boolean\n    return true\nendfunction\n"
        "function Run takes nothing returns nothing\n"
        "    call Filter(function ReaIFilter)\n"
        '    call ExecuteFunc("MissingExec")\n'
        "endfunction\n"
    )
    fails_ref, _ = CJC.check_jass_sources({"ref.j": ref_src}, stock_decls={"Filter"})
    need(any("ReaIFilter" in f and "did you mean 'RealFilter'" in f for f in fails_ref), f"missed Filter lookalike: {fails_ref}")
    need(any("MissingExec" in f for f in fails_ref), f"missed ExecuteFunc target: {fails_ref}")

    for e in ERRORS:
        print("FAIL", e)
    print("JASS CALLS SELFTEST PASS" if not ERRORS else f"JASS CALLS SELFTEST FAIL ({len(ERRORS)})")
    return 1 if ERRORS else 0


if __name__ == "__main__":
    raise SystemExit(main())
