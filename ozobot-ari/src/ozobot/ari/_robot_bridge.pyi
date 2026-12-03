"""
Type stub of `ozobot.ari._robot_bridge` - the built-in module of robotbridge.cpp (robot
functionality backed by the OzobotBridge given to PythonRuntime).

Belongs to the ozobot-ari library as `ozobot/ari/_robot_bridge.pyi` (the module is a submodule of
its `ozobot.ari` package) - kept here until it is moved there, then remove it from here.

Keep in sync with the module definition in robotbridge.cpp and its types in robottypes.h (the
enums and the stream values mirror the Kotlin ones of OzobotBridge.kt). The type aliases
(LineEvent, PromptOptions) exist for type checking only.
"""

import enum
from asyncio import Future
from collections.abc import AsyncGenerator
from contextlib import AbstractAsyncContextManager
from typing import Final, overload

API_REVISION: Final[int]
"""Revision of the bridge API - see robotbridge.cpp. The application and ozobot-ari ship together
and must carry the same number (checked when ozobot-ari is imported on Android)."""

class LineDirection(enum.Flag):
    """Direction of the line navigation - a set of them for an intersection."""

    LEFT = 1
    STRAIGHT = 2
    RIGHT = 4
    BACKWARD = 8

class LineAction(enum.Enum):
    """What to do once the line navigation leaves the current position."""

    FOLLOW = 0
    NONE = 1

class Color(enum.Enum):
    """Classified color."""

    GREEN = 0
    BLACK = 1
    RED = 2
    BLUE = 3
    WHITE = 4

class IrSide(enum.Enum):
    """Front IR sensor."""

    LEFT = 0
    RIGHT = 1

class Led(enum.Flag):
    """LEDs of the robot - a set of them."""

    BACK = 1
    BUTTON = 2
    FRONT_CENTER = 4
    FRONT_LEFT = 8
    FRONT_LEFT_CENTER = 16
    FRONT_RIGHT = 32
    FRONT_RIGHT_CENTER = 64
    TOP = 128

# Values of the streams - read-only, not created in Python.

class ColorReading:
    """Classified color of a color sensor."""

    @property
    def color(self) -> Color | None:
        """The color, None for a color the bridge does not know."""
    @property
    def timestamp(self) -> int:
        """Timestamp of the robot - a new one marks a new measurement."""

class MemorySnapshot:
    """Snapshot of the robot sensors."""

    @property
    def line_color(self) -> ColorReading: ...
    @property
    def surface_color(self) -> ColorReading: ...

class Intersection:
    """The line navigation stopped at an intersection."""

    @property
    def directions(self) -> LineDirection:
        """The ways open from the intersection."""

class ColorCode:
    """The line navigation crossed a color code."""

    @property
    def colors(self) -> list[Color | None]:
        """Its colors, None for a color the bridge does not know."""

type LineEvent = Intersection | ColorCode

class Proximity:
    """Proximity of a front IR sensor."""

    @property
    def value(self) -> int:
        """Intensity of the IR light reflected from an obstacle."""
    @property
    def timestamp(self) -> int:
        """Timestamp of the robot - a new one marks a new measurement."""

class IrMessage:
    """IR message received by a front IR sensor."""

    @property
    def message(self) -> int:
        """The message, 0 - 255."""
    @property
    def intensity(self) -> int: ...
    @property
    def timestamp(self) -> int:
        """Timestamp of the robot - a new one marks a new message."""

class TimeOfFlight:
    """Distance measured by the time of flight sensor."""

    @property
    def distance(self) -> float:
        """Distance in meters."""
    @property
    def deviation(self) -> float:
        """Deviation of the distance in meters."""
    @property
    def timestamp(self) -> int:
        """Time of the reception in milliseconds (the sensor has no timestamps) - a new one marks a
        new measurement."""

type PromptOptions = list[bool] | list[int] | list[float] | list[Color] | list[LineDirection] | list[str]

class RobotBridgeError(RuntimeError):
    """
    A robot call failed - the robot functionality (JAVA side) threw an exception:

        try:
            await moveStraight(0.2, 0.05)
        except RobotBridgeError as error:
            print(error.java_class, error.java_message)
            print(error.java_traceback)
    """

    call: str
    """Name of the failed call ("moveStraight", "Velocity.change", ...)."""
    java_class: str | None
    """Class name of the JAVA exception (e.g. "java.lang.IllegalStateException"), None when the
    call failed without one (e.g. JAVA side not available)."""
    java_message: str | None
    """Message of the JAVA exception (None when it has none)."""
    java_traceback: str | None
    """Stack trace of the JAVA exception (None without one)."""

    def __init__(
        self, call: str, java_class: str | None, java_message: str | None, java_traceback: str | None
    ) -> None: ...

