import contextlib
import typing
from types import TracebackType

from ozobot.common.platform import select_platform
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
    def __init__(self, name: str = IMPLICIT_BROWSER_TERMINAL_NAME) -> None:
        self.device_name = name
        self._exit_stack = contextlib.AsyncExitStack()

    async def __aenter__(self) -> typing.Self:
        Driver = get_driver()
        self._driver = await self._exit_stack.enter_async_context(Driver.open(name=self.device_name))
        return self

    async def __aexit__(
        self, exc_type: type[BaseException] | None, exc_val: BaseException | None, exc_tb: TracebackType | None
    ) -> None:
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
