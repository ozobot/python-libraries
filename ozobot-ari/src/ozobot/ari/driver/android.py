from __future__ import annotations

import asyncio
import contextlib
import math
import threading
import typing

from ozobot.ari import _robot_bridge
from ozobot.ari.driver.android_conversions import (
    color_code_from_android,
    color_sample_from_android,
    direction_to_android,
    intersection_from_android,
    ir_message_sample_from_android,
    leds_to_android,
    line_action_to_android,
    obstacle_sample_from_android,
    prompt_options_to_android,
    time_of_flight_sample_from_android,
)
from ozobot.ari.driver.shared import TransportBackend, geometry
from ozobot.ari.exceptions import RobotAlreadyOpenError
from ozobot.linefollower import Direction, LEDMask, NamedColor
from ozobot.linefollower.api.data_access import (
    EventWatcher,
    EventWatcherQueue,
    WatcherOutputContainer,
    WatcherOutputContainerRunner,
    deduplicate_samples,
)
from ozobot.linefollower.datatypes import ColorCode, Sample, SampleWithoutTimestamp


class AriAndroidLineFollowingSpeed:
    """Line-following speed in mm/s."""

    async def read(self) -> float:
        return await _robot_bridge.getLineNavigationSpeed() * 1000

    async def write(self, data: float) -> None:
        await _robot_bridge.setLineNavigationSpeed(data / 1000)


class AriAndroidSensor[R, T]:
    """
    Sensor read from a stream of the robot bridge - reading takes its next reading, watching
    emits its new measurements (by the timestamp, the readings may repeat).
    """

    def __init__(
        self,
        readings: typing.Callable[[], typing.AsyncGenerator[R, None]],
        sample: typing.Callable[[R], Sample[T]],
    ) -> None:
        self._readings = readings
        self._sample = sample

    async def read(self) -> Sample[T]:
        async with contextlib.aclosing(self._readings()) as readings:
            return self._sample(await anext(readings))

    @contextlib.asynccontextmanager
    async def watch(self) -> typing.AsyncIterator[WatcherOutputContainer[Sample[T]]]:
        async def _samples() -> typing.AsyncGenerator[Sample[T]]:
            async with contextlib.aclosing(self._readings()) as readings:
                async for reading in readings:
                    yield self._sample(reading)

        async with WatcherOutputContainerRunner[Sample[T]]() as container_runner:
            await container_runner.start(deduplicate_samples(_samples()))
            yield container_runner.output_container


class AriAndroidMemoryRegions:
    def __init__(self) -> None:
        self.intersection_queue = EventWatcherQueue(SampleWithoutTimestamp(Direction(0)))
        self.intersection = EventWatcher(self.intersection_queue)

        self.color_code_queue = EventWatcherQueue(SampleWithoutTimestamp(ColorCode(colors=tuple())))
        self.color_code = EventWatcher(self.color_code_queue)

        self.line_following_speed = AriAndroidLineFollowingSpeed()

        self.line_color = AriAndroidSensor(
            lambda: _robot_bridge.memory(), lambda snapshot: color_sample_from_android(snapshot.line_color)
        )
        self.surface_color = AriAndroidSensor(
            lambda: _robot_bridge.memory(), lambda snapshot: color_sample_from_android(snapshot.surface_color)
        )

        left, right = _robot_bridge.IrSide.LEFT, _robot_bridge.IrSide.RIGHT
        self.obstacle_left_front = AriAndroidSensor(lambda: _robot_bridge.proximity(left), obstacle_sample_from_android)
        self.obstacle_right_front = AriAndroidSensor(
            lambda: _robot_bridge.proximity(right), obstacle_sample_from_android
        )
        self.ir_message_left_front = AriAndroidSensor(
            lambda: _robot_bridge.irMessage(left), ir_message_sample_from_android
        )
        self.ir_message_right_front = AriAndroidSensor(
            lambda: _robot_bridge.irMessage(right), ir_message_sample_from_android
        )
        self.time_of_flight = AriAndroidSensor(lambda: _robot_bridge.timeOfFlight(), time_of_flight_sample_from_android)

        self.geometry = geometry


class AriAndroidDriver:
    # Held while the driver is open - see open().
    _open_lock: typing.ClassVar[threading.Lock] = threading.Lock()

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

        # One open driver at a time: a program opening two robots would otherwise control the one
        # robot it runs on through both of them.
        if not cls._open_lock.acquire(blocking=False):
            raise RobotAlreadyOpenError()
        try:
            yield cls()
        finally:
            cls._open_lock.release()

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
        await _robot_bridge.setLed(leds_to_android(mask), red, green, blue)

    async def line_navigation(self, direction: Direction, follow: bool) -> None:
        async with contextlib.aclosing(
            _robot_bridge.navigateLine(direction_to_android(direction), line_action_to_android(follow))
        ) as events:
            async for event in events:
                if isinstance(event, _robot_bridge.Intersection):
                    intersection = intersection_from_android(event)
                    await self._memory.intersection_queue.write(SampleWithoutTimestamp(intersection))
                    return
                color_code = color_code_from_android(event)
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
        index = await _robot_bridge.userIoPrompt(message, prompt_options_to_android(_type, options), cancellable)
        return options[index]
