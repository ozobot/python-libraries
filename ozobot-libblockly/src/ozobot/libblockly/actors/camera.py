from __future__ import annotations

import typing

from ozobot.actors.actors import context
from ozobot.common.platform import select_platform

if typing.TYPE_CHECKING:
    from ozobot.libblockly.actors._driver.web import CameraWebDriver

    type CameraDriver = CameraWebDriver
else:
    type CameraDriver = typing.Any


def _web(name: str) -> CameraDriver:
    from ozobot.libblockly.actors._driver.web import CameraWebDriver

    return CameraWebDriver(name)


def get_driver(name: str) -> CameraDriver:
    return select_platform("Camera", web=lambda: _web(name))


class Camera:
    """
    Camera actor representation

    .. note::
      `Camera` Python API is experimental and may change
    """

    def __init__(self, name: str):
        self.device_name = name
        self._driver = get_driver(name)

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc, tb):
        pass

    async def grab_image(self) -> str:
        return await self._driver.grab_image()


async def grab_image() -> str:
    """
    Grabs image from camera.

    .. note::
      `grab_image` Python API is experimental and may change
    """
    return await context.dispatcher.acall(Camera.grab_image)