def moveStraight(distance: float, speed: float) -> Future[None]:
    """
    Move the robot straight - returns the asyncio.Future of the movement, done once the movement
    is done. The movement starts right away (await the future for its end).

    distance:   Distance in meters.
    speed:      Speed in meters per second.

    Cancelling the future (or the task awaiting it) cancels the movement (the Kotlin coroutine
    doing it). The future raises RobotBridgeError (a RuntimeError) when the movement fails.
    """

def rotate(angle: float, velocity: float) -> Future[None]:
    """
    Rotate the robot in place - returns the asyncio.Future of the rotation, done once the rotation
    is done. The rotation starts right away (await the future for its end).

    angle:      Angle in radians (math.radians() converts degrees).
    velocity:   Angular velocity in radians per second (math.radians() converts degrees).

    Cancelling the future (or the task awaiting it) cancels the rotation (the Kotlin coroutine
    doing it). The future raises RobotBridgeError (a RuntimeError) when the rotation fails.
    """

class Velocity:
    """
    Velocity held by a setVelocity block - the target of the block (async with ... as velocity).
    Not created directly.
    """

    def change(self, linear: float, angular: float) -> Future[None]:
        """
        Change the held velocity without stopping - returns the asyncio.Future of the change, done
        once the robot drives with the new velocity.

        linear:     Linear velocity in meters per second (negative backward).
        angular:    Angular velocity in radians per second (positive counter-clockwise).

        Changes are applied in the order they were made. Cancelling the future does not undo the
        change. The future raises RobotBridgeError (a RuntimeError) when the velocity cannot be
        changed - also once the block is left.
        """

def setVelocity(linear: float, angular: float) -> AbstractAsyncContextManager[Velocity]:
    """
    Drive with the given velocity while the block runs - the robot stops when it is left:

        async with setVelocity(0.05, 0.0) as velocity:
            await asyncio.sleep(2)
            await velocity.change(0.03, 0.0)    # slow down, no stop in between
            await asyncio.sleep(2)

    linear:     Linear velocity in meters per second (negative backward).
    angular:    Angular velocity in radians per second (positive counter-clockwise).

    The block is entered once the robot drives, left once it stopped (also on exception or
    cancellation). There is one velocity for the whole robot: do not nest the blocks nor move
    otherwise inside one. Raises RobotBridgeError (a RuntimeError) when the velocity cannot be
    set.
    """

def navigateLine(direction: LineDirection, action: LineAction) -> AsyncGenerator[LineEvent, None]:
    """
    Navigate the line - yields the line navigation events until the navigation ends:

        async with contextlib.aclosing(navigateLine(LineDirection.STRAIGHT, LineAction.FOLLOW)) as events:
            async for event in events:
                if isinstance(event, Intersection):
                    ...

    direction:  Where to go from the current position - a single direction.
    action:     What to do then.

    Events are Intersection (the navigation stopped there) and ColorCode (crossed on the way).
    Leaving the loop (break, exception, cancelled task) stops the navigation - right away with
    contextlib.aclosing(). Raises ValueError for more directions than one, RobotBridgeError (a
    RuntimeError) when the navigation fails.
    """

def userIoPrint(message: str) -> Future[None]:
    """
    Display a temporary text message - returns the asyncio.Future of it, done once the message is
    hidden again.

    The future raises RobotBridgeError (a RuntimeError) when the message cannot be shown.
    """

def userIoAlert(message: str, cancellable: bool = False) -> Future[None]:
    """
    Display a text message requiring confirmation - returns the asyncio.Future of it, done once the
    message is confirmed.

    cancellable:    The user may dismiss the message as well.

    The future raises RobotBridgeError (a RuntimeError) when the message cannot be shown.
    """

