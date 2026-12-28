"""Assay — provenance diligence + scientific-claim verification for deeptech."""
from .engine import run_check
from .models import (
    Author,
    ClaimReport,
    EvidenceGrade,
    Flag,
    Grant,
    Patent,
    ProvenanceReport,
    Severity,
    Work,
)
from .render import (
    bucket_for_claim,
    render_claim_verification,
    render_key_publications,
    render_provenance_l3,
)
from .science import verify_claim
from .synthesize import synthesize, synthesize_science

__version__ = "0.1.0"
__all__ = [
    "Author",
    "ClaimReport",
    "EvidenceGrade",
    "Flag",
    "Grant",
    "Patent",
    "ProvenanceReport",
    "Severity",
    "Work",
    "bucket_for_claim",
    "render_claim_verification",
    "render_key_publications",
    "render_provenance_l3",
    "run_check",
    "synthesize",
    "synthesize_science",
    "verify_claim",
]
