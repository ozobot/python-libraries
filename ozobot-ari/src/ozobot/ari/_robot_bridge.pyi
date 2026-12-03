"""
Type stub of `ozobot.ari._robot_bridge` - the built-in module of robotbridge.cpp (robot
functionality backed by the OzobotBridge given to PythonRuntime).

Belongs to the ozobot-ari library as `ozobot/ari/_robot_bridge.pyi` (the module is a submodule of
its `ozobot.ari` package) - kept here until it is moved there, then remove it from here.

Keep in sync with the module definition in robotbridge.cpp and with OzobotBridge.kt (shape of the
line navigation events).

The type aliases and TypedDicts (LineDirection, LineEvent, ...) exist for type checking only - use
them in annotations (evaluated lazily since Python 3.14) or under `typing.TYPE_CHECKING`.
"""

from asyncio import Future
from collections.abc import AsyncGenerator
from contextlib import AbstractAsyncContextManager
from typing import Final, Literal, TypeAlias, TypedDict, type_check_only

LineDirection: TypeAlias = Literal["Left", "Straight", "Right", "Backward"]
LineAction: TypeAlias = Literal["Follow", "DoNotFollow"]
ColorName: TypeAlias = Literal["Green", "Black", "Red", "Blue", "White"]

LINE_DIRECTIONS: Final[tuple[LineDirection, ...]]
LINE_ACTIONS: Final[tuple[LineAction, ...]]

IrSide: TypeAlias = Literal["Left", "Right"]
IR_SIDES: Final[tuple[IrSide, ...]]

@type_check_only
class IntersectionEvent(TypedDict):
    """The navigation stopped at an intersection - which ways are open."""

    type: Literal["Intersection"]
    left: bool
    right: bool
    straight: bool
    backward: bool

@type_check_only
class ColorCodeEvent(TypedDict):
    """A color code was crossed - its colors, None for an unknown color."""

    type: Literal["ColorCode"]
    colors: list[ColorName | None]

@type_check_only
class UnknownEvent(TypedDict):
    """An event the bridge does not know - its description (should not happen)."""

    type: Literal["Unknown"]
    event: str

LineEvent: TypeAlias = IntersectionEvent | ColorCodeEvent | UnknownEvent

@type_check_only
class ColorReading(TypedDict):
    """Classified color of a color sensor - None for an unknown color."""

    color: ColorName | None
    timestamp: int
    """Timestamp of the robot - a new one marks a new measurement."""

@type_check_only
class MemorySnapshot(TypedDict):
    """Snapshot of the robot sensors."""

    lineColor: ColorReading
    surfaceColor: ColorReading

@type_check_only
class ProximityReading(TypedDict):
    """Proximity of a front IR sensor."""

    value: int
    """Intensity of the IR light reflected from an obstacle."""
    timestamp: int
    """Timestamp of the robot - a new one marks a new measurement."""

@type_check_only
class IrMessageReading(TypedDict):
    """IR message received by a front IR sensor."""

    message: int
    """The message, 0 - 255."""
    intensity: int
    timestamp: int
    """Timestamp of the robot - a new one marks a new message."""

@type_check_only
class TimeOfFlightReading(TypedDict):
    """Distance measured by the time of flight sensor."""

    distance: float
    """Distance in meters."""
    deviation: float
    """Deviation of the distance in meters."""
    timestamp: int
    """Time of the reception in milliseconds (the sensor has no timestamps) - a new one marks a new
    measurement."""

@type_check_only
class TextOptions(TypedDict):
    type: Literal["Text"]
    options: list[str]

@type_check_only
class IntegerOptions(TypedDict):
    type: Literal["Integer"]
    options: list[int]

@type_check_only
class DecimalOptions(TypedDict):
    type: Literal["Decimal"]
    options: list[float]
    """Finite numbers."""

@type_check_only
class BooleanOptions(TypedDict):
    type: Literal["Boolean"]
    options: list[bool]

@type_check_only
class ColorOptions(TypedDict):
    type: Literal["Color"]
    options: list[ColorName]

@type_check_only
class DirectionOptions(TypedDict):
    type: Literal["Direction"]
    options: list[LineDirection]

PromptOptions: TypeAlias = TextOptions | IntegerOptions | DecimalOptions | BooleanOptions | ColorOptions | DirectionOptions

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

        async with contextlib.aclosing(navigateLine("Straight", "Follow")) as events:
            async for event in events:
                if event["type"] == "Intersection":
                    ...

    direction:  Where to go from the current position.
    action:     What to do then.

    Leaving the loop (break, exception, cancelled task) stops the navigation - right away with
    contextlib.aclosing(). Raises ValueError for an unknown direction or action, RobotBridgeError
    (a RuntimeError) when the navigation fails.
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

def userIoPrompt(message: str, options: PromptOptions, cancellable: bool = False) -> Future[int]:
    """
    Display a selection dialog - returns the asyncio.Future of the index of the option selected by
    the user in options["options"]:

        index = await userIoPrompt("Which way?", {"type": "Direction", "options": ["Left", "Right"]})

    options:        Options to choose from by their type (it decides how they are shown).
    cancellable:    The user may dismiss the dialog as well.

    Raises ValueError for an unknown type, no options or an option not of the type. The future
    raises RobotBridgeError (a RuntimeError) when the dialog cannot be shown.
    """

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

def setLed(leds: list[str], red: float, green: float, blue: float) -> Future[None]:
    """
    Set the color of LEDs - returns the asyncio.Future of it, done once the color is set.

    leds:               LEDs to set - their names of the Ari protocol: "back", "button",
                        "frontCenter", "frontLeft", "frontLeftCenter", "frontRight",
                        "frontRightCenter", "top".
    red, green, blue:   Color components, 0 - 1.

    The future raises RobotBridgeError (a RuntimeError) when the color cannot be set.
    """

def memory() -> AsyncGenerator[MemorySnapshot, None]:
    """
    Memory of the robot - yields snapshots of its sensors, polled while the generator is iterated:

        async with contextlib.aclosing(memory()) as snapshots:
            async for snapshot in snapshots:
                print(snapshot["lineColor"]["color"])

    Leaving the loop (break, exception, cancelled task) stops the polling - right away with
    contextlib.aclosing(). Raises RobotBridgeError (a RuntimeError) when the memory cannot be read.
    """

def proximity(side: IrSide) -> AsyncGenerator[ProximityReading, None]:
    """
    Proximity of a front IR sensor - yields its measurements while the generator is iterated:

        async with contextlib.aclosing(proximity("Left")) as measurements:
            async for measurement in measurements:
                print(measurement["value"])

    Leaving the loop (break, exception, cancelled task) stops the measuring - right away with
    contextlib.aclosing(). Raises ValueError for an unknown side, RobotBridgeError (a RuntimeError)
    when the sensor cannot be read.
    """

def irMessage(side: IrSide) -> AsyncGenerator[IrMessageReading, None]:
    """
    IR messages received by a front IR sensor - yields them while the generator is iterated:

        async with contextlib.aclosing(irMessage("Left")) as messages:
            async for message in messages:
                print(message["message"], message["intensity"])

    Leaving the loop (break, exception, cancelled task) stops the receiving - right away with
    contextlib.aclosing(). Raises ValueError for an unknown side, RobotBridgeError (a RuntimeError)
    when the sensor cannot be read.
    """

def timeOfFlight() -> AsyncGenerator[TimeOfFlightReading, None]:
    """
    Distance measured by the time of flight sensor - yields its measurements while the generator
    is iterated:

        async with contextlib.aclosing(timeOfFlight()) as measurements:
            async for measurement in measurements:
                print(measurement["distance"])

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
