"""Tests for dev-squad pipeline."""

import sys
import asyncio
import pytest
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from dev_squad_pipeline import (
    scan_files,
    RiskTier,
    Finding,
    SquadState,
    DevSquadPipeline,
    review_security,
)


def test_scan_files_full():
    """Scan should find source files in the repo."""
    files = scan_files(".", scope="full")
    assert len(files) > 0
    assert any(f.endswith("dev_squad_pipeline.py") for f in files)
    assert any(f.endswith("dev_squad.py") for f in files)


def test_scan_files_excludes_venv():
    """Scan should skip virtual environment directories."""
    files = scan_files(".", scope="full")
    assert not any(".venv" in f for f in files)
    assert not any("__pycache__" in f for f in files)


def test_finding_creation():
    """Finding dataclass should serialize correctly."""
    f = Finding(
        file="test.py",
        line=10,
        tier=RiskTier.BUG.value,
        category="security",
        description="Test issue",
        suggested_fix="Fix it",
        confidence=0.9,
    )
    d = f.to_dict()
    assert d["file"] == "test.py"
    assert d["line"] == 10
    assert d["tier"] == "BUG"


def test_squad_state_serialization():
    """SquadState should serialize to dict."""
    state = SquadState(target=".", focus="all", files=["a.py", "b.py"])
    d = state.to_dict()
    assert d["target"] == "."
    assert d["focus"] == "all"
    assert len(d["files"]) == 2


@pytest.mark.asyncio
async def test_review_security_finds_secrets():
    """Security reviewer should detect hardcoded secrets."""
    # Create a temp file with a secret
    with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=False) as tf:
        tf.write('api_key = "sk-1234567890abcdef"\n')
        tf.write('password = "secret123"\n')
        temp_path = tf.name

    try:
        state = SquadState(target=".", focus="security", files=[temp_path])
        result = await review_security(state)
        findings = result["findings"]
        assert len(findings) >= 2
        assert any("API key" in f.description for f in findings)
        assert any("password" in f.description.lower() for f in findings)
    finally:
        Path(temp_path).unlink()


def test_pipeline_runs():
    """Pipeline should execute without error."""
    pipeline = DevSquadPipeline(target=".", focus="all", dry_run=True)
    state = asyncio.run(pipeline.run())
    assert state.target == "."
    assert state.focus == "all"
    assert state.duration >= 0
    assert isinstance(state.files, list)


if __name__ == "__main__":
    import pytest
    sys.exit(pytest.main([__file__, "-v"]))