# Grounded or not?

Small deterministic checker: given a reference document and an AI answer, it splits the answer into claims (sentences) and labels each **supported / partial / unsupported**, with the best-matching evidence sentence, a score, and a reason. It also flags reference facts the answer may have omitted.

No paid API. Python standard library only.

## Run
```bash
python checker.py
python test_checker.py
python checker.py --reference "Refunds within 30 days." --answer "Refunds within 90 days."
python checker.py --reference-file ref.txt --answer-file ans.txt --json
```

Example output:
```text
SUPPORTED (0.8): You can get a refund within 30 days.
UNSUPPORTED (0.67): Shipping is always free.
  reason: overstates reference: absolute claim, evidence is conditional
UNSUPPORTED (0.0): We also offer lifetime warranty.
  reason: off-topic / little overlap with reference
```

## How it works
- Token overlap (with light stemming + a few synonyms) between each claim and each reference sentence.
- Numbers in a claim must appear in the reference (catches "90 days" vs "30 days" as a contradiction).
- Negation mismatch against the best evidence is flagged as contradicting.
- Absolute words ("always", "every", "lifetime") against conditional evidence ("over", "only", "within") are flagged as overstated.
- Reference sentences with little overlap in the answer are reported as possibly omitted.

## Examples (in tests)
1. Supported: "Refunds are available within 30 days."
2. Unsupported / off-topic: "We offer a lifetime warranty."
3. In between / overstated: "Shipping is free for every order." (reference says only over 999 rupees)
4. Contradicting: "Refunds are available within 90 days." and "Refunds are not available within 30 days."
5. Partial: "Support replies quickly by email and phone." (email/phone not in reference)

## Where it gets things wrong
- Synonyms/paraphrases with little word overlap can be marked partial/unsupported; the synonym list is tiny and hand-written.
- It cannot judge meaning, dates in words ("one month" vs "30 days"), units, or multi-sentence reasoning.
- One sentence with two claims gets one verdict; claim splitting inside a sentence is not done.
- Omission detection is overlap-based, so a paraphrased fact can look omitted.
- With more time I would add embeddings/LLM entailment for paraphrases, intra-sentence claim splitting, and a small labelled evaluation set to tune thresholds instead of hand-picking them.
