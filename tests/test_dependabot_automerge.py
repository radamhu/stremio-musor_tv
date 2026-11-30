"""Regression tests for the scripts embedded in dependabot-automerge.yml."""
import os
import re
import subprocess
import sys
import textwrap
from pathlib import Path

import pytest

WORKFLOW = (
    Path(__file__).resolve().parents[1]
    / ".github/workflows/dependabot-automerge.yml"
).read_text(encoding="utf-8")

SCRIPTS = [
    textwrap.dedent(body)
    for body in re.findall(r"<<'PY'[^\n]*\n(.*?)\n[ ]*PY\n", WORKFLOW, re.DOTALL)
]
CLASSIFY, NOTIFY = SCRIPTS


def _run(script: str, env: dict) -> str:
    return subprocess.run(
        [sys.executable, "-c", script],
        env={**os.environ, **env},
        capture_output=True,
        text=True,
        check=True,
    ).stdout


@pytest.mark.parametrize(
    "title, expected",
    [
        ("chore(deps): bump httpx from 0.28.1 to 0.28.2", "version-update:semver-patch"),
        ("chore(deps): bump pydantic from 2.9.2 to 2.14.1", "version-update:semver-minor"),
        ("chore(deps): bump uvicorn from 0.30.6 to 0.54.0", "version-update:semver-major"),
        ("chore(deps): bump python from 3.11-slim to 3.15-slim", "manual:python-image"),
        ("chore(deps): bump python-dotenv from 1.0.1 to 1.0.2", "version-update:semver-patch"),
    ],
)
def test_update_type_classification(title, expected):
    assert _run(CLASSIFY, {"PR_TITLE": title}).strip() == f"update-type={expected}"


@pytest.mark.parametrize(
    "merge_enabled, expected",
    [
        ("true", "Dependabot auto-merge enabled"),
        ("", "Dependabot PR skipped (version-update:semver-major)"),
    ],
)
def test_discord_status_reflects_whether_auto_merge_was_enabled(merge_enabled, expected):
    # Capture the payload instead of sending it.
    stub = textwrap.dedent(
        """
        import io, urllib.request
        def _fake(req, timeout=None):
            print(req.data.decode())
            return io.BytesIO(b"")
        urllib.request.urlopen = _fake
        """
    )
    output = _run(
        stub + NOTIFY,
        {
            "DISCORD_WEBHOOK_URL": "https://example.invalid/hook",
            "REPOSITORY": "owner/repo",
            "PR_NUMBER": "1",
            "PR_TITLE": "title",
            "PR_URL": "url",
            "PR_AUTHOR": "dependabot[bot]",
            "SHOULD_MERGE": "true",
            "MERGE_JOB_RESULT": "success",
            "MERGE_ENABLED": merge_enabled,
            "UPDATE_TYPE": "version-update:semver-major",
            "RUN_ID": "1",
        },
    )
    assert expected in output
