# Grounded or not?

Small deterministic checker: given a reference document and an AI answer, it splits the answer into claims (sentences) and labels each **supported / partial / unsupported**, with the best-matching evidence sentence.

No paid API. Python standard library only.

## Run
```bash
python checker.py
python test_checker.py
```

## How it works
- Token overlap between each claim and each reference sentence.
- Numbers in a claim must appear in the reference (catches "90 days" vs "30 days").
- Negation mismatch against the best evidence is flagged unsupported.

## Examples (in tests)
1. Supported: "Refunds are available within 30 days."
2. Unsupported: "We offer a lifetime warranty."
3. In between / wrong: "Shipping is free for every order." (reference says only over 999 rupees)

## Where it gets things wrong
- Synonyms/paraphrases with little word overlap can be marked partial/unsupported.
- It cannot judge meaning, dates in words, or multi-sentence reasoning.
- With more time I would add embeddings/LLM entailment, claim splitting inside a sentence, and omitted-required-fact detection.
