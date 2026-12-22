#!/usr/bin/env python3
"""check_jass_calls: verify every called JASS function is declared with the exact name.

Catches case mismatches, I-vs-l / O-vs-0 lookalikes, typos, and header/trigger drift
where a trigger in war3map.wct calls a function present only in a stale war3map.j
(which breaks when the Warcraft III World Editor regenerates war3map.j).

Usage:
  python3 tools/wc3/check_jass_calls.py MAP.w3x [--headers-dir DIR] [--strict-headers] [--strict-wct] [--emit-reports]
  python3 tools/wc3/check_jass_calls.py SCRIPT.j  [--headers-dir DIR] [--strict-headers] [--emit-reports]
"""
from __future__ import annotations

import argparse
import difflib
import os
import re
import struct
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.abspath(os.path.join(_HERE, "..", ".."))
for _p in (_HERE, os.path.join(_ROOT, "tools", "lib", "wc3")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

JASS_KEYWORDS = {
    "if", "elseif", "else", "endif", "then", "loop", "endloop", "exitwhen",
    "call", "set", "return", "returns", "takes", "local", "globals", "endglobals",
    "function", "endfunction", "constant", "native", "array", "type", "extends",
    "not", "and", "or", "debug", "nothing", "true", "false", "null",
}

_DECL_RE = re.compile(r"^\s*(?:constant\s+)?(?:function|native)\s+([A-Za-z_]\w*)\b")
_CALL_STMT_RE = re.compile(r"\bcall\s+([A-Za-z_]\w*)\s*\(")
_EXPR_CALL_RE = re.compile(r"(?<![A-Za-z0-9_.])([A-Za-z_]\w*)\s*\(")
_FUNC_REF_RE = re.compile(r"\bfunction\s+([A-Za-z_]\w*)\b")
_EXEC_FUNC_RE = re.compile(r'\bExecuteFunc\s*\(\s*"([A-Za-z_]\w*)"\s*\)')
_LOOKALIKE_TRANS = str.maketrans({"I": "|", "l": "|", "1": "|", "O": "0"})


def strip_jass_comments_and_strings(text: str) -> tuple[str, list[tuple[int, str]]]:
    """Strip // comments, string literals, and rawcodes while preserving line numbers.

    Returns (cleaned_text, exec_func_calls) where exec_func_calls holds static
    ExecuteFunc("LiteralName") references as (lineno, name).
    """
    exec_calls: list[tuple[int, str]] = []
    for idx, line in enumerate(text.splitlines(), 1):
        code_part = line.split("//", 1)[0]
        for m in _EXEC_FUNC_RE.finditer(code_part):
            exec_calls.append((idx, m.group(1)))

    out: list[str] = []
    i = 0
    n = len(text)
    while i < n:
        ch = text[i]
        # Line comment
        if ch == "/" and i + 1 < n and text[i + 1] == "/":
            while i < n and text[i] != "\n":
                i += 1
            continue
        # Double-quoted string literal
        if ch == '"':
            out.append(" ")
            i += 1
            while i < n:
                if text[i] == "\\" and i + 1 < n:
                    if text[i + 1] == "\n":
                        out.append("\n")
                    i += 2
                    continue
                if text[i] == '"':
                    i += 1
                    break
                if text[i] == "\n":
                    out.append("\n")
                i += 1
            out.append(" ")
            continue
        # Single-quoted rawcode literal
        if ch == "'":
            out.append(" ")
            i += 1
            while i < n and text[i] != "'" and text[i] != "\n":
                i += 1
            if i < n and text[i] == "'":
                i += 1
            out.append(" ")
            continue
        out.append(ch)
        i += 1
    return "".join(out), exec_calls


def extract_declarations(text: str) -> set[str]:
    cleaned, _ = strip_jass_comments_and_strings(text)
    decls: set[str] = set()
    for line in cleaned.splitlines():
        m = _DECL_RE.match(line)
        if m:
            decls.add(m.group(1))
    return decls


def extract_calls(text: str) -> list[tuple[int, str]]:
    cleaned, exec_calls = strip_jass_comments_and_strings(text)
    calls: list[tuple[int, str]] = list(exec_calls)
    for lineno, line in enumerate(cleaned.splitlines(), 1):
        s = line.strip()
        if not s:
            continue
        if _DECL_RE.match(line):
            continue
        for m in _CALL_STMT_RE.finditer(line):
            name = m.group(1)
            if name not in JASS_KEYWORDS:
                calls.append((lineno, name))
        for m in _FUNC_REF_RE.finditer(line):
            name = m.group(1)
            if name not in JASS_KEYWORDS:
                calls.append((lineno, name))
        for m in _EXPR_CALL_RE.finditer(line):
            name = m.group(1)
            if name in JASS_KEYWORDS:
                continue
            calls.append((lineno, name))
    # Deduplicate same (lineno, name) while preserving order.
    seen = set()
    uniq: list[tuple[int, str]] = []
    for item in calls:
        if item not in seen:
            seen.add(item)
            uniq.append(item)
    return uniq


def _lookalike_key(name: str) -> str:
    return name.translate(_LOOKALIKE_TRANS)


def suggest_matches(missing: str, declared: set[str], limit: int = 3) -> list[str]:
    if not declared:
        return []
    hits: list[str] = []
    low = missing.lower()
    look = _lookalike_key(missing)
    look_low = look.lower()
    for cand in sorted(declared):
        if cand == missing:
            continue
        if cand.lower() == low or _lookalike_key(cand) == look or _lookalike_key(cand).lower() == look_low:
            if cand not in hits:
                hits.append(cand)
    if len(hits) < limit:
        for cand in difflib.get_close_matches(missing, sorted(declared), n=limit, cutoff=0.72):
            if cand != missing and cand not in hits:
                hits.append(cand)
    return hits[:limit]


def _format_suggestion(missing: str, declared: set[str]) -> str:
    matches = suggest_matches(missing, declared)
    if not matches:
        return ""
    if len(matches) == 1:
        return f" (did you mean '{matches[0]}'?)"
    return " (did you mean " + ", ".join(f"'{m}'" for m in matches) + "?)"


def load_stock_declarations(headers_dir: str | None = None) -> tuple[set[str], list[str]]:
    base = (headers_dir or os.environ.get("JASS_HEADERS") or os.path.join(_ROOT, "external", "jass")).rstrip("/")
    decls: set[str] = set()
    loaded: list[str] = []
    for fn in ("common.j", "Blizzard.j"):
        fp = os.path.join(base, fn)
        if os.path.isfile(fp):
            text = open(fp, encoding="utf-8", errors="replace").read()
            decls |= extract_declarations(text)
            loaded.append(fn)
    return decls, loaded


def parse_wct(data: bytes) -> tuple[str, list[str]]:
    """Parse war3map.wct v1 -> (header_custom_script, [trigger_custom_texts])."""
    p = 0
    ver = struct.unpack_from("<i", data, p)[0]
    p += 4
    if ver != 1:
        raise ValueError(f"unsupported war3map.wct version {ver}")
    end = data.index(b"\0", p)
    p = end + 1  # map comment
    hlen = struct.unpack_from("<i", data, p)[0]
    p += 4
    header = data[p : p + hlen].rstrip(b"\0").decode("utf-8", "replace") if hlen > 0 else ""
    p += max(hlen, 0)
    ntrig = struct.unpack_from("<i", data, p)[0]
    p += 4
    trigs: list[str] = []
    for _ in range(ntrig):
        tlen = struct.unpack_from("<i", data, p)[0]
        p += 4
        txt = data[p : p + tlen].rstrip(b"\0").decode("utf-8", "replace") if tlen > 0 else ""
        p += max(tlen, 0)
        trigs.append(txt)
    return header, trigs


def parse_wtg_trigger_names(data: bytes) -> list[str]:
    """Best-effort trigger names from war3map.wtg v7."""
    try:
        p = 4
        def I_() -> int:
            nonlocal p
            v = struct.unpack_from("<i", data, p)[0]
            p += 4
            return v
        def S_() -> str:
            nonlocal p
            e = data.index(b"\0", p)
            v = data[p:e].decode("utf-8", "replace")
            p = e + 1
            return v
        _ver = I_()
        nc = I_()
        for _ in range(nc):
            I_(); S_(); I_()
        I_()
        nv = I_()
        for _ in range(nv):
            S_(); S_(); I_(); I_(); I_(); I_(); S_()
        ntr = I_()
        names = []
        for _ in range(ntr):
            nm = S_()
            S_(); I_(); I_(); I_(); I_(); I_(); I_()
            na = I_()
            if na:
                return []
            names.append(nm)
        return names
    except Exception:
        return []


def check_jass_sources(
    sources: dict[str, str],
    stock_decls: set[str],
    header_decls: set[str] | None = None,
    war3map_j_decls: set[str] | None = None,
) -> tuple[list[str], list[str]]:
    """Verify calls in *sources* (label -> JASS text). Returns (fails, warns)."""
    fails: list[str] = []
    warns: list[str] = []
    local_decls: set[str] = set()
    for text in sources.values():
        local_decls |= extract_declarations(text)
    valid_decls = set(stock_decls) | (set(header_decls) if header_decls is not None else local_decls)
    if header_decls is not None:
        valid_decls |= local_decls

    all_known = set(valid_decls) | (set(war3map_j_decls) if war3map_j_decls else set())
    seen_issues: set[tuple[str, str]] = set()

    for label, text in sources.items():
        for lineno, name in extract_calls(text):
            if name in valid_decls:
                continue
            key = (label, name)
            if key in seen_issues:
                continue
            seen_issues.add(key)
            if war3map_j_decls is not None and name in war3map_j_decls:
                fails.append(
                    f"jass_header_drift: call to '{name}' in {label}:{lineno} is missing from "
                    f"war3map.wct header custom script (present only in war3map.j; editor regeneration will break it)"
                )
            else:
                hint = _format_suggestion(name, all_known)
                fails.append(
                    f"jass_call_undeclared: call to '{name}' in {label}:{lineno} is not declared{hint}"
                )
    return fails, warns


_WE_GENERATED_SKIP = {
    "main", "config", "CreateAllUnits", "InitCustomPlayerSlots", "InitCustomTeams",
    "InitAllyPriorities", "InitGlobals", "InitCustomTriggers", "RunInitializationTriggers",
    "InitSounds", "CreateRegions", "CreateCameras", "InitUpgrades", "InitTechTree", "CreateAllItems",
}


def check_path(
    path: str,
    headers_dir: str | None = None,
    strict_headers: bool = False,
    strict_wct: bool = False,
) -> tuple[list[str], list[str]]:
    stock_decls, loaded = load_stock_declarations(headers_dir)
    warns: list[str] = []
    fails: list[str] = []
    if len(loaded) < 2:
        msg = f"stock JASS headers incomplete (loaded: {loaded or 'none'}; checked JASS_HEADERS/external/jass)"
        if strict_headers:
            fails.append(msg)
        else:
            warns.append(msg + " — skipping stock-only validation")

    if path.lower().endswith(".j"):
        text = open(path, encoding="utf-8", errors="replace").read()
        decls_n = len(extract_declarations(text))
        calls_n = len(extract_calls(text))
        if decls_n == 0 and calls_n == 0:
            fails.append("jass_empty_script: 0 declarations and 0 calls inspected")
            return fails, warns
        f2, w2 = check_jass_sources({os.path.basename(path): text}, stock_decls)
        return fails + f2, warns + w2

    from mpqread import MPQ
    mpq = MPQ(open(path, "rb").read())
    j_bytes = mpq.read("war3map.j")
    j_text = j_bytes.decode("utf-8", "replace") if j_bytes else ""
    j_decls = extract_declarations(j_text)

    wct_bytes = mpq.read("war3map.wct")
    if wct_bytes:
        try:
            header, trigs = parse_wct(wct_bytes)
        except Exception as e:
            fails.append(f"jass_wct_parse: could not parse war3map.wct: {e}")
            header, trigs = "", []
        if header.strip() or any(t.strip() for t in trigs):
            wtg_bytes = mpq.read("war3map.wtg")
            tnames = parse_wtg_trigger_names(wtg_bytes) if wtg_bytes else []
            sources: dict[str, str] = {}
            if header.strip():
                sources["war3map.wct (header)"] = header
            for idx, txt in enumerate(trigs):
                if txt.strip():
                    lbl = tnames[idx] if idx < len(tnames) and tnames[idx] else f"trigger #{idx + 1}"
                    sources[f"war3map.wct ({lbl})"] = txt
            h_decls = extract_declarations(header)
            f2, w2 = check_jass_sources(sources, stock_decls, header_decls=h_decls, war3map_j_decls=j_decls)
            fails += f2
            warns += w2
            # Reverse drift check: custom calls/functions present in war3map.j but missing from war3map.wct
            # (catches stale wtg/wct left behind when an injector edits war3map.j only).
            if j_text:
                wct_decls = set(h_decls)
                for txt in trigs:
                    wct_decls |= extract_declarations(txt)
                all_wct_known = set(stock_decls) | wct_decls | _WE_GENERATED_SKIP
                missing_in_wct = sorted({
                    name for _, name in extract_calls(j_text)
                    if name in j_decls and name not in all_wct_known and not name.startswith("InitTrig_")
                })
                if missing_in_wct:
                    sample = ", ".join(missing_in_wct[:8])
                    extra = f" (+{len(missing_in_wct) - 8} more)" if len(missing_in_wct) > 8 else ""
                    fails.append(
                        f"jass_j_wct_drift: war3map.j calls {len(missing_in_wct)} function(s) missing from "
                        f"war3map.wct (stale wtg/wct; editor regeneration will break compile): {sample}{extra}"
                    )
            return fails, warns

    if j_text:
        custom_j = [d for d in j_decls if d not in stock_decls and d not in _WE_GENERATED_SKIP and not d.startswith("InitTrig_")]
        if custom_j:
            msg = (
                f"jass_wct_empty: war3map.wct has no custom scripts while war3map.j defines "
                f"{len(custom_j)} custom function(s) (editor regeneration would drop them)"
            )
            if strict_wct:
                fails.append(msg)
            else:
                warns.append(msg)
        if not j_decls and not extract_calls(j_text):
            fails.append("jass_empty_script: war3map.j has 0 declarations and 0 calls inspected")
            return fails, warns
        f2, w2 = check_jass_sources({"war3map.j": j_text}, stock_decls)
        fails += f2
        warns += w2
    else:
        fails.append("jass_missing: neither war3map.wct custom scripts nor war3map.j found")
    return fails, warns


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Verify JASS function calls match exact case-sensitive declarations.")
    ap.add_argument("target", help="Path to .w3x map or standalone .j script")
    ap.add_argument("--headers-dir", default=None, help="Directory with common.j and Blizzard.j")
    ap.add_argument("--strict-headers", action="store_true", help="FAIL if stock JASS headers are missing")
    ap.add_argument("--strict-wct", action="store_true", help="FAIL if war3map.wct is empty while war3map.j has custom functions")
    ap.add_argument("--emit-reports", action="store_true", help="Emit sanitized feedback reports on FAIL")
    args = ap.parse_args(argv)

    fails, warns = check_path(args.target, headers_dir=args.headers_dir, strict_headers=args.strict_headers, strict_wct=args.strict_wct)
    for w in warns:
        print("WARN", w)
    for f in fails:
        print("FAIL", f)

    if fails and args.emit_reports:
        fb_dir = os.path.join(_ROOT, "tools", "feedback")
        if fb_dir not in sys.path:
            sys.path.insert(0, fb_dir)
        try:
            import report as FB_R
            FB_R.emit_from_failures([("check_jass_calls", msg) for msg in fails], severity="map-does-not-start")
        except Exception:
            pass

    print(f"RESULT check_jass_calls: {'PASS' if not fails else 'FAIL'} ({len(fails)} FAIL, {len(warns)} WARN)")
    return 1 if fails else 0


if __name__ == "__main__":
    raise SystemExit(main())