@overload
def userIoPrompt(message: str, options: list[bool], cancellable: bool = False) -> Future[int]:
    """
    Display a selection dialog - returns the asyncio.Future of the index of the option selected by
    the user:

        index = await userIoPrompt("Which way?", [LineDirection.LEFT, LineDirection.RIGHT])

    options:        Options to choose from, all of one type - it decides how they are shown.
    cancellable:    The user may dismiss the dialog as well.

    Raises ValueError for no options (or a direction of more members), TypeError for options of
    mixed or other types. The future raises RobotBridgeError (a RuntimeError) when the dialog
    cannot be shown.
    """

@overload
def userIoPrompt(message: str, options: list[int], cancellable: bool = False) -> Future[int]: ...
@overload
def userIoPrompt(message: str, options: list[float], cancellable: bool = False) -> Future[int]: ...
@overload
def userIoPrompt(message: str, options: list[Color], cancellable: bool = False) -> Future[int]: ...
@overload
def userIoPrompt(message: str, options: list[LineDirection], cancellable: bool = False) -> Future[int]: ...
@overload
def userIoPrompt(message: str, options: list[str], cancellable: bool = False) -> Future[int]: ...
def playTone(frequency: float, duration: float) -> Future[None]:
    """
    Play a tone - returns the asyncio.Future of it, done once the tone is played.

    frequency:  Frequency in Hz.
    duration:   Duration in seconds.

    The future raises RobotBridgeError (a RuntimeError) when the tone cannot be played.
    """

def playAudio(name: str) -> Future[None]:
    """
    Play an audio asset of the robot - returns the asyncio.Future of it, done once it is played.

    The future raises RobotBridgeError (a RuntimeError) when the audio cannot be played.
    """

def setLed(leds: Led, red: float, green: float, blue: float) -> Future[None]:
    """
    Set the color of LEDs - returns the asyncio.Future of it, done once the color is set.

    leds:               LEDs to set (Led.TOP | Led.BACK, ...).
    red, green, blue:   Color components, 0 - 1.

    The future raises RobotBridgeError (a RuntimeError) when the color cannot be set.
    """

def memory() -> AsyncGenerator[MemorySnapshot, None]:
    """
    Memory of the robot - yields snapshots of its sensors, polled while the generator is iterated:

        async with contextlib.aclosing(memory()) as snapshots:
            async for snapshot in snapshots:
                print(snapshot.line_color.color)

    Leaving the loop (break, exception, cancelled task) stops the polling - right away with
    contextlib.aclosing(). Raises RobotBridgeError (a RuntimeError) when the memory cannot be read.
    """

def proximity(side: IrSide) -> AsyncGenerator[Proximity, None]:
    """
    Proximity of a front IR sensor - yields its measurements while the generator is iterated:

        async with contextlib.aclosing(proximity(IrSide.LEFT)) as measurements:
            async for measurement in measurements:
                print(measurement.value)

    Leaving the loop (break, exception, cancelled task) stops the measuring - right away with
    contextlib.aclosing(). Raises RobotBridgeError (a RuntimeError) when the sensor cannot be read.
    """

def irMessage(side: IrSide) -> AsyncGenerator[IrMessage, None]:
    """
    IR messages received by a front IR sensor - yields them while the generator is iterated:

        async with contextlib.aclosing(irMessage(IrSide.LEFT)) as messages:
            async for message in messages:
                print(message.message, message.intensity)

    Leaving the loop (break, exception, cancelled task) stops the receiving - right away with
    contextlib.aclosing(). Raises RobotBridgeError (a RuntimeError) when the sensor cannot be read.
    """

def timeOfFlight() -> AsyncGenerator[TimeOfFlight, None]:
    """
    Distance measured by the time of flight sensor - yields its measurements while the generator
    is iterated:

        async with contextlib.aclosing(timeOfFlight()) as measurements:
            async for measurement in measurements:
                print(measurement.distance)

    Leaving the loop (break, exception, cancelled task) stops the measuring - right away with
    contextlib.aclosing(). Raises RobotBridgeError (a RuntimeError) when the sensor cannot be read.
    """

def getLineNavigationSpeed() -> Future[float]:
    """
    Line navigation speed - returns the asyncio.Future of it, the speed in meters per second.

    The future raises RobotBridgeError (a RuntimeError) when the speed cannot be read.
    """

def setLineNavigationSpeed(speed: float) -> Future[None]:
    """
    Set the line navigation speed - returns the asyncio.Future of it, done once it is set.

    speed:  Speed in meters per second.

    The future raises RobotBridgeError (a RuntimeError) when the speed cannot be set.
    """
