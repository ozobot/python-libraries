from __future__ import annotations

import contextlib
import typing

from ozobot.actors.actors import context
from ozobot.common.platform import select_platform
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

    def __init__(self, name: str):
        self.device_name = name
        self._exit_stack = contextlib.AsyncExitStack()

    async def __aenter__(self):
        Driver = get_driver()
        self._driver = await self._exit_stack.enter_async_context(Driver.open(name=self.device_name))
        return self

    async def __aexit__(self, exc_type, exc, tb):
        await self._exit_stack.__aexit__(exc_type, exc, tb)

    async def prompt_llm[T: (str, int, float, bool, NamedColor, Direction)](
        self, _type: type[T], prompt: str, images: list[str]
    ) -> T:
        return await self._driver.prompt_llm(_type, prompt, images)


async def prompt_llm[T: (str, float, int, bool, NamedColor, Direction)](
    _type: type[T], prompt: str, images: list[str]
) -> T:
    return await context.dispatcher.acall(LLMBot.prompt_llm, _type, prompt, images)
