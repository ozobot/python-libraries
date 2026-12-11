import typing

from ozobot.common.platform import select_platform

if typing.TYPE_CHECKING:
    from ozobot.evo.driver.native import EvoNativeDriver
    from ozobot.evo.driver.web import EvoWebDriver

    type EvoDriver = EvoWebDriver | EvoNativeDriver
else:
    type EvoDriver = typing.Any


def _web() -> type[EvoDriver]:
    from ozobot.evo.driver.web import EvoWebDriver

    return EvoWebDriver


def _native() -> type[EvoDriver]:
    from ozobot.evo.driver.native import EvoNativeDriver

    return EvoNativeDriver


def get_driver() -> type[EvoDriver]:
    return select_platform("Evo", web=_web, native=_native)
