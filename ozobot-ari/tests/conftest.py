from __future__ import annotations

import dataclasses
import enum
import sys
import types


def _fake_robot_bridge() -> types.ModuleType:
    """
    Stand-in of `ozobot.ari._robot_bridge` (a built-in module of the Android application) - its
    enums and its stream values, as its stub declares them. Lets the Android driver be imported and
    tested on the host. The stream values are created by it (not creatable in Python otherwise).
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
        API_REVISION=1,
    )
    return module


# installed before the test modules are imported (they import the Android driver)
sys.modules.setdefault("ozobot.ari._robot_bridge", _fake_robot_bridge())
