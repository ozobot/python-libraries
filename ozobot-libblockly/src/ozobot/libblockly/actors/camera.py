from __future__ import annotations

import contextlib
import typing

from ozobot.actors.actors import context
from ozobot.common.platform import select_platform
from ozobot.libblockly.actors.exceptions import ActorNotOpenedError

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

    @typing.overload
    def __init__(self, driver: CameraDriver, /) -> None: ...

    @typing.overload
    # TODO: deprecate in a later release
    # @warnings.deprecated("Use `CameraHandle(name=...)` instead")
    def __init__(self, name: str) -> None: ...

    # the parameter is called `name` to keep the legacy `Camera(name=...)` call working
    def __init__(self, name: CameraDriver | str) -> None:
        self._exit_stack = contextlib.AsyncExitStack()
        self._legacy_name: str | None = None
        self._opened_driver: CameraDriver | None = None
        if isinstance(name, str):
            # legacy: the driver is opened on `__aenter__`
            self.device_name = name
            self._legacy_name = name
        else:
            self._opened_driver = name

    @property
    def _driver(self) -> CameraDriver:
        if self._opened_driver is None:
            raise ActorNotOpenedError(CameraHandle, self.device_name)
        return self._opened_driver

    # kept for backward compatibility, no-op for instances created by `CameraHandle`
    async def __aenter__(self) -> typing.Self:
        if self._legacy_name is not None:
            Driver = get_driver()
            self._opened_driver = await self._exit_stack.enter_async_context(Driver.open(name=self._legacy_name))
        return self

    async def __aexit__(self, exc_type, exc, tb):
        if self._legacy_name is not None:
            self._opened_driver = None
        await self._exit_stack.__aexit__(exc_type, exc, tb)

    async def grab_image(self) -> str:
        return await self._driver.grab_image()


class CameraHandle:
    """
    Opens a connection to the camera with the given name.

    .. note::
      `Camera` Python API is experimental and may change
    """

    def __init__(self, *, name: str) -> None:
        self._name = name
        self._exit_stack = contextlib.AsyncExitStack()

    @property
    def name(self) -> str:
        return self._name

    async def __aenter__(self) -> Camera:
        Driver = get_driver()
        driver = await self._exit_stack.enter_async_context(Driver.open(name=self._name))
        return Camera(driver)

    async def __aexit__(self, exc_type, exc, tb):
        await self._exit_stack.__aexit__(exc_type, exc, tb)


async def grab_image() -> str:
    """
    Grabs image from camera.

    .. note::
      `grab_image` Python API is experimental and may change
    """
    return await context.dispatcher.acall(Camera.grab_image)
