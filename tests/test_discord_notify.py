"""Discord rejects urllib's default User-Agent with HTTP 403 (error code 1010)."""
import re
from pathlib import Path

import pytest

WORKFLOWS = Path(__file__).resolve().parents[1] / ".github/workflows"


@pytest.mark.parametrize("name", ["ci.yml", "dependabot-automerge.yml"])
def test_discord_request_sets_user_agent(name):
    text = (WORKFLOWS / name).read_text(encoding="utf-8")
    request = re.search(
        r"urllib\.request\.Request\(\s*os\.environ\[\"DISCORD_WEBHOOK_URL\"\].*?\n[ ]*\)\n",
        text,
        re.DOTALL,
    )
    assert request, f"Discord request not found in {name}"
    assert '"User-Agent": "ci-notifier/1.0"' in request.group(0)
