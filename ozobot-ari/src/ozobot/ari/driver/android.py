from __future__ import annotations

import asyncio
import contextlib
import math
import typing

from ozobot.ari import _robot_bridge, conversions
from ozobot.ari.driver.shared import TransportBackend, geometry
from ozobot.ari.protocol import types
from ozobot.linefollower import Direction, LEDMask, NamedColor
from ozobot.linefollower.api.data_access import (
    EventWatcher,
    EventWatcherQueue,
    WatcherOutputContainer,
    WatcherOutputContainerRunner,
    deduplicate_samples,
)
from ozobot.linefollower.datatypes import ColorCode, IRMessage, Sample, SampleWithoutTimestamp, TimeOfFlight


class AriAndroidLineFollowingSpeed:
    """Line-following speed in mm/s."""

    async def read(self) -> float:
        return await _robot_bridge.getLineNavigationSpeed() * 1000

    async def write(self, data: float) -> None:
        await _robot_bridge.setLineNavigationSpeed(data / 1000)


class AriAndroidColorSensor:
    """Classified color of a color sensor, read from the memory snapshots of the robot."""

    def __init__(self, sensor: typing.Literal["lineColor", "surfaceColor"]) -> None:
        self._sensor = sensor

    async def read(self) -> Sample[NamedColor | None]:
        async with contextlib.aclosing(_robot_bridge.memory()) as snapshots:
            return self._sample(await anext(snapshots))

    @contextlib.asynccontextmanager
    async def watch(self) -> typing.AsyncIterator[WatcherOutputContainer[Sample[NamedColor | None]]]:
        async def _samples() -> typing.AsyncGenerator[Sample[NamedColor | None]]:
            async with contextlib.aclosing(_robot_bridge.memory()) as snapshots:
                async for snapshot in snapshots:
                    yield self._sample(snapshot)

        async with WatcherOutputContainerRunner[Sample[NamedColor | None]]() as container_runner:
            # the snapshots are polled - only new measurements of the sensor are emitted
            await container_runner.start(deduplicate_samples(_samples()))
            yield container_runner.output_container

    def _sample(self, snapshot: _robot_bridge.MemorySnapshot) -> Sample[NamedColor | None]:
        reading = snapshot[self._sensor]
        color = reading["color"]
        return Sample(None if color is None else conversions.color_from_protocol(color), reading["timestamp"])


class AriAndroidUnavailableSensor[T]:
    """Sensor the Android robot does not provide - reading or watching it fails."""

    def __init__(self, name: str) -> None:
        self._name = name

    async def read(self) -> T:
        raise NotImplementedError(f"{self._name} is not available on Android")

    def watch(self) -> contextlib.AbstractAsyncContextManager[WatcherOutputContainer[T]]:
        raise NotImplementedError(f"{self._name} is not available on Android")


class AriAndroidMemoryRegions:
    def __init__(self) -> None:
        self.intersection_queue = EventWatcherQueue(SampleWithoutTimestamp(Direction(0)))
        self.intersection = EventWatcher(self.intersection_queue)

        self.color_code_queue = EventWatcherQueue(SampleWithoutTimestamp(ColorCode(colors=tuple())))
        self.color_code = EventWatcher(self.color_code_queue)

        self.line_following_speed = AriAndroidLineFollowingSpeed()

        self.line_color = AriAndroidColorSensor("lineColor")
        self.surface_color = AriAndroidColorSensor("surfaceColor")

        self.obstacle_left_front = AriAndroidUnavailableSensor[Sample[float]]("obstacle_left_front")
        self.obstacle_right_front = AriAndroidUnavailableSensor[Sample[float]]("obstacle_right_front")
        self.ir_message_left_front = AriAndroidUnavailableSensor[Sample[IRMessage]]("ir_message_left_front")
        self.ir_message_right_front = AriAndroidUnavailableSensor[Sample[IRMessage]]("ir_message_right_front")
        self.time_of_flight = AriAndroidUnavailableSensor[Sample[TimeOfFlight]]("time_of_flight")

        self.geometry = geometry


