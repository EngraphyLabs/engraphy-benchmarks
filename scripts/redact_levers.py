#!/usr/bin/env python3
"""Write the committable subset of the lever A/B arms of LongMemEval runs.

    python scripts/redact_levers.py <harness>/runs results/levers \
        lme-oracle-n30-a lme-oracle-n30-b lme-s-pt10-a lme-s-pt10-b \
        --also lme-oracle-fix-asst-a:lme-oracle-n30-a lme-oracle-fix-asst-b:lme-oracle-n30-b

Each `<runs>/<run-id>/levers/<arm>/` becomes `<dest>/<run-id>/<arm>/`, through
`benchkit.redact.redact_offline_pass`: answers, verdicts, ids, timings and
manifests kept; the reader's notes (`reader_check`), judge reasoning and context
dropped. `--also SRC:DEST` writes the arms of run SRC under DEST's directory, so an
arm read from another run's store (the assistant-turns extractor) pairs with
DEST's baseline by question id; its manifest names its source run.

Operator identity is scrubbed as in `redact_longmemeval.py`, and every written file
is checked for quoted dataset questions.
"""

from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from benchkit import redact  # noqa: E402
from redact_longmemeval import scrub  # noqa: E402


# An absolute path on the operator's machine names its user folder. Every recorded
# path is cut to start at the harness's `runs` directory.
ABS_PATH = re.compile(r'[A-Za-z]:(?:\\\\|\\|/)[^"]*?(?=runs(?:\\\\|\\|/))')


def relative_paths(dest: pathlib.Path) -> int:
    total = 0
    for f in sorted(p for p in dest.rglob("*") if p.is_file()):
        text = f.read_text(encoding="utf-8")
        new, n = ABS_PATH.subn("", text)
        if n:
            f.write_text(new, encoding="utf-8", newline="\n")
            total += n
    return total


def main() -> int:
    ap = argparse.ArgumentParser(prog="redact_levers.py")
    ap.add_argument("runs", type=pathlib.Path)
    ap.add_argument("dest", type=pathlib.Path)
    ap.add_argument("run_ids", nargs="+")
    ap.add_argument("--also", nargs="*", default=[])
    ap.add_argument("--datasets", type=pathlib.Path)
    args = ap.parse_args()

    pairs = [(r, r) for r in args.run_ids] + [tuple(x.split(":", 1)) for x in args.also]
    questions: dict[str, dict] = {}
    for src, dst in pairs:
        levers = args.runs / src / "levers"
        manifest = json.loads((args.runs / src / "manifest.json").read_text(encoding="utf-8"))
        ds = (args.datasets or args.runs.parent / "datasets") / manifest["dataset"]["path"]
        for q in json.loads(ds.read_text(encoding="utf-8")):
            questions[q["question_id"]] = {"question": q["question"]}
        for arm in sorted(p for p in levers.iterdir() if p.is_dir()):
            out = args.dest / dst / arm.name
            print(src, arm.name, "->", out, redact.redact_offline_pass(arm, out))
    print(f"local paths made relative: {relative_paths(args.dest)}")
    print(f"operator identity occurrences replaced: {scrub(args.dest)}")
    hits = redact.check_clean(args.dest, questions)
    if hits:
        print(f"dataset questions quoted in {sorted(hits)}; do not commit")
        return 1
    print("clean: no dataset question is quoted in any written file")
    return 0


if __name__ == "__main__":
    sys.exit(main())
