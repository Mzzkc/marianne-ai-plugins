"""Package integrity and completion-gate checks for shipped persistent-agent scores."""

from __future__ import annotations

import hashlib
from pathlib import Path

import yaml

PACKAGE_ROOT = Path(__file__).resolve().parents[1] / "marianne" / "agent-scores"
EXPECTED_SHAPES = ("full-lifecycle", "targeted-work", "lifecycle-integration")


def _sha256_ref(path: Path) -> str:
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    return f"sha256:{digest}"


def test_agent_scores_roster_hashes_and_count_match_disk() -> None:
    roster = yaml.safe_load((PACKAGE_ROOT / "roster.yaml").read_text())
    agents = roster["agents"]
    assert len(agents) == 33

    score_files = sorted((PACKAGE_ROOT / "scores").rglob("*.yaml"))
    assert len(score_files) == 99

    expected_scores: set[Path] = set()
    for agent in agents:
        agent_id = agent["id"]
        for shape in EXPECTED_SHAPES:
            rel = agent["scores"][shape.replace("-", "_")]
            score_path = PACKAGE_ROOT / rel
            assert score_path.is_file(), f"Missing score for {agent_id} {shape}: {rel}"
            expected_scores.add(score_path)
        for rel_asset, expected_hash in agent["asset_hashes"].items():
            asset_path = PACKAGE_ROOT / rel_asset
            assert asset_path.is_file(), f"Missing packaged asset: {rel_asset}"
            assert _sha256_ref(asset_path) == expected_hash, (
                f"Hash mismatch for {rel_asset}: package must be regenerated, not hand-edited"
            )

    assert set(score_files) == expected_scores


def test_all_shipped_agent_scores_bind_cadenza_gate_to_run() -> None:
    score_files = sorted((PACKAGE_ROOT / "scores").rglob("*.yaml"))
    assert len(score_files) == 99
    for score_path in score_files:
        text = score_path.read_text()
        assert "evidence_binds_here" in text, f"{score_path} lacks evidence_binds_here"
        assert "artifact_rel in cell" not in text, (
            f"{score_path} still carries pre-#508 relative-path gate"
        )
