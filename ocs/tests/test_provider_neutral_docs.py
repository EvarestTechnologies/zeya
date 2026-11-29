"""
Regression: active docs must not name a specific AI vendor in provider roles or
assert zero retention / no-training guarantees that have not been verified.

Scope: docs/privacy-policy.md, docs/runbook-release-1.md,
       docs/security-checklist.md (active items only).

Historical files (docs/archive/, docs/work-orders/, docs/research/,
docs/eval/, docs/review/, docs/superpowers/) are intentionally excluded —
they carry planned-provider assumptions from before the stack was built and
must not be edited.
"""

import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]

# Active docs that must be vendor-neutral.
ACTIVE_DOCS = [
    ROOT / "docs" / "privacy-policy.md",
    ROOT / "docs" / "runbook-release-1.md",
    ROOT / "docs" / "security-checklist.md",
]

# Groq-specific strings that must not appear in the vendor roles / active
# privacy / data-flow text of these docs.
GROQ_VENDOR_PATTERN = re.compile(
    r"Groq,\s+Inc\.",  # formal legal entity name used in provider lists
    re.IGNORECASE,
)

# Unverified zero-retention / no-training guarantee phrases.
ZERO_RETENTION_PATTERN = re.compile(
    r"zero\s+data\s+retention"  # the specific unverified claim in privacy-policy.md §4
    r"|neither\s+keeps\s+them\s+for\s+training",  # runbook-release-1.md §5 hard-question line
    re.IGNORECASE,
)


@pytest.mark.parametrize("doc", ACTIVE_DOCS, ids=lambda p: p.name)
def test_active_doc_does_not_assert_specific_groq_entity(doc):
    """Section 4 of the privacy policy and related active docs must not name
    'Groq, Inc.' as the AI provider in a participant-facing or ops context,
    because the actual deployed provider may differ."""
    text = doc.read_text()
    hits = [line.strip() for line in text.splitlines() if GROQ_VENDOR_PATTERN.search(line)]
    assert hits == [], (
        f"{doc.name} names 'Groq, Inc.' as an active provider — "
        f"use generic 'AI service provider(s)' language instead:\n  " + "\n  ".join(hits)
    )


@pytest.mark.parametrize("doc", ACTIVE_DOCS, ids=lambda p: p.name)
def test_active_doc_does_not_assert_unverified_zero_retention(doc):
    """Active docs must not claim zero data retention or a no-training guarantee
    for the AI provider, because those claims depend on a specific vendor
    configuration that has not been independently verified for the actual
    deployed provider."""
    text = doc.read_text()
    hits = [line.strip() for line in text.splitlines() if ZERO_RETENTION_PATTERN.search(line)]
    assert hits == [], f"{doc.name} asserts an unverified zero-retention/no-training guarantee:\n  " + "\n  ".join(hits)
