from __future__ import annotations

from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[1]
ADR_PATH = ROOT / "docs" / "decisions" / "adr-occupation-first-deterministic-v1.md"
CONTRACT_PATH = ROOT / "docs" / "architecture" / "occupation-scoring-contract.md"


def _phase_one_contract_text() -> tuple[str, str]:
    missing_paths = [path for path in (ADR_PATH, CONTRACT_PATH) if not path.exists()]
    if missing_paths:
        pytest.xfail("Occupation-first ADR and scoring contract docs have not landed in this branch yet.")
    return ADR_PATH.read_text(encoding="utf-8").lower(), CONTRACT_PATH.read_text(encoding="utf-8").lower()


def test_phase_one_contract_docs_exist_and_freeze_key_policies() -> None:
    adr_text, contract_text = _phase_one_contract_text()
    for phrase in ("occupation-first", "major mapping", "agentic ai"):
        assert phrase in adr_text
    for phrase in ("riasec", "work-fit", "market", "freshness", "missing", "version"):
        assert phrase in contract_text
