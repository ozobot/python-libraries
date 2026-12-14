from __future__ import annotations

import typing

from ozobot.actors.actors import ActorDispatcher, context
from ozobot.linefollower.api.core import LineFollower
from ozobot.linefollower.api.data_access import WatcherOutputContainer
from ozobot.linefollower.api.light_effects import LightEffects
from ozobot.linefollower.api.special_moves import SpecialMoves
from ozobot.linefollower.datatypes import Color, Direction, LEDMask, NamedColor, TAudio, TNote
from ozobot.linefollower.driver.interface import ReadableRegion, ReadableWatchableRegion, VirtualMemoryRegions


class _ProxyDataAccessRead[T]:
    def __init__(self, dispatcher: ActorDispatcher, value_type: type[ReadableRegion[T]], name: str) -> None:
        self._dispatcher = dispatcher
        self._value_type = value_type
        self._name = name

    async def read(self) -> T:
        obj = self._dispatcher.get_property(self._value_type, self._name)
        return await obj.read()


class _ProxyDataWatcher[T]:
    def __init__(self, dispatcher: ActorDispatcher, value_type: type[ReadableWatchableRegion[T]], name: str) -> None:
        self._dispatcher = dispatcher
        self._value_type = value_type
        self._name = name

    async def read(self) -> T:
        obj = self._dispatcher.get_property(self._value_type, self._name)
        return await obj.read()

    async def watch(self) -> typing.AsyncIterator[WatcherOutputContainer[T]]:
        obj = self._dispatcher.get_property(self._value_type, self._name)
        async with obj.watch() as reader:
            yield reader


class _ProxyVirtualMemoryRegions:
    def __getattr__(self, name: str) -> typing.Any:
        data = context.dispatcher.get_property(object, "data")
        if hasattr(data, name):
            return getattr(data, name)

        raise AttributeError(f"'data' has no attribute '{name}'")


data: VirtualMemoryRegions = _ProxyVirtualMemoryRegions()


class _ProxyNamespace:
    """
    Proxy for a namespace property of the robot, such as `special_moves`.

    Each attribute access is resolved by using the active actor dispatcher.
    """

    def __init__(self, name: str) -> None:
        self._name = name

    def __getattr__(self, name: str) -> typing.Any:
        # do not resolve special attributes, introspection (e.g., by `inspect` or `unittest.mock`) must not
        # depend on the dispatcher state
        if name.startswith("__"):
            raise AttributeError(name)

        namespace = context.dispatcher.get_property(object, self._name)
        return getattr(namespace, name)


special_moves = typing.cast(SpecialMoves, _ProxyNamespace("special_moves"))
light_effects = typing.cast(LightEffects, _ProxyNamespace("light_effects"))


class _ProxyLastIntersection:
    """
    Proxy for the last intersection property.

    Use :py:meth:`get` to retrieve the last intersection by using the active actor dispatcher.
    """

    def get(self) -> typing.Any:
        return context.dispatcher.get_property(object, "_last_intersection")


last_intersection: _ProxyLastIntersection = _ProxyLastIntersection()


async def move(distance_mm: float, speed_mmps: float) -> None:
    return await context.dispatcher.acall(LineFollower.move, distance_mm, speed_mmps)


async def rotate(angle_deg: float, angular_speed_degps: float) -> None:
    return await context.dispatcher.acall(LineFollower.rotate, angle_deg, angular_speed_degps)


async def set_velocity(linear_mmps: float, angular_degps: float, duration_s: float) -> None:
    return await context.dispatcher.acall(LineFollower.set_velocity, linear_mmps, angular_degps, duration_s)


async def play_tone(frequency_hz: int, duration_s: float) -> None:
    return await context.dispatcher.acall(LineFollower.play_tone, frequency_hz, duration_s)


async def play_note(note: TNote, octave: int, duration_s: float) -> None:
    return await context.dispatcher.acall(LineFollower.play_note, note, octave, duration_s)


async def play_midi(midi_number: int, duration_s: float) -> None:
    return await context.dispatcher.call(LineFollower.play_midi, midi_number, duration_s)


async def play_audio(name: TAudio) -> None:
    return await context.dispatcher.acall(LineFollower.play_audio, name)


async def set_led(mask: LEDMask, color: Color) -> None:
    return await context.dispatcher.acall(LineFollower.set_led, mask, color)


async def say_number(number: int) -> None:
    return await context.dispatcher.acall(LineFollower.say_number, number)


async def say_direction(direction: Direction) -> None:
    return await context.dispatcher.acall(LineFollower.say_direction, direction)


async def say_color(color: NamedColor) -> None:
    return await context.dispatcher.acall(LineFollower.say_color, color)


async def follow_line(direction: Direction) -> Direction:
    return await context.dispatcher.acall(LineFollower.follow_line, direction)


async def face_line_direction(direction: Direction) -> None:
    return await context.dispatcher.acall(LineFollower.face_line_direction, direction)
