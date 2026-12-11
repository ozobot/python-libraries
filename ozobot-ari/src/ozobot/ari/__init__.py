from ozobot.common.platform import Platform, current_platform

if current_platform() is Platform.ANDROID:
    # The robot bridge is a built-in module of the application - check its revision here so a wrong
    # build fails at import, not at the first robot call.
    from ozobot.ari import _robot_bridge
    from ozobot.ari._bridge_revision import check_api_revision

    check_api_revision(_robot_bridge)

from ozobot.ari.api.core import Ari
from ozobot.ari.api.handle import AriHandle, SyncAriHandle
from ozobot.ari.api.sync import SyncAri

__all__ = [
    "Ari",
    "AriHandle",
    "SyncAri",
    "SyncAriHandle",
]
