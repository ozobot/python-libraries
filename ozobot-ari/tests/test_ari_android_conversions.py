from __future__ import annotations

import dataclasses
import enum
import sys
import types


def _fake_robot_bridge() -> types.ModuleType:
    """
    Stand-in of `ozobot.ari._robot_bridge` (a built-in module of the Android application) - its
    enums and its stream values, as its stub declares them.
    """

    @dataclasses.dataclass(frozen=True)
    class ColorReading:
        color: object
        timestamp: int

    @dataclasses.dataclass(frozen=True)
    class Intersection:
        directions: object

    @dataclasses.dataclass(frozen=True)
    class ColorCode:
        colors: list[object]

    @dataclasses.dataclass(frozen=True)
    class Proximity:
        value: int
        timestamp: int

    @dataclasses.dataclass(frozen=True)
    class IrMessage:
        message: int
        intensity: int
        timestamp: int

    @dataclasses.dataclass(frozen=True)
    class TimeOfFlight:
        distance: float
        deviation: float
        timestamp: int

    module = types.ModuleType("ozobot.ari._robot_bridge")
    module.__dict__.update(
        LineDirection=enum.Flag("LineDirection", ["LEFT", "STRAIGHT", "RIGHT", "BACKWARD"]),
        LineAction=enum.Enum("LineAction", ["FOLLOW", "NONE"], start=0),
        Color=enum.Enum("Color", ["GREEN", "BLACK", "RED", "BLUE", "WHITE"], start=0),
        IrSide=enum.Enum("IrSide", ["LEFT", "RIGHT"], start=0),
        Led=enum.Flag(
            "Led",
            [
                "BACK",
                "BUTTON",
                "FRONT_CENTER",
                "FRONT_LEFT",
                "FRONT_LEFT_CENTER",
                "FRONT_RIGHT",
                "FRONT_RIGHT_CENTER",
                "TOP",
            ],
        ),
        ColorReading=ColorReading,
        Intersection=Intersection,
        ColorCode=ColorCode,
        Proximity=Proximity,
        IrMessage=IrMessage,
        TimeOfFlight=TimeOfFlight,
    )
    return module


# stream values are created by the stand-in (not creatable in Python otherwise)
fake = sys.modules.setdefault("ozobot.ari._robot_bridge", _fake_robot_bridge())

import pytest
from ozobot.ari import _robot_bridge
from ozobot.ari.driver import android_conversions
from ozobot.linefollower.datatypes import (
    ColorCode,
    Direction,
    IRMessage,
    LEDMask,
    NamedColor,
    TimeOfFlight,
)


@pytest.mark.parametrize(
    ["direction", "android_direction"],
    argvalues=[
        (Direction.STRAIGHT, _robot_bridge.LineDirection.STRAIGHT),
        (Direction.BACKWARD, _robot_bridge.LineDirection.BACKWARD),
        (Direction.LEFT, _robot_bridge.LineDirection.LEFT),
        (Direction.RIGHT, _robot_bridge.LineDirection.RIGHT),
    ],
    ids=lambda x: repr(x),
)
def test_direction_to_android(direction: Direction, android_direction: _robot_bridge.LineDirection) -> None:
    assert android_conversions.direction_to_android(direction) == android_direction


@pytest.mark.parametrize("direction", [Direction(0), Direction.LEFT | Direction.RIGHT], ids=lambda x: repr(x))
def test_direction_to_android_needs_exactly_one_direction(direction: Direction) -> None:
    with pytest.raises(ValueError):
        android_conversions.direction_to_android(direction)


def test_line_action_to_android() -> None:
    assert android_conversions.line_action_to_android(True) == _robot_bridge.LineAction.FOLLOW
    assert android_conversions.line_action_to_android(False) == _robot_bridge.LineAction.NONE


@pytest.mark.parametrize(
    ["android_directions", "intersection"],
    argvalues=[
        (_robot_bridge.LineDirection(0), Direction(0)),
        (
            _robot_bridge.LineDirection.LEFT
            | _robot_bridge.LineDirection.STRAIGHT
            | _robot_bridge.LineDirection.BACKWARD,
            Direction.LEFT | Direction.STRAIGHT | Direction.BACKWARD,
        ),
        (_robot_bridge.LineDirection.RIGHT, Direction.RIGHT),
    ],
    ids=lambda x: repr(x),
)
def test_intersection_from_android(android_directions: _robot_bridge.LineDirection, intersection: Direction) -> None:
    assert android_conversions.intersection_from_android(fake.Intersection(android_directions)) == intersection


@pytest.mark.parametrize(
    ["android_color", "color"],
    argvalues=[
        (_robot_bridge.Color.GREEN, NamedColor.GREEN),
        (_robot_bridge.Color.BLACK, NamedColor.BLACK),
        (_robot_bridge.Color.RED, NamedColor.RED),
        (_robot_bridge.Color.BLUE, NamedColor.BLUE),
        (_robot_bridge.Color.WHITE, NamedColor.WHITE),
        (None, None),
    ],
    ids=lambda x: repr(x),
)
def test_color_from_android(android_color: _robot_bridge.Color | None, color: NamedColor | None) -> None:
    assert android_conversions.color_from_android(android_color) == color