class AriAndroidDriver:
    @property
    def memory(self) -> AriAndroidMemoryRegions:
        return self._memory

    def __init__(self) -> None:
        self._memory = AriAndroidMemoryRegions()

    @classmethod
    @contextlib.asynccontextmanager
    async def open(
        cls,
        *,
        address: str | None = None,
        id: str | None = None,
        name: str | None = None,
        connection_key: str | None = None,
        transport_backend: TransportBackend = "auto",
    ) -> typing.AsyncIterator[AriAndroidDriver]:
        # The driver controls the robot it runs on - there is nothing to select or connect to. The
        # parameters exist only for the callers passing them unset (AriHandle).
        selection = {"address": address, "id": id, "name": name, "connection_key": connection_key}
        if unsupported := [key for key, value in selection.items() if value is not None]:
            raise ValueError(f"Not supported by the Android driver: {', '.join(unsupported)}")
        if transport_backend != "auto":
            raise ValueError(f"Invalid transport_backend for the Android driver: {transport_backend!r} (only 'auto')")
        yield cls()

    async def move(self, distance_mm: float, speed_mmps: float) -> None:
        await _robot_bridge.moveStraight(distance_mm / 1000, speed_mmps / 1000)

    async def rotate(self, angle_deg: float, angular_speed_degps: float) -> None:
        await _robot_bridge.rotate(math.radians(angle_deg), math.radians(angular_speed_degps))

    async def velocity(self, linear_mmps: float, angular_degps: float, duration_ms: int) -> None:
        async with _robot_bridge.setVelocity(linear_mmps / 1000, math.radians(angular_degps)) as _:
            await asyncio.sleep(duration_ms / 1000)

    async def play_tone(self, frequency_hz: int, duration_ms: int) -> None:
        await _robot_bridge.playTone(frequency_hz, duration_ms / 1000)

    async def play_audio_asset(self, audio_name: str) -> None:
        await _robot_bridge.playAudio(audio_name)

    async def set_led(self, mask: LEDMask, red: float, green: float, blue: float) -> None:
        leds = [name for name, selected in conversions.led_to_protocol(mask) if selected]
        await _robot_bridge.setLed(leds, red, green, blue)

    async def line_navigation(self, direction: Direction, follow: bool) -> None:
        protocol_direction = conversions.intersection_direction_to_protocol(direction)
        async with contextlib.aclosing(
            _robot_bridge.navigateLine(protocol_direction, "Follow" if follow else "DoNotFollow")
        ) as events:
            async for event in events:
                if event["type"] == "Intersection":
                    intersection = conversions.intersection_bitmap_from_protocol(
                        types.Intersection(
                            left=event["left"],
                            right=event["right"],
                            straight=event["straight"],
                            backward=event["backward"],
                        )
                    )
                    await self._memory.intersection_queue.write(SampleWithoutTimestamp(intersection))
                    return
                elif event["type"] == "ColorCode":
                    color_code = conversions.color_code_from_protocol(event["colors"])
                    if color_code:
                        await self._memory.color_code_queue.write(SampleWithoutTimestamp(color_code))

    async def user_io_print(self, message: str) -> None:
        await _robot_bridge.userIoPrint(message)

    async def user_io_alert(self, message: str, *, cancellable: bool = False) -> None:
        await _robot_bridge.userIoAlert(message, cancellable)

    async def user_io_prompt[T: (str, float, int, bool, NamedColor, Direction)](
            self,
            message: str,
            _type: type[T],
            options: list[T],
            *,
            cancellable: bool = False,
    ) -> T:
        index = await _robot_bridge.userIoPrompt(
            message, [_prompt_option_label(option) for option in options], cancellable
        )
        return options[index]


def _prompt_option_label(option: str | float | int | bool | NamedColor | Direction) -> str:
    """Label of a user_io_prompt option shown to the user ("Left", "Green", "42", ...)."""
    if isinstance(option, NamedColor):
        return option.name
    if isinstance(option, Direction):
        return conversions.intersection_direction_to_protocol(option)
    return str(option)
