import asyncio
import json

from assay.models import ClaimReport, EvidenceGrade, Work
from assay.passages import export_passages, main
from assay.synthesize import _adjudicate_paper
from eval import scifact_eval


def test_offline_handoff(tmp_path):
    path = tmp_path / "passages.json"
    main(["--demo", "--out", str(path)])
    doc = json.loads(path.read_text(encoding="utf-8"))
    assert doc["schema_version"] == "ac.passages.v1"
    assert doc["claim_id"] == "tray-errors"
    assert doc["claim_text"] == "The picking error rate fell by 40%."
    assert doc["retrieval_status"] == "available"
    assert doc["human_reviews"] == []
    assert doc["candidates"] == [{
        "source_id": "log", "url": "https://example.org/orders", "retracted": False,
        "quote": "Before the pilot, 10 of 1,000 orders had a picking error. "
                 "During the pilot, 6 of 600 orders had a picking error.",
        "stance": "contradicts",
    }]


def test_proposal_must_match_source_claim_and_quote():
    work = Work(id="p", url="https://example.org/p", abstract="one")
    r = ClaimReport("a claim", works=[work], source_errors=["private error"])
    r.adjudications = [_adjudicate_paper(
        r.claim, work, None, call=lambda *_: '{"verdict":"SUPPORTS","approved":true}')]
    doc = export_passages(r, "c")
    assert doc["source_error_count"] == 1 and "private error" not in str(doc)
    assert doc["candidates"][0]["stance"] == "supports"
    assert doc["human_reviews"] == []
    for field in ("claim", "source_id", "quote"):
        old = r.adjudications[0][field]
        r.adjudications[0][field] = "changed"
        assert export_passages(r, "c")["candidates"][0]["stance"] == "unreviewed"
        r.adjudications[0][field] = old


def test_scifact_reports_outage_separately(monkeypatch, capsys):
    async def fake(claim, **kwargs):
        return ClaimReport(claim, grade=EvidenceGrade.UNAVAILABLE, source_errors=["timeout"])

    monkeypatch.setattr(scifact_eval, "verify_claim", fake)
    rows = [{"claim": "a claim", "evidence": {"p": [{"label": "SUPPORT"}]}}]
    asyncio.run(scifact_eval.run_end2end(rows, None, 1))
    out = capsys.readouterr().out
    assert "UNAVAILABLE:1" in out and "0/1 = 0%" in out
