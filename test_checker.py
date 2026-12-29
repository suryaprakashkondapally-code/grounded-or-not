from checker import check, omitted_facts, report

REF = ("Refunds are available within 30 days of purchase. "
       "Shipping is free for orders over 999 rupees. "
       "Support replies within 2 business days.")

def verdicts(ans):
    return [r["verdict"] for r in check(REF, ans)]

def test_supported():
    assert verdicts("Refunds are available within 30 days.") == ["supported"]

def test_unsupported_off_topic():
    assert verdicts("We offer a lifetime warranty.") == ["unsupported"]

def test_overstated_qualifier():
    assert verdicts("Shipping is free for every order.") == ["unsupported"]
    assert verdicts("Shipping is always free.") == ["unsupported"]

def test_contradicting_number():
    r = check(REF, "Refunds are available within 90 days.")[0]
    assert r["verdict"] == "unsupported" and "contradicts" in r["reason"]

def test_contradicting_negation():
    assert verdicts("Refunds are not available within 30 days.") == ["unsupported"]

def test_partial():
    assert verdicts("Support replies quickly by email and phone.") == ["partial"]

def test_omitted_fact():
    omitted = omitted_facts(REF, "Refunds are available within 30 days.")
    assert any("Support" in o["reference"] for o in omitted)

def test_report_summary():
    out = report(REF, "Refunds are available within 30 days. We offer a lifetime warranty.")
    assert out["summary"] == {"supported": 1, "partial": 0, "unsupported": 1}

if __name__ == "__main__":
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for t in tests:
        t()
    print(f"{len(tests)} tests passed")
