#!/usr/bin/env python3
"""Paired comparison of lever A/B arms against a baseline, pooled over runs.

    python scripts/lever_compare.py --base b0 --arm con-prose \
        results/levers/lme-oracle-n30-a results/levers/lme-oracle-n30-b

Each positional directory holds one run's arms as subdirectories (`<dir>/<name>/
results.jsonl`). Rows pair by question id within a run; the runs are pooled.
LongMemEval abstention questions (id ending `_abs`) count inside their type and
also apart, as WEBSITE-FIGURES.md counts them. Significance is the exact two-sided
sign test on the questions whose verdict differs (McNemar). `--half test` keeps the
questions whose id hash is odd, the half no development step read
(`bench.lever_ab --slice`).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import pathlib
from collections import defaultdict


def load(path: pathlib.Path) -> dict[str, dict]:
    rows = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            r = json.loads(line)
            rows[r["question_id"]] = r
    return rows


def sign_test(up: int, down: int) -> float:
    m = up + down
    if not m:
        return 1.0
    k = min(up, down)
    return min(1.0, 2 * sum(math.comb(m, j) for j in range(k + 1)) / 2 ** m)


def keys(qid: str, row: dict) -> list[str]:
    out = ["overall", row.get("category") or "?"]
    if qid.endswith("_abs") or row.get("abstain_expected"):
        out.append("abstention")
    return out


def in_half(qid: str, half: str) -> bool:
    if half == "all":
        return True
    odd = int(hashlib.sha256(qid.encode("utf-8")).hexdigest()[-1], 16) % 2
    return odd == (1 if half == "test" else 0)


def compare(dirs: list[pathlib.Path], base: str, arm: str, half: str = "all") -> dict:
    t = defaultdict(lambda: {"n": 0, "base": 0, "arm": 0, "up": 0, "down": 0})
    for d in dirs:
        b, a = load(d / base / "results.jsonl"), load(d / arm / "results.jsonl")
        for qid in sorted(set(b) & set(a)):
            if not in_half(qid, half):
                continue
            bc, ac = bool(b[qid].get("correct")), bool(a[qid].get("correct"))
            for k in keys(qid, b[qid]):
                c = t[k]
                c["n"] += 1
                c["base"] += bc
                c["arm"] += ac
                c["up"] += ac and not bc
                c["down"] += bc and not ac
    for c in t.values():
        c["p"] = sign_test(c["up"], c["down"])
    return dict(t)


def table(t: dict, base: str, arm: str) -> str:
    order = ["overall"] + sorted(k for k in t if k not in ("overall", "abstention")) + \
        (["abstention"] if "abstention" in t else [])
    lines = [f"| category | n | {base} | {arm} | delta | up / down | p |",
             "|---|---|---|---|---|---|---|"]
    for k in order:
        c = t[k]
        b, a = 100 * c["base"] / c["n"], 100 * c["arm"] / c["n"]
        p = "<0.001" if c["p"] < 0.001 else f"{c['p']:.3f}"
        lines.append(f"| {k} | {c['n']} | {b:.1f} | {a:.1f} | {a - b:+.1f} | "
                     f"{c['up']} / {c['down']} | {p} |")
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(prog="lever_compare.py")
    ap.add_argument("dirs", nargs="+", type=pathlib.Path)
    ap.add_argument("--base", required=True)
    ap.add_argument("--arm", required=True, action="append")
    ap.add_argument("--half", default="all", choices=("all", "dev", "test"))
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    for arm in args.arm:
        t = compare(args.dirs, args.base, arm, args.half)
        if args.json:
            print(json.dumps({"base": args.base, "arm": arm, "half": args.half, "table": t}))
        else:
            print(f"\n### {arm} against {args.base} ({args.half} questions)\n")
            print(table(t, args.base, arm))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
