import contextlib
import math
import _robot_bridge


class AriAndroidMemoryRegions:
    def __init__(self, *a, **kw) -> None:
        raise NotImplemented()


class AriAndroidDriver:
    @property
    def memory(self) -> AriAndroidMemoryRegions:
        raise NotImplementedError()

    @classmethod
    @contextlib.asynccontextmanager
    async def open(cls, **kw) -> typing.AsyncIterator[AriAndroidDriver]:
        yield cls()

    async def move(self, distance_mm: float, speed_mmps: float) -> None:
        await _robot_bridge.moveStraight(distance_mm / 1000, speed_mmps / 1000)

    async def rotate(self, angle_deg: float, angular_speed_degps: float) -> None:
        await _robot_bridge.rotate(math.radians(angle_deg), math.radians(angular_speed_degps))

    async def velocity(self, linear_mmps: float, angular_degps: float, duration_ms: int) -> None:
        async with _robot_bridge.setVelocity(linear_mmps / 1000, math.radians(angular_degps)) as _:
            await asyncio.sleep(duration_ms / 1000)

    async def play_tone(self, frequency_hz: int, duration_ms: int) -> None:
        raise NotImplementedError()

    async def play_audio_asset(self, audio_name: str) -> None:
        raise NotImplementedError()

    async def set_led(self, mask: LEDMask, red: float, green: float, blue: float) -> None:
        raise NotImplementedError()

    async def line_navigation(self, direction: Direction, follow: bool) -> None:
        raise NotImplementedError()
        # async with contextlib.aclosing(_robot_bridge.navigateLine("straight", "follow")) as events:
        #     async for event in events:
        #         print(f"Line event: {event}", flush=True)
        #         if event["type"] == "intersection":
        #             break


    async def user_io_print(self, message: str) -> None:
        raise NotImplementedError()

    async def user_io_alert(self, message: str, *, cancellable: bool = False) -> None:
        raise NotImplementedError()

    async def user_io_prompt[T: (str, float, int, bool, NamedColor, Direction)](
            self,
            message: str,
            _type: type[T],
            options: list[T],
            *,
            cancellable: bool = False,
    ) -> T:
        raise NotImplementedError()