def test_color_code_from_android() -> None:
    red, green, blue = _robot_bridge.Color.RED, _robot_bridge.Color.GREEN, _robot_bridge.Color.BLUE
    assert android_conversions.color_code_from_android(fake.ColorCode([red, green, blue])) == ColorCode(
        colors=(NamedColor.RED, NamedColor.GREEN, NamedColor.BLUE)
    )
    assert android_conversions.color_code_from_android(fake.ColorCode([red, None, blue])) is None


def test_color_sample_from_android() -> None:
    sample = android_conversions.color_sample_from_android(fake.ColorReading(_robot_bridge.Color.BLACK, 1234))
    assert sample.value == NamedColor.BLACK
    assert sample.timestamp == 1234

    assert android_conversions.color_sample_from_android(fake.ColorReading(None, 5)).value is None


def test_obstacle_sample_from_android() -> None:
    sample = android_conversions.obstacle_sample_from_android(fake.Proximity(value=42, timestamp=1234))
    assert sample.value == 42.0
    assert isinstance(sample.value, float)
    assert sample.timestamp == 1234


def test_ir_message_sample_from_android() -> None:
    sample = android_conversions.ir_message_sample_from_android(
        fake.IrMessage(message=253, intensity=7, timestamp=1234)
    )
    assert sample.value == IRMessage(message=253, intensity=7)
    assert sample.timestamp == 1234


def test_time_of_flight_sample_from_android() -> None:
    sample = android_conversions.time_of_flight_sample_from_android(
        fake.TimeOfFlight(distance=0.25, deviation=0.002, timestamp=1234)
    )
    assert sample.value == TimeOfFlight(distance_mm=250.0, deviation_mm=2.0)
    assert sample.timestamp == 1234


@pytest.mark.parametrize(
    ["mask", "leds"],
    argvalues=[
        (LEDMask.FRONT_CENTER, _robot_bridge.Led.FRONT_CENTER),
        (LEDMask.FRONT_LEFT, _robot_bridge.Led.FRONT_LEFT),
        (LEDMask.FRONT_LEFT_CENTER, _robot_bridge.Led.FRONT_LEFT_CENTER),
        (LEDMask.FRONT_RIGHT, _robot_bridge.Led.FRONT_RIGHT),
        (LEDMask.FRONT_RIGHT_CENTER, _robot_bridge.Led.FRONT_RIGHT_CENTER),
        (LEDMask.TOP, _robot_bridge.Led.TOP),
        (LEDMask.BACK, _robot_bridge.Led.BACK),
        (LEDMask.BUTTON, _robot_bridge.Led.BUTTON),
        (LEDMask.TOP | LEDMask.BACK, _robot_bridge.Led.TOP | _robot_bridge.Led.BACK),
        (LEDMask(0), _robot_bridge.Led(0)),
    ],
    ids=lambda x: repr(x),
)
def test_leds_to_android(mask: LEDMask, leds: _robot_bridge.Led) -> None:
    assert android_conversions.leds_to_android(mask) == leds


def test_leds_to_android_all() -> None:
    # every LED of the library is an LED of the robot bridge
    assert android_conversions.leds_to_android(LEDMask.ALL_ROBOT) == ~_robot_bridge.Led(0)


@pytest.mark.parametrize(
    ["prompt_type", "options", "android_options"],
    argvalues=[
        (bool, [True, False], [True, False]),
        (int, [1, 42, True], [1, 42, 1]),
        (float, [1.5, 2], [1.5, 2.0]),
        (str, ["Hello", "World"], ["Hello", "World"]),
        (NamedColor, [NamedColor.RED, NamedColor.WHITE], [_robot_bridge.Color.RED, _robot_bridge.Color.WHITE]),
        (
            Direction,
            [Direction.LEFT, Direction.BACKWARD],
            [_robot_bridge.LineDirection.LEFT, _robot_bridge.LineDirection.BACKWARD],
        ),
    ],
    ids=lambda x: repr(x),
)
def test_prompt_options_to_android(
    prompt_type: type[object], options: list[object], android_options: _robot_bridge.PromptOptions
) -> None:
    converted = android_conversions.prompt_options_to_android(prompt_type, options)
    assert converted == android_options
    # the type picks the overload of `userIoPrompt` - True of an int prompt has to be 1
    assert [type(option) for option in converted] == [type(option) for option in android_options]


@pytest.mark.parametrize(
    ["prompt_type", "options"],
    argvalues=[
        (str, ["Hello", 1]),
        (int, [1, 1.5]),
        (float, [1.5, "2"]),
        (bool, [True, 1]),
        (NamedColor, [NamedColor.RED, "Red"]),
        (Direction, [Direction.LEFT, "Left"]),
        (bytes, [b"Hello"]),
    ],
    ids=lambda x: repr(x),
)
def test_prompt_options_to_android_invalid(prompt_type: type[object], options: list[object]) -> None:
    with pytest.raises(TypeError):
        android_conversions.prompt_options_to_android(prompt_type, options)
