"""Local candidate exchange. Only Second Read can approve a claim review."""
from __future__ import annotations

import argparse
import json
from dataclasses import asdict
from pathlib import Path

from .models import ClaimReport, Work
from .synthesize import _adjudicate_paper


def export_passages(report: ClaimReport, claim_id: str) -> dict:
    """Bind proposed stances to the exact passages read by the adjudicator."""
    if not claim_id.strip() or not report.claim.strip():
        raise ValueError("claim ID and text required")
    candidates = []
    reviews = []
    for work in report.works:
        url = work.url or (work.id if work.id and work.id.startswith("https://") else None)
        if not work.id or not url or not (work.abstract or "").strip():
            continue
        proposals = [a["verdict"] for a in report.adjudications
                     if a.get("claim") == report.claim and a.get("source_id") == work.id
                     and a.get("quote") == work.abstract]
        if not proposals:
            stance = "unreviewed"
        elif len(set(proposals)) > 1:
            stance = "insufficient"
        else:
            stance = {"SUPPORTS": "supports", "CONTRADICTS": "contradicts"}.get(
                proposals[0], "insufficient")
        candidates.append({
            "source_id": work.id, "url": url, "quote": work.abstract,
            "stance": stance, "retracted": work.is_retracted,
        })
        reviews.extend(asdict(r) for r in report.human_reviews if r.source_id == work.id)
    return {
        "schema_version": "ac.passages.v1", "claim_id": claim_id, "claim_text": report.claim,
        "retrieval_status": report.retrieval_status, "source_error_count": len(report.source_errors),
        "candidates": candidates, "human_reviews": reviews,
    }


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Export the offline, synthetic order-log case.")
    parser.add_argument("--demo", action="store_true", required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)
    work = Work(id="log", url="https://example.org/orders", title="Order log",
                abstract="Before the pilot, 10 of 1,000 orders had a picking error. "
                         "During the pilot, 6 of 600 orders had a picking error.")
    report = ClaimReport(claim="The picking error rate fell by 40%.", works=[work])
    # Exercise the real parser with a fixed, synthetic response. No model call.
    report.adjudications = [_adjudicate_paper(
        report.claim, work, None, call=lambda *_: '{"verdict":"CONTRADICTS"}')]
    args.out.write_text(json.dumps(export_passages(report, "tray-errors"), indent=2) + "\n",
                        encoding="utf-8")


if __name__ == "__main__":
    main()
