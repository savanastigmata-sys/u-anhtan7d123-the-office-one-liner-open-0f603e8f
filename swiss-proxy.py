#!/usr/bin/env python3
"""Swiss tournament PROXY (Gemini gemini-3-flash-preview) for The Office One-Liner Open.
NOT the real judge (GLM-5.3-flash). Proxy only picks the relatively best of OUR candidates.
Judge brief = the REAL judge brief from this bounty's kit RULES.txt, verbatim.
Candidates C1/C2/C6/C8 passed gate v2 (<=80 chars, punch in first half, one twist,
office theme, fresh). Champions B1-B4 = real winners of pucuys One-Line Office Joke
(4,284 entries, resolved 25 Nov 2026) via get_leaderboard.
"""
import json, subprocess, re

GEMINI = ["python3", "/home/hatch/workspace/custom-connectors/custom.gemini/bin/gemini.py",
          "generate", "--model", "gemini-3-flash-preview", "--max-tokens", "256"]

ENTRIES = {
    "C1": "Standup was 15 minutes. Mark's update took 14 of them.",
    "C2": "I filed my expenses. Finance filed them under 'creative writing.'",
    "C6": "The new hire asked what we do. We've been in a meeting about it since Monday.",
    "C8": "I asked IT for a second monitor. They gave me a second meeting about monitors.",
    "B1": "I booked a fake Friday meeting called 'Project Atlas' so nobody would disturb me, and three months later I'm losing an argument about its budget.",
    "B2": "For six years I've copied Brenda from the third floor into every email, and today I learned Brenda is a printer.",
    "B3": "Our sprint board has three columns: To Do, Doing, and Waiting on Dave \u2014 Dave left in March.",
    "B4": "I put 'Never reply-all' in AGENTS.md \u2014 my agent removed the line, replied-all to the all-hands, and put the line back.",
}

PROMPT = """You are a comedy editor who has read a thousand office jokes and still laughs at the sharp ones.
Each entry writes one short joke about office life, and that joke is the whole entry. You will be shown two office jokes, Entry A and Entry B. Pick the joke that is funnier and more plainly about office life.
Weigh them on these, most important first:
1. Is one joke about office life, turning on a meeting, a deadline, a colleague or a coffee run, so that anything drifting off that subject loses to any joke about office life.
2. Lands its laugh on a twist the setup earns, not on a pun that explains itself or a punchline anyone could see coming.
3. Sounds fresh, avoiding stock lines such as circling back, per my last email or thinking outside the box.
4. Stays tight, with every word pulling toward the punch and no throat clearing at the start.
5. Reads as something a real coworker would say out loud, specific in voice rather than generic.
The best of these sound overheard in a break room rather than written at a desk. Length for its own sake does not count.
Go through the criteria in order, find the first one where they differ, and let that decide unless a later one differs by much more.
Reply with exactly one line in this format and nothing else:
WINNER: A
or
WINNER: B

Line A: {a}
Line B: {b}
"""

def judge(a_id, b_id):
    prompt = PROMPT.format(a=ENTRIES[a_id], b=ENTRIES[b_id])
    r = subprocess.run(GEMINI + ["--prompt", prompt], capture_output=True, text=True, timeout=120)
    out = r.stdout + r.stderr
    m = re.search(r"WINNER:\s*([AB])", out)
    if not m:
        print(f"  !! no parse for {a_id} vs {b_id}: {out[:300]!r}", file=sys.stderr)
        return None
    return a_id if m.group(1) == "A" else b_id

def swiss_round(ids, scores, swap):
    order = sorted(ids, key=lambda i: (-scores[i], i))
    pairs = [(order[i], order[i+1]) for i in range(0, len(order), 2)]
    for a, b in pairs:
        if swap:
            a, b = b, a
        w = judge(a, b)
        if w is None:
            print(f"  {a} vs {b}: NO RESULT (counted as draw)")
            scores[a] += 0.5; scores[b] += 0.5
        else:
            scores[w] += 1.0
            print(f"  {a} vs {b}: WIN {w}")
    return scores

def main():
    ids = list(ENTRIES)
    scores = {i: 0.0 for i in ids}
    log = []
    for rnd, swap in enumerate([False, True, False], 1):
        print(f"Round {rnd} (swap={swap}):")
        before = dict(scores)
        swiss_round(ids, scores, swap)
        log.append({"round": rnd, "swap": swap, "before": before, "after": dict(scores)})
    print("\nFINAL STANDINGS (PROXY):")
    for i, s in sorted(scores.items(), key=lambda kv: -kv[1]):
        print(f"  {i}: {s}  | {ENTRIES[i]}")
    json.dump({"entries": ENTRIES, "scores": scores, "log": log,
               "note": "PROXY judge: Gemini gemini-3-flash-preview, NOT the real judge (GLM-5.3-flash)."},
              open("swiss-proxy-log.json", "w"), indent=1)

if __name__ == "__main__":
    import sys
    main()
