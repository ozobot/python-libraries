from __future__ import annotations

import contextlib
import typing

from ozobot.actors.actors import context
from ozobot.common.platform import select_platform

if typing.TYPE_CHECKING:
    from ozobot.libblockly.actors._driver.web import CameraWebDriver

    type CameraDriver = CameraWebDriver
else:
    type CameraDriver = typing.Any


def _web() -> type[CameraDriver]:
    from ozobot.libblockly.actors._driver.web import CameraWebDriver

    return CameraWebDriver


def get_driver() -> type[CameraDriver]:
    return select_platform("Camera", web=_web)


class Camera:
    """
    Camera actor representation

    .. note::
      `Camera` Python API is experimental and may change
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

    async def grab_image(self) -> str:
        return await self._driver.grab_image()


async def grab_image() -> str:
    """
    Grabs image from camera.

    .. note::
      `grab_image` Python API is experimental and may change
    """
    return await context.dispatcher.acall(Camera.grab_image)
