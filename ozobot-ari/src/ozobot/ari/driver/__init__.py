import typing

from ozobot.common.platform import select_platform

from .shared import TransportBackend as TransportBackend

if typing.TYPE_CHECKING:
    from ozobot.ari.driver.android import AriAndroidDriver
    from ozobot.ari.driver.native import AriNativeDriver
    from ozobot.ari.driver.web import AriWebDriver

    type AriDriver = AriWebDriver | AriNativeDriver | AriAndroidDriver
else:
    type AriDriver = typing.Any


def _web() -> type[AriDriver]:
    from ozobot.ari.driver.web import AriWebDriver

    return AriWebDriver


def _android() -> type[AriDriver]:
    from ozobot.ari.driver.android import AriAndroidDriver

    return AriAndroidDriver


def _native() -> type[AriDriver]:
    from ozobot.ari.driver.native import AriNativeDriver

    return AriNativeDriver


def get_driver() -> type[AriDriver]:
    return select_platform("Ari", web=_web, android=_android, native=_native)
