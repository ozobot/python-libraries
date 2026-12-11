from __future__ import annotations

import enum
import sys
import typing

from ozobot.common.exceptions import OzobotError

# sys.platform of the native platforms
_NATIVE_PLATFORMS = frozenset({"linux", "darwin", "win32"})


class UnknownPlatformError(OzobotError):
    """The current platform is none of the platforms the library knows."""

    def __init__(self, platform: str) -> None:
        super().__init__(f"Unknown platform {platform!r}", context={"platform": platform})


class PlatformNotSupportedError(OzobotError):
    """Feature is not available on the platform."""

    def __init__(self, feature: str, platform: Platform) -> None:
        super().__init__(
            f"{feature} is not supported on platform {platform.value!r} ({sys.platform})",
            context={"feature": feature, "platform": platform.value, "sys_platform": sys.platform},
        )


class Platform(enum.Enum):
    WEB = "web"
    """Browser (pyodide)."""
    ANDROID = "android"
    """The robot (Android application)."""
    NATIVE = "native"
    """Desktop (Linux, macOS, Windows)."""


def current_platform() -> Platform:
    """The platform the library runs on - raises UnknownPlatformError for an unknown one."""
    # not `sys.platform` directly - mypy would check the branch of the platform it runs on only
    platform: str = sys.platform

    if platform == "emscripten":
        return Platform.WEB
    if platform == "android":
        return Platform.ANDROID
    if platform in _NATIVE_PLATFORMS:
        return Platform.NATIVE
    raise UnknownPlatformError(platform)


def select_platform[T](
    feature: str,
    *,
    web: typing.Callable[[], T] | None = None,
    android: typing.Callable[[], T] | None = None,
    native: typing.Callable[[], T] | None = None,
) -> T:
    """
    The result of the factory of the current platform - raises PlatformNotSupportedError when the
    feature has none for it (UnknownPlatformError for an unknown platform).

    :param feature: Name of the feature, for the error message
    """
    factories = {Platform.WEB: web, Platform.ANDROID: android, Platform.NATIVE: native}
    platform = current_platform()
    factory = factories[platform]
    if factory is None:
        raise PlatformNotSupportedError(feature, platform)
    return factory()
