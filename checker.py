"""Grounded or not? Deterministic claim checker, no paid API."""
import re, sys
STOP=set("the a an and or to of in on for is are was were be been it its this that with as at by from you your we our can will".split())
NEG={"not","no","never","cannot","can't","won't","doesn't","isn't","aren't"}
def tokens(s): return [t for t in re.findall(r"[a-z0-9]+(?:\.[0-9]+)?",s.lower()) if t not in STOP]
def sentences(s): return [x.strip() for x in re.split(r"(?<=[.!?])\s+",s.strip()) if x.strip()]
def numbers(s): return set(re.findall(r"\d+(?:\.\d+)?",s))
def check(reference, answer):
    refs=sentences(reference); results=[]
    for claim in sentences(answer):
        ct=set(tokens(claim)); best=None; best_score=0
        for ref in refs:
            rt=set(tokens(ref)); score=len(ct & rt)/max(len(ct),1)
            if score>best_score: best,best_score=ref,score
        claim_nums, ref_nums = numbers(claim), numbers(best or "")
        number_mismatch = bool(claim_nums and not claim_nums.issubset(numbers(reference)))
        negation_mismatch = bool((set(tokens(claim)) & NEG) ^ (set(tokens(best or "")) & NEG)) and best_score>=0.5
        qualifier_mismatch = bool(set(tokens(claim)) & {"always","every","all","any"}) and bool(set(tokens(best or "")) & {"over","only","within","if"})
        if number_mismatch or negation_mismatch or qualifier_mismatch:
            verdict="unsupported"
            reason="number/negation does not match reference" 
        elif best_score>=0.65: verdict,reason="supported","most claim words appear in evidence"
        elif best_score>=0.35: verdict,reason="partial","some claim words appear, rest not in reference"
        else: verdict,reason="unsupported","little overlap with reference"
        results.append({"claim":claim,"verdict":verdict,"score":round(best_score,2),"evidence":best,"reason":reason})
    return results
if __name__=="__main__":
    ref="Refunds are available within 30 days of purchase. Shipping is free for orders over 999 rupees. Support replies within 2 business days."
    ans="You can get a refund within 30 days. Shipping is always free. We also offer lifetime warranty."
    for r in check(ref,ans): print(f"{r['verdict'].upper()} ({r['score']}): {r['claim']} | evidence: {r['evidence']}")
