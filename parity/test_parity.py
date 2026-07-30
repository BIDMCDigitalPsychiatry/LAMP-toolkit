"""
Golden-file regression test: re-runs parity over the synthetic store and
asserts statuses haven't changed from parity/golden/results.json.

Run:            pytest parity/test_parity.py
Refresh golden: python -m parity.run --data parity/data/synthetic --update-golden
(refresh deliberately, after reviewing status changes — improvements included)
"""

import json
from pathlib import Path

import pytest

HERE = Path(__file__).parent
GOLDEN = HERE / "golden" / "results.json"


@pytest.mark.skipif(not GOLDEN.exists(), reason="no golden file yet")
def test_parity_statuses_match_golden():
    from parity.run import main

    results = main(
        [
            "--data",
            str(HERE / "data" / "synthetic"),
            "--report",
            str(HERE / "report.md"),
            "--json-out",
            str(HERE / "report.json"),
        ]
    )
    got = {(r["participant"], r["feature"]): r["status"] for r in results}
    want = {(r["participant"], r["feature"]): r["status"] for r in json.loads(GOLDEN.read_text())}
    changed = {
        k: (want.get(k), got.get(k)) for k in set(want) | set(got) if want.get(k) != got.get(k)
    }
    assert not changed, (
        "parity statuses changed vs golden (old, new): "
        f"{changed} — if intentional, refresh with --update-golden"
    )
