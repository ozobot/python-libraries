from __future__ import annotations

import typing

import pytest
from ozobot.ari.driver import android_conversions
from ozobot.linefollower.datatypes import ColorCode, Direction, LEDMask, NamedColor

if typing.TYPE_CHECKING:
    from ozobot.ari._robot_bridge import ColorName, IntersectionEvent, LineDirection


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
    ["option", "label"],
    argvalues=[
        (Direction.LEFT, "Left"),
        (NamedColor.RED, "Red"),
        ("Hello", "Hello"),
        (42, "42"),
        (1.5, "1.5"),
        (True, "True"),
    ],
    ids=lambda x: repr(x),
)
def test_prompt_option_to_android(option: str | float | int | bool | NamedColor | Direction, label: str) -> None:
    assert android_conversions.prompt_option_to_android(option) == label
