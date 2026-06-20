import pytest
from app.pipeline import analyze_bytes

def test_analyze_stub():
    sample = (b"This is a small audit document. Account balances look off. Missing reconciliation. "
              b"Please investigate the variance." * 8)
    res = analyze_bytes(sample)
    assert 'summary' in res
    assert isinstance(res['risk_flags'], list)
    assert isinstance(res['evidences'], list)
