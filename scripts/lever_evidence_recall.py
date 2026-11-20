"""Evidence-session recall of the saved S envelopes against the multi-key envelopes.

    python scripts/lever_evidence_recall.py <harness checkout>

For each question, counts the envelope memories whose quoted source turns come from one
of the dataset's answer sessions, and the share of answer sessions reached. Reads only
local files; nothing is written.
"""
import os
import sys

os.chdir(sys.argv[1])
import json
sys.path.insert(0, ".")
from bench.lever_transforms import SOURCE_MARK, _TURN_SPLIT, _ROLE
runs = "runs"
tot = {"base": [0, 0], "mk": [0, 0]}
for r in "ab":
    man = json.load(open(f"{runs}/lme-s-pt10-{r}/manifest.json", encoding="utf-8"))
    data = json.load(open(f"datasets/{man['dataset']['path']}", encoding="utf-8"))
    Q = {q["question_id"]: q for q in data}
    def ev_hits(qid, env):
        q = Q[qid]; ans = set(q["answer_session_ids"])
        idx = {}
        for sid, sess in zip(q["haystack_session_ids"], q["haystack_sessions"]):
            for t in sess:
                c = (t.get("content") or "").strip()
                if c: idx.setdefault(c, set()).add(sid)
        hit_sessions = set(); n_ev = 0
        for it in env["results"]:
            body = it["node"].get("body") or ""
            if SOURCE_MARK not in body: continue
            s = set()
            for t in _TURN_SPLIT.split(body.split(SOURCE_MARK, 1)[1].strip()):
                c = _ROLE.sub("", t.strip()).strip()
                s |= idx.get(c, set())
            if s & ans: n_ev += 1; hit_sessions |= (s & ans)
        return n_ev, len(hit_sessions) / max(1, len(ans))
    base = {}
    for l in open(f"{runs}/lme-s-pt10-{r}/envelopes.jsonl", encoding="utf-8"):
        d = json.loads(l)
        if "conversational" in d["arm"] and "k25" in d["arm"]: base[d["question_id"]] = d["envelope"]
    for l in open(f"{runs}/lme-s-pt10-{r}/envelopes-multikey.jsonl", encoding="utf-8"):
        d = json.loads(l); q = d["question_id"]
        for k, env in (("base", base[q]), ("mk", d["envelope"])):
            n, rec = ev_hits(q, env); tot[k][0] += n; tot[k][1] += rec
for k, (n, rec) in tot.items():
    print(k, "evidence memories per question", round(n / 120, 2), "evidence-session recall", round(rec / 120, 3))
