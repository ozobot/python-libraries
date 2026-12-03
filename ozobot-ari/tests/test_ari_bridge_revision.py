from __future__ import annotations

import types

import pytest
from ozobot.ari import _bridge_revision


def _bridge(revision: object) -> types.ModuleType:
    module = types.ModuleType("ozobot.ari._robot_bridge")
    if revision is not None:
        module.API_REVISION = revision  # type: ignore[attr-defined]
    return module


def test_matching_revision() -> None:
    _bridge_revision.check_api_revision(_bridge(_bridge_revision.REQUIRED_API_REVISION))


def test_missing_revision_is_too_old() -> None:
    with pytest.raises(ImportError, match="update the application"):
        _bridge_revision.check_api_revision(_bridge(None))


@pytest.mark.parametrize("revision", [0, 2, 99])
def test_mismatched_revision_is_a_wrong_build(revision: int) -> None:
    with pytest.raises(ImportError, match="different builds"):
        _bridge_revision.check_api_revision(_bridge(revision))
