from __future__ import annotations

import asyncio
import contextlib
import math
import typing

from ozobot.ari import _robot_bridge, conversions
from ozobot.ari.protocol import types
from ozobot.linefollower import Direction, LEDMask, NamedColor


class AriAndroidMemoryRegions:
    def __init__(self, *a, **kw) -> None:
        raise NotImplementedError()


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
        protocol_direction = conversions.intersection_direction_to_protocol(direction)
        async with contextlib.aclosing(
            _robot_bridge.navigateLine(protocol_direction, "Follow" if follow else "DoNotFollow")
        ) as events:
            async for event in events:
                if event["type"] == "Intersection":
                    _intersection = conversions.intersection_bitmap_from_protocol(
                        types.Intersection(
                            left=event["left"],
                            right=event["right"],
                            straight=event["straight"],
                            backward=event["backward"],
                        )
                    )
                    # TODO: push to queue
                    return
                elif event["type"] == "ColorCode":
                    _code = conversions.color_code_from_protocol(event["colors"])
                    # TODO: push to queue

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
