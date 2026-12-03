"""
Conversions between the library types and the types of the Android robot bridge
(`ozobot.ari._robot_bridge`, see its stub).
"""

from __future__ import annotations

import typing

from ozobot.ari import _robot_bridge
from ozobot.linefollower.datatypes import ColorCode, Direction, IRMessage, LEDMask, NamedColor, Sample, TimeOfFlight

if typing.TYPE_CHECKING:
    from ozobot.ari._robot_bridge import PromptOptions

_DIRECTIONS = {
    Direction.LEFT: _robot_bridge.LineDirection.LEFT,
    Direction.STRAIGHT: _robot_bridge.LineDirection.STRAIGHT,
    Direction.RIGHT: _robot_bridge.LineDirection.RIGHT,
    Direction.BACKWARD: _robot_bridge.LineDirection.BACKWARD,
}

_COLORS = {
    NamedColor.GREEN: _robot_bridge.Color.GREEN,
    NamedColor.BLACK: _robot_bridge.Color.BLACK,
    NamedColor.RED: _robot_bridge.Color.RED,
    NamedColor.BLUE: _robot_bridge.Color.BLUE,
    NamedColor.WHITE: _robot_bridge.Color.WHITE,
}
_COLORS_FROM_ANDROID = {android_color: color for color, android_color in _COLORS.items()}

_LEDS = {
    LEDMask.FRONT_CENTER: _robot_bridge.Led.FRONT_CENTER,
    LEDMask.FRONT_LEFT: _robot_bridge.Led.FRONT_LEFT,
    LEDMask.FRONT_LEFT_CENTER: _robot_bridge.Led.FRONT_LEFT_CENTER,
    LEDMask.FRONT_RIGHT: _robot_bridge.Led.FRONT_RIGHT,
    LEDMask.FRONT_RIGHT_CENTER: _robot_bridge.Led.FRONT_RIGHT_CENTER,
    LEDMask.TOP: _robot_bridge.Led.TOP,
    LEDMask.BACK: _robot_bridge.Led.BACK,
    LEDMask.BUTTON: _robot_bridge.Led.BUTTON,
}


def direction_to_android(direction: Direction) -> _robot_bridge.LineDirection:
    if not len(direction) == 1:
        raise ValueError("Direction attribute needs to define exactly one direction")
    return _DIRECTIONS[direction]


def line_action_to_android(follow: bool) -> _robot_bridge.LineAction:
    return _robot_bridge.LineAction.FOLLOW if follow else _robot_bridge.LineAction.NONE


def intersection_from_android(intersection: _robot_bridge.Intersection) -> Direction:
    directions = Direction(0)
    for direction, android_direction in _DIRECTIONS.items():
        if android_direction in intersection.directions:
            directions |= direction
    return directions


def color_from_android(color: _robot_bridge.Color | None) -> NamedColor | None:
    return None if color is None else _COLORS_FROM_ANDROID[color]


def color_code_from_android(color_code: _robot_bridge.ColorCode) -> ColorCode | None:
    """Color code - None when any of its colors is unknown."""
    named_colors: list[NamedColor] = []
    for color in color_code.colors:
        named_color = color_from_android(color)
        if named_color is None:
            return None
        named_colors.append(named_color)

    return ColorCode(colors=tuple(named_colors))


def color_sample_from_android(reading: _robot_bridge.ColorReading) -> Sample[NamedColor | None]:
    return Sample(color_from_android(reading.color), reading.timestamp)


def obstacle_sample_from_android(proximity: _robot_bridge.Proximity) -> Sample[float]:
    return Sample(float(proximity.value), proximity.timestamp)


def ir_message_sample_from_android(message: _robot_bridge.IrMessage) -> Sample[IRMessage]:
    return Sample(IRMessage(message=message.message, intensity=message.intensity), message.timestamp)


def time_of_flight_sample_from_android(time_of_flight: _robot_bridge.TimeOfFlight) -> Sample[TimeOfFlight]:
    return Sample(
        TimeOfFlight(distance_mm=time_of_flight.distance * 1000, deviation_mm=time_of_flight.deviation * 1000),
        time_of_flight.timestamp,
    )


def leds_to_android(mask: LEDMask) -> _robot_bridge.Led:
    leds = _robot_bridge.Led(0)
    for led in mask:
        leds |= _LEDS[led]
    return leds


def prompt_options_to_android(_type: type[object], options: typing.Sequence[object]) -> PromptOptions:
    """
    Options of a user_io_prompt of the given type - raises TypeError for an unsupported type or an
    option not of the type.
    """
    # bool first - a bool is an int as well
    if _type is bool:
        return [_prompt_option(option, bool) for option in options]
    if _type is int:
        return [int(_prompt_option(option, int)) for option in options]
    if _type is float:
        return [float(_prompt_option(option, int, float)) for option in options]
    if _type is str:
        return [_prompt_option(option, str) for option in options]
    if _type is NamedColor:
        return [_COLORS[_prompt_option(option, NamedColor)] for option in options]
    if _type is Direction:
        return [direction_to_android(_prompt_option(option, Direction)) for option in options]
    raise TypeError(f"Unsupported user_io_prompt type: {_type!r}")


def _prompt_option[T](option: object, *types: type[T]) -> T:
    if not isinstance(option, types):
        raise TypeError(f"user_io_prompt option {option!r} is not of type {' | '.join(t.__name__ for t in types)}")
    return option
