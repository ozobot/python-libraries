from __future__ import annotations

import contextlib
import typing

from ozobot.actors.actors import context
from ozobot.common.platform import select_platform
from ozobot.libblockly.actors.exceptions import ActorNotOpenedError
from ozobot.linefollower.datatypes import Direction, NamedColor

if typing.TYPE_CHECKING:
    from ozobot.libblockly.actors._driver.web import LLMWebDriver

    type LLMDriver = LLMWebDriver
else:
    type LLMDriver = typing.Any


def _web() -> type[LLMDriver]:
    from ozobot.libblockly.actors._driver.web import LLMWebDriver

    return LLMWebDriver


def get_driver() -> type[LLMDriver]:
    return select_platform("LLM", web=_web)


class LLMBot:
    """
    LLM actor representation

    .. note::
      `LLMBot` Python API is experimental and may change
    """

    @typing.overload
    def __init__(self, driver: LLMDriver, /) -> None: ...

    @typing.overload
    # TODO: deprecate in a later release
    # @warnings.deprecated("Use `LLMBotHandle(name=...)` instead")
    def __init__(self, name: str) -> None: ...

    # the parameter is called `name` to keep the legacy `LLMBot(name=...)` call working
    def __init__(self, name: LLMDriver | str) -> None:
        self._exit_stack = contextlib.AsyncExitStack()
        self._legacy_name: str | None = None
        self._opened_driver: LLMDriver | None = None
        if isinstance(name, str):
            # legacy: the driver is opened on `__aenter__`
            self.device_name = name
            self._legacy_name = name
        else:
            self._opened_driver = name

    @property
    def _driver(self) -> LLMDriver:
        if self._opened_driver is None:
            raise ActorNotOpenedError(LLMBotHandle, self.device_name)
        return self._opened_driver

    # kept for backward compatibility, no-op for instances created by `LLMBotHandle`
    async def __aenter__(self) -> typing.Self:
        if self._legacy_name is not None:
            Driver = get_driver()
            self._opened_driver = await self._exit_stack.enter_async_context(Driver.open(name=self._legacy_name))
        return self

    async def __aexit__(self, exc_type, exc, tb):
        if self._legacy_name is not None:
            self._opened_driver = None
        await self._exit_stack.__aexit__(exc_type, exc, tb)

    async def prompt_llm[T: (str, int, float, bool, NamedColor, Direction)](
        self, _type: type[T], prompt: str, images: list[str]
    ) -> T:
        return await self._driver.prompt_llm(_type, prompt, images)


class LLMBotHandle:
    """
    Opens a connection to the LLM actor with the given name.

    .. note::
      `LLMBot` Python API is experimental and may change
    """

    def __init__(self, *, name: str) -> None:
        self._name = name
        self._exit_stack = contextlib.AsyncExitStack()

    @property
    def name(self) -> str:
        return self._name

    async def __aenter__(self) -> LLMBot:
        Driver = get_driver()
        driver = await self._exit_stack.enter_async_context(Driver.open(name=self._name))
        return LLMBot(driver)

    async def __aexit__(self, exc_type, exc, tb):
        await self._exit_stack.__aexit__(exc_type, exc, tb)


async def prompt_llm[T: (str, float, int, bool, NamedColor, Direction)](
    _type: type[T], prompt: str, images: list[str]
) -> T:
    return await context.dispatcher.acall(LLMBot.prompt_llm, _type, prompt, images)
