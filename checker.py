"""Grounded or not? Deterministic claim checker, no paid API.

Usage:
  python checker.py
  python checker.py --reference "Refunds within 30 days." --answer "Refunds within 90 days."
  python checker.py --reference-file ref.txt --answer-file ans.txt --json
"""
import argparse, json, re, sys

STOP = set("the a an and or to of in on for is are was were be been it its this that with as at by from you your we our can will also".split())
NEG = {"not", "no", "never", "cannot", "cant", "wont", "doesnt", "isnt", "arent"}
ABSOLUTE = {"always", "every", "all", "any", "unlimited", "lifetime", "free"}
CONDITION = {"over", "only", "within", "if", "above", "after", "before"}
SYNONYMS = {"refund": "refund", "refunds": "refund", "reply": "reply", "replies": "reply",
            "respond": "reply", "responds": "reply", "shipping": "ship", "delivery": "ship",
            "purchase": "buy", "purchased": "buy", "order": "order", "orders": "order"}

def stem(t):
    t = SYNONYMS.get(t, t)
    for suffix in ("ing", "edly", "ed", "es", "s"):
        if len(t) > 4 and t.endswith(suffix):
            return t[: -len(suffix)]
    return t

def tokens(s):
    raw = re.findall(r"[a-z0-9]+(?:\.[0-9]+)?", s.lower().replace("'", ""))
    return [stem(t) for t in raw if t not in STOP]

def sentences(s):
    return [x.strip() for x in re.split(r"(?<=[.!?])\s+", s.strip()) if x.strip()]

def numbers(s):
    return set(re.findall(r"\d+(?:\.\d+)?", s))

def check(reference, answer):
    """Label each sentence-claim in answer against reference."""
    refs = sentences(reference)
    results = []
    for claim in sentences(answer):
        ct = set(tokens(claim))
        best, best_score = None, 0.0
        for ref in refs:
            rt = set(tokens(ref))
            score = len(ct & rt) / max(len(ct), 1)
            if score > best_score:
                best, best_score = ref, score
        claim_nums = numbers(claim)
        number_mismatch = bool(claim_nums and not claim_nums.issubset(numbers(reference)))
        negation_mismatch = bool((set(tokens(claim)) & NEG) ^ (set(tokens(best or "")) & NEG)) and best_score >= 0.4
        qualifier_mismatch = bool(set(tokens(claim)) & ABSOLUTE) and bool(set(tokens(best or "")) & CONDITION) and best_score >= 0.3
        if number_mismatch:
            verdict, reason = "unsupported", f"contradicts reference: number {sorted(claim_nums)} not in reference"
        elif negation_mismatch:
            verdict, reason = "unsupported", "contradicts reference: negation differs from evidence"
        elif qualifier_mismatch:
            verdict, reason = "unsupported", "overstates reference: absolute claim, evidence is conditional"
        elif best_score >= 0.6:
            verdict, reason = "supported", "most claim words appear in evidence"
        elif best_score >= 0.3:
            verdict, reason = "partial", "some claim words appear, rest not in reference"
        else:
            verdict, reason = "unsupported", "off-topic / little overlap with reference"
        results.append({"claim": claim, "verdict": verdict, "score": round(best_score, 2),
                        "evidence": best, "reason": reason})
    return results

def omitted_facts(reference, answer):
    """Reference sentences with little overlap in the answer (possible omissions)."""
    answer_tokens = set(tokens(answer))
    omitted = []
    for ref in sentences(reference):
        rt = set(tokens(ref))
        coverage = len(rt & answer_tokens) / max(len(rt), 1)
        if coverage < 0.4:
            omitted.append({"reference": ref, "coverage": round(coverage, 2)})
    return omitted

def report(reference, answer):
    results = check(reference, answer)
    summary = {v: sum(1 for r in results if r["verdict"] == v)
               for v in ("supported", "partial", "unsupported")}
    return {"claims": results, "summary": summary, "possibly_omitted": omitted_facts(reference, answer)}

if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Check AI answer claims against a reference.")
    p.add_argument("--reference"); p.add_argument("--answer")
    p.add_argument("--reference-file"); p.add_argument("--answer-file")
    p.add_argument("--json", action="store_true")
    args = p.parse_args()
    ref = open(args.reference_file).read() if args.reference_file else (args.reference or
        "Refunds are available within 30 days of purchase. Shipping is free for orders over 999 rupees. Support replies within 2 business days.")
    ans = open(args.answer_file).read() if args.answer_file else (args.answer or
        "You can get a refund within 30 days. Shipping is always free. We also offer lifetime warranty.")
    out = report(ref, ans)
    if args.json:
        print(json.dumps(out, indent=2))
    else:
        for r in out["claims"]:
            print(f"{r['verdict'].upper()} ({r['score']}): {r['claim']}")
            print(f"  evidence: {r['evidence']}")
            print(f"  reason: {r['reason']}")
        print("summary:", out["summary"])
        for o in out["possibly_omitted"]:
            print("POSSIBLY OMITTED:", o["reference"])
