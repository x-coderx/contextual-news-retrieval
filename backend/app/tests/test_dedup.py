from app.utils.dedup import fingerprint


def test_fingerprint_consistency():
    fp1 = fingerprint("Hello", "Source", "World")
    fp2 = fingerprint("Hello", "Source", "World")
    assert fp1 == fp2
