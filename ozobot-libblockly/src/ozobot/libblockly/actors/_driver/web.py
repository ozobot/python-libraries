"""
Web (pyodide) drivers of the actors. Imported only on the web platform, from the ``get_driver()``
of each actor, so the other platforms need neither pydantic nor the browser RPC to import the
actors. Mirrors the ``driver/web.py`` layout of the robot drivers.
"""

from __future__ import annotations

import contextlib
import typing

import pydantic
from ozobot.linefollower.datatypes import Direction, NamedColor
from ozobot.linefollower.driver.web import Rpc, rpctypes
from ozobot.userio import conversions
from ozobot.userio.datatypes import TUserIoPrompt
from ozobot.userio.web import UserIoWebDriverComponent


class GrabImageRequest(rpctypes.BaseRequest):
    method: typing.Literal["grabImage"] = "grabImage"


class CameraWebDriver:
    def __init__(self, name: str) -> None:
        self._rpc = Rpc(name)

    @classmethod
    @contextlib.asynccontextmanager
    async def open(cls, *, name: str) -> typing.AsyncIterator[typing.Self]:
        yield cls(name)

    async def grab_image(self) -> str:
        return await self._rpc.execute(GrabImageRequest(), pydantic.TypeAdapter(str))


class PromptLLMRequest(rpctypes.BaseRequest):
    method: typing.Literal["prompt_llm"] = "prompt_llm"
    prompt: str
    images: list[str]
    type: TUserIoPrompt

    @property
    def args(self) -> tuple:
        return ([self.prompt], self.images, self.type)


class LLMWebDriver:
    def __init__(self, name: str) -> None:
        self._rpc = Rpc(name)

    @classmethod
    @contextlib.asynccontextmanager
    async def open(cls, *, name: str) -> typing.AsyncIterator[typing.Self]:
        yield cls(name)

    async def prompt_llm[T: (str, int, float, bool, NamedColor, Direction)](
        self, _type: type[T], prompt: str, images: list[str]
    ) -> T:
        req = PromptLLMRequest(prompt=str(prompt), images=images, type=conversions.get_type_name(_type))
        response_model: pydantic.TypeAdapter[str | float | bool | None] = pydantic.TypeAdapter(
            str | float | bool | None
        )
        response = await self._rpc.execute(req, response_model)
        if issubclass(_type, (NamedColor, Direction)) and isinstance(response, str):
            response = response.capitalize()
        return conversions.cast_web_prompt_response(_type, response)


class TerminalWebDriver(UserIoWebDriverComponent):
    @classmethod
    @contextlib.asynccontextmanager
    async def open(cls, *, name: str) -> typing.AsyncIterator[typing.Self]:
        yield cls(Rpc(name))
