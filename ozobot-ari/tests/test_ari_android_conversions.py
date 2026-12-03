from __future__ import annotations

import typing

import pytest
from ozobot.ari.driver import android_conversions
from ozobot.linefollower.datatypes import ColorCode, Direction, IRMessage, LEDMask, NamedColor, TimeOfFlight

if typing.TYPE_CHECKING:
    from ozobot.ari._robot_bridge import ColorName, IntersectionEvent, LineDirection, PromptOptions


@pytest.mark.parametrize(
    ["direction", "android_direction"],
    argvalues=[
        (Direction.STRAIGHT, "Straight"),
        (Direction.BACKWARD, "Backward"),
        (Direction.LEFT, "Left"),
        (Direction.RIGHT, "Right"),
    ],
    ids=lambda x: repr(x),
)
def test_direction_to_android(direction: Direction, android_direction: LineDirection) -> None:
    assert android_conversions.direction_to_android(direction) == android_direction


@pytest.mark.parametrize("direction", [Direction(0), Direction.LEFT | Direction.RIGHT], ids=lambda x: repr(x))
def test_direction_to_android_needs_exactly_one_direction(direction: Direction) -> None:
    with pytest.raises(ValueError):
        android_conversions.direction_to_android(direction)


def test_line_action_to_android() -> None:
    assert android_conversions.line_action_to_android(True) == "Follow"
    assert android_conversions.line_action_to_android(False) == "DoNotFollow"


@pytest.mark.parametrize(
    ["event", "intersection"],
    argvalues=[
        (
            {"type": "Intersection", "left": False, "right": False, "straight": False, "backward": False},
            Direction(0),
        ),
        (
            {"type": "Intersection", "left": True, "right": False, "straight": True, "backward": True},
            Direction.LEFT | Direction.STRAIGHT | Direction.BACKWARD,
        ),
        (
            {"type": "Intersection", "left": False, "right": True, "straight": False, "backward": False},
            Direction.RIGHT,
        ),
    ],
    ids=lambda x: repr(x),
)
def test_intersection_from_android(event: IntersectionEvent, intersection: Direction) -> None:
    assert android_conversions.intersection_from_android(event) == intersection


@pytest.mark.parametrize(
    ["android_color", "color"],
    argvalues=[
        ("Green", NamedColor.GREEN),
        ("Black", NamedColor.BLACK),
        ("Red", NamedColor.RED),
        ("Blue", NamedColor.BLUE),
        ("White", NamedColor.WHITE),
        (None, None),
    ],
    ids=lambda x: repr(x),
)
def test_color_from_android(android_color: ColorName | None, color: NamedColor | None) -> None:
    assert android_conversions.color_from_android(android_color) == color


def test_color_code_from_android() -> None:
    assert android_conversions.color_code_from_android(["Red", "Green", "Blue"]) == ColorCode(
        colors=(NamedColor.RED, NamedColor.GREEN, NamedColor.BLUE)
    )
    assert android_conversions.color_code_from_android(["Red", None, "Blue"]) is None


def test_color_sample_from_android() -> None:
    sample = android_conversions.color_sample_from_android({"color": "Black", "timestamp": 1234})
    assert sample.value == NamedColor.BLACK
    assert sample.timestamp == 1234

    assert android_conversions.color_sample_from_android({"color": None, "timestamp": 5}).value is None


def test_obstacle_sample_from_android() -> None:
    sample = android_conversions.obstacle_sample_from_android({"value": 42, "timestamp": 1234})
    assert sample.value == 42.0
    assert isinstance(sample.value, float)
    assert sample.timestamp == 1234


def test_ir_message_sample_from_android() -> None:
    sample = android_conversions.ir_message_sample_from_android({"message": 253, "intensity": 7, "timestamp": 1234})
    assert sample.value == IRMessage(message=253, intensity=7)
    assert sample.timestamp == 1234


def test_time_of_flight_sample_from_android() -> None:
    sample = android_conversions.time_of_flight_sample_from_android(
        {"distance": 0.25, "deviation": 0.002, "timestamp": 1234}
    )
    assert sample.value == TimeOfFlight(distance_mm=250.0, deviation_mm=2.0)
    assert sample.timestamp == 1234


@pytest.mark.parametrize(
    ["mask", "leds"],
    argvalues=[
        (LEDMask.FRONT_CENTER, ["frontCenter"]),
        (LEDMask.FRONT_LEFT, ["frontLeft"]),
        (LEDMask.FRONT_LEFT_CENTER, ["frontLeftCenter"]),
        (LEDMask.FRONT_RIGHT, ["frontRight"]),
        (LEDMask.FRONT_RIGHT_CENTER, ["frontRightCenter"]),
        (LEDMask.TOP, ["top"]),
        (LEDMask.BACK, ["back"]),
        (LEDMask.BUTTON, ["button"]),
        (LEDMask.TOP | LEDMask.BACK, ["top", "back"]),
        (LEDMask(0), []),
    ],
    ids=lambda x: repr(x),
)
def test_leds_to_android(mask: LEDMask, leds: list[str]) -> None:
    assert android_conversions.leds_to_android(mask) == leds


def test_leds_to_android_all() -> None:
    # every LED has a name of the robot bridge (`Led` of OzobotBridge.kt)
    assert set(android_conversions.leds_to_android(LEDMask.ALL_ROBOT)) == {
        "back",
        "button",
        "frontCenter",
        "frontLeft",
        "frontLeftCenter",
        "frontRight",
        "frontRightCenter",
        "top",
    }


@pytest.mark.parametrize(
    ["prompt_type", "options", "android_options"],
    argvalues=[
        (str, ["Hello", "World"], {"type": "Text", "options": ["Hello", "World"]}),
        (int, [1, 42, True], {"type": "Integer", "options": [1, 42, 1]}),
        (float, [1.5, 2], {"type": "Decimal", "options": [1.5, 2.0]}),
        (bool, [True, False], {"type": "Boolean", "options": [True, False]}),
        (NamedColor, [NamedColor.RED, NamedColor.WHITE], {"type": "Color", "options": ["Red", "White"]}),
        (Direction, [Direction.LEFT, Direction.BACKWARD], {"type": "Direction", "options": ["Left", "Backward"]}),
    ],
    ids=lambda x: repr(x),
)
def test_prompt_options_to_android(
    prompt_type: type[object], options: list[object], android_options: PromptOptions
) -> None:
    converted = android_conversions.prompt_options_to_android(prompt_type, options)
    assert converted == android_options
    assert [type(option) for option in converted["options"]] == [type(option) for option in android_options["options"]]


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
