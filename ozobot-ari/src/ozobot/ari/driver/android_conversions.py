"""
Conversions between the library types and the values of the Android robot bridge
(`ozobot.ari._robot_bridge`, see its stub).
"""

from __future__ import annotations

import typing

from ozobot.linefollower.datatypes import ColorCode, Direction, LEDMask, NamedColor, Sample

if typing.TYPE_CHECKING:
    from ozobot.ari._robot_bridge import ColorName, ColorReading, IntersectionEvent, LineAction, LineDirection

# names of the LEDs - keep in sync with `Led` of the robot bridge (OzobotBridge.kt)
_LEDS: dict[LEDMask, str] = {
    LEDMask.FRONT_CENTER: "frontCenter",
    LEDMask.FRONT_LEFT: "frontLeft",
    LEDMask.FRONT_LEFT_CENTER: "frontLeftCenter",
    LEDMask.FRONT_RIGHT: "frontRight",
    LEDMask.FRONT_RIGHT_CENTER: "frontRightCenter",
    LEDMask.TOP: "top",
    LEDMask.BACK: "back",
    LEDMask.BUTTON: "button",
}


def direction_to_android(direction: Direction) -> LineDirection:
    if not len(direction) == 1:
        raise ValueError("Direction attribute needs to define exactly one direction")

    match direction:
        case Direction.LEFT:
            return "Left"
        case Direction.RIGHT:
            return "Right"
        case Direction.STRAIGHT:
            return "Straight"
        case Direction.BACKWARD:
            return "Backward"
        case _:
            typing.assert_never(direction)


def line_action_to_android(follow: bool) -> LineAction:
    return "Follow" if follow else "DoNotFollow"


def intersection_from_android(event: IntersectionEvent) -> Direction:
    intersection = Direction(0)

    if event["backward"]:
        intersection |= Direction.BACKWARD
    if event["straight"]:
        intersection |= Direction.STRAIGHT
    if event["left"]:
        intersection |= Direction.LEFT
    if event["right"]:
        intersection |= Direction.RIGHT

    return intersection


def color_from_android(color: ColorName | None) -> NamedColor | None:
    match color:
        case "Green":
            return NamedColor.GREEN
        case "Black":
            return NamedColor.BLACK
        case "Red":
            return NamedColor.RED
        case "Blue":
            return NamedColor.BLUE
        case "White":
            return NamedColor.WHITE
        case None:
            return None
        case _:
            typing.assert_never(color)


def color_code_from_android(colors: typing.Sequence[ColorName | None]) -> ColorCode | None:
    """Color code - None when any of its colors is unknown."""
    named_colors: list[NamedColor] = []
    for color in colors:
        named_color = color_from_android(color)
        if named_color is None:
            return None
        named_colors.append(named_color)

    return ColorCode(colors=tuple(named_colors))


def color_sample_from_android(reading: ColorReading) -> Sample[NamedColor | None]:
    return Sample(color_from_android(reading["color"]), reading["timestamp"])


def leds_to_android(mask: LEDMask) -> list[str]:
    """Names of the LEDs selected by the mask."""
    return [_LEDS[led] for led in mask]


def prompt_option_to_android(option: str | float | int | bool | NamedColor | Direction) -> str:
    """Label of a user_io_prompt option shown to the user ("Left", "Green", "42", ...)."""
    if isinstance(option, NamedColor):
        return option.name
    if isinstance(option, Direction):
        return direction_to_android(option)
    return str(option)
