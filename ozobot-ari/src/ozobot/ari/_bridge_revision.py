"""
Revision of the robot bridge API (`ozobot.ari._robot_bridge`) this library was built against.

The bridge is a built-in module of the Android application. The application and the library are
bundled together, so they must carry the same revision; the check runs when `ozobot.ari` is
imported on Android (see `__init__.py`) and fails on a mismatch (a wrong build).
"""

from __future__ import annotations

import types

# Revision of the bridge API this library needs - see API_REVISION of robotbridge.cpp. Bump it
# together with the bridge whenever the API changes (they ship as one build). Keep in sync with the
# stub (_robot_bridge.pyi).
REQUIRED_API_REVISION = 1


def check_api_revision(bridge: types.ModuleType) -> None:
    """Raise ImportError when the bridge is not the revision this library was built against."""
    revision = getattr(bridge, "API_REVISION", None)
    if revision is None:
        raise ImportError(
            "the robot application is too old for this ozobot-ari "
            "(its robot bridge has no API_REVISION) - update the application"
        )
    if revision != REQUIRED_API_REVISION:
        raise ImportError(
            f"the robot bridge (revision {revision}) and ozobot-ari (expects revision "
            f"{REQUIRED_API_REVISION}) are from different builds - update the application and "
            "ozobot-ari together"
        )
