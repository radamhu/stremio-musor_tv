"""The privileged workflow_run build must only run for pushes to this repository."""
import re
from pathlib import Path

import pytest

WORKFLOW = (
    Path(__file__).resolve().parents[1] / ".github/workflows/build-and-push.yml"
).read_text(encoding="utf-8")

# The `workflow_run` branch of the job-level `if:` expression.
BRANCH = re.search(
    r"\(\s*github\.event_name == 'workflow_run' &&(.*?)\n\s*\)\n", WORKFLOW, re.DOTALL
)


@pytest.mark.parametrize(
    "condition",
    [
        "github.event.workflow_run.conclusion == 'success'",
        "github.event.workflow_run.event == 'push'",
        "github.event.workflow_run.head_repository.full_name == github.repository",
    ],
)
def test_workflow_run_build_requires_trusted_source(condition):
    assert BRANCH, "workflow_run condition not found"
    clauses = [c.strip() for c in BRANCH.group(1).split("&&")]
    assert condition in clauses
    assert "||" not in BRANCH.group(1)
