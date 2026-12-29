from checker import check
REF="Refunds are available within 30 days of purchase. Shipping is free for orders over 999 rupees. Support replies within 2 business days."
def verdicts(ans): return [r["verdict"] for r in check(REF,ans)]
def test_supported(): assert verdicts("Refunds are available within 30 days.")==["supported"]
def test_unsupported(): assert verdicts("We offer a lifetime warranty.")==["unsupported"]
def test_partial_or_wrong_number():
    assert verdicts("Shipping is free for every order.")[0] in ("partial","unsupported")
    assert verdicts("Refunds are available within 90 days.")==["unsupported"]
if __name__=="__main__":
    test_supported(); test_unsupported(); test_partial_or_wrong_number(); print("3 tests passed")
