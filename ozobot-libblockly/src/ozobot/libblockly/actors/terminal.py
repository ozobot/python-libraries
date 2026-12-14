import contextlib
import typing
from types import TracebackType

from ozobot.common.platform import select_platform
from ozobot.libblockly.actors.exceptions import ActorNotOpenedError
from ozobot.linefollower.datatypes import Direction, NamedColor

IMPLICIT_BROWSER_TERMINAL_NAME = "BROWSER_TERMINAL"

if typing.TYPE_CHECKING:
    from ozobot.libblockly.actors._driver.web import TerminalWebDriver

    type TerminalDriver = TerminalWebDriver
else:
    type TerminalDriver = typing.Any


def _web() -> type[TerminalDriver]:
    from ozobot.libblockly.actors._driver.web import TerminalWebDriver

    return TerminalWebDriver


def get_driver() -> type[TerminalDriver]:
    return select_platform("Terminal", web=_web)


class BrowserTerminal:
    @typing.overload
    def __init__(self, driver: TerminalDriver, /) -> None: ...

    @typing.overload
    # TODO: deprecate in a later release
    # @warnings.deprecated("Use `BrowserTerminalHandle(name=...)` instead")
    def __init__(self, name: str = IMPLICIT_BROWSER_TERMINAL_NAME) -> None: ...

    # the parameter is called `name` to keep the legacy `BrowserTerminal(name=...)` call working
    def __init__(self, name: TerminalDriver | str = IMPLICIT_BROWSER_TERMINAL_NAME) -> None:
        self._exit_stack = contextlib.AsyncExitStack()
        self._legacy_name: str | None = None
        self._opened_driver: TerminalDriver | None = None
        if isinstance(name, str):
            # legacy: the driver is opened on `__aenter__`
            self.device_name = name
            self._legacy_name = name
        else:
            self._opened_driver = name

    @property
    def _driver(self) -> TerminalDriver:
        if self._opened_driver is None:
            raise ActorNotOpenedError(BrowserTerminalHandle, self.device_name)
        return self._opened_driver

    # kept for backward compatibility, no-op for instances created by `BrowserTerminalHandle`
    async def __aenter__(self) -> typing.Self:
        if self._legacy_name is not None:
            Driver = get_driver()
            self._opened_driver = await self._exit_stack.enter_async_context(Driver.open(name=self._legacy_name))
        return self

    async def __aexit__(
        self, exc_type: type[BaseException] | None, exc_val: BaseException | None, exc_tb: TracebackType | None
    ) -> None:
        if self._legacy_name is not None:
            self._opened_driver = None
        await self._exit_stack.__aexit__(exc_type, exc_val, exc_tb)

    async def user_io_print(self, message: str) -> None:
        return await self._driver.print(message)

    async def user_io_alert(self, message: str, *, cancellable: bool = False) -> None:
        return await self._driver.alert(message, cancellable=cancellable)

    async def user_io_prompt[T: (str, float, int, bool, NamedColor, Direction)](
        self,
        message: str,
        _type: type[T],
        options: list[T],
        *,
        cancellable: bool = False,
    ) -> T:
        return await self._driver.prompt(message, _type, options, cancellable=cancellable)


class BrowserTerminalHandle:
    """
    Opens a connection to the browser terminal with the given name.
    """

    def __init__(self, *, name: str = IMPLICIT_BROWSER_TERMINAL_NAME) -> None:
        self._name = name
        self._exit_stack = contextlib.AsyncExitStack()

    @property
    def name(self) -> str:
        return self._name

    async def __aenter__(self) -> BrowserTerminal:
        Driver = get_driver()
        driver = await self._exit_stack.enter_async_context(Driver.open(name=self._name))
        return BrowserTerminal(driver)

    async def __aexit__(
        self, exc_type: type[BaseException] | None, exc_val: BaseException | None, exc_tb: TracebackType | None
    ) -> None:
        await self._exit_stack.__aexit__(exc_type, exc_val, exc_tb)
