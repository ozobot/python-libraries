from __future__ import annotations

from ozobot.common.sync import as_sync
from ozobot.linefollower.datatypes import Color, ColorCode, Direction, LEDMask, NamedColor, TAudio, TNote
from ozobot.linefollower.driver.interface import ReadableRegion, ReadableWritableRegion

from .core import LineFollower
from .light_effects import LightEffects
from .special_moves import SpecialMoves


class SyncDataAccessRead[T]:
    def __init__(self, reader: ReadableRegion[T]) -> None:
        self._reader = reader

    @as_sync
    async def read(self) -> T:
        return await self._reader.read()


class SyncDataAccessReadWrite[T](SyncDataAccessRead[T]):
    def __init__(self, reader: ReadableWritableRegion[T]) -> None:
        super().__init__(reader)
        self._writer = reader

    @as_sync
    async def write(self, data: T) -> None:
        await self._writer.write(data)


class SyncMemoryRegions:
    def __init__(self, linefollower: LineFollower) -> None:
        self.line_following_speed = SyncDataAccessReadWrite(linefollower.data.line_following_speed)
        """
        Line-following speed in mm/s.
        """

        self.line_color = SyncDataAccessRead(linefollower.data.line_color)
        """
        Line color detected.

        Classified color detected by the line sensor. Returns `None` if the color cannot be classified.
        """

        self.surface_color = SyncDataAccessRead(linefollower.data.surface_color)
        """
        Surface color detected.

        Classified color detected by the surface sensor. Returns `None` if the color cannot be classified.
        """


class SyncSpecialMoves:
    """
    Predefined movements.

    Available as :py:attr:`~ozobot.linefollower.api.sync.SyncLineFollower.special_moves` of the robot.
    """

    def __init__(self, special_moves: SpecialMoves) -> None:
        self._special_moves = special_moves

    @as_sync
    async def zigzag(self, speed_mmps: float) -> None:
        """
        Move forward in a zigzag pattern.

        :param speed_mmps: Movement speed in millimeters per second. The sign is ignored.

        .. code-block:: python

            robot.special_moves.zigzag(50)
        """
        await self._special_moves.zigzag(speed_mmps)

    @as_sync
    async def wave(self, speed_mmps: float) -> None:
        """
        Move in a wave pattern.

        :param speed_mmps: Movement speed in millimeters per second. If negative, the robot moves backwards.
        :raises ValueError: when the speed is zero

        .. code-block:: python

            robot.special_moves.wave(50)
        """
        await self._special_moves.wave(speed_mmps)

    @as_sync
    async def circle(self, radius_mm: float, speed_mmps: float, duration_s: float, *, clockwise: bool = False) -> None:
        """
        Move in a circle.

        The robot moves along a circle with the given radius for the given duration. The circle is
        counter-clockwise by default.

        :param radius_mm: Circle radius in millimeters
        :param speed_mmps: Movement speed in millimeters per second. If negative, the robot moves backwards.
        :param duration_s: Movement duration in seconds
        :param clockwise: Move clockwise instead of counter-clockwise
        :raises ValueError: when the radius is not positive

        .. code-block:: python

            # move counter-clockwise along a circle with 100mm radius for 5 seconds
            robot.special_moves.circle(100, 50, 5)

            # the same but clockwise
            robot.special_moves.circle(100, 50, 5, clockwise=True)
        """
        await self._special_moves.circle(radius_mm, speed_mmps, duration_s, clockwise=clockwise)


class SyncLightEffects:
    """
    Predefined LED animations.

    Available as :py:attr:`~ozobot.linefollower.api.sync.SyncLineFollower.light_effects` of the robot.
    """

    def __init__(self, light_effects: LightEffects) -> None:
        self._light_effects = light_effects

    @as_sync
    async def police_lights(self) -> None:
        """
        Flash the front LEDs red and blue like police lights.

        .. code-block:: python

            robot.light_effects.police_lights()
        """
        await self._light_effects.police_lights()

    @as_sync
    async def rainbow(self) -> None:
        """
        Smoothly cycle the front and top LEDs through the colors of the rainbow.

        .. code-block:: python

            robot.light_effects.rainbow()
        """
        await self._light_effects.rainbow()

    @as_sync
    async def traffic_lights(self) -> None:
        """
        Show a traffic light sequence: green, orange, red and orange again.

        .. code-block:: python

            robot.light_effects.traffic_lights()
        """
        await self._light_effects.traffic_lights()

    @as_sync
    async def disco(self) -> None:
        """
        Quickly change colors of the front and top LEDs like disco lights.

        .. code-block:: python

            robot.light_effects.disco()
        """
        await self._light_effects.disco()

    @as_sync
    async def christmas_tree(self) -> None:
        """
        Slowly rotate colors of the front and top LEDs like Christmas tree lights.

        .. code-block:: python

            robot.light_effects.christmas_tree()
        """
        await self._light_effects.christmas_tree()

    @as_sync
    async def firework(self) -> None:
        """
        Flash and fade the front and top LEDs like fireworks.

        .. code-block:: python

            robot.light_effects.firework()
        """
        await self._light_effects.firework()


class SyncLineFollower:
    def __init__(self, linefollower: LineFollower) -> None:
        self._linefollower = linefollower

    @property
    def special_moves(self) -> SyncSpecialMoves:
        """
        Predefined movements, such as a zigzag or a circle.

        .. code-block:: python

            robot.special_moves.zigzag(50)
        """

        return SyncSpecialMoves(self._linefollower.special_moves)

    @property
    def light_effects(self) -> SyncLightEffects:
        """
        Predefined LED animations, such as police lights or a rainbow.

        .. code-block:: python

            robot.light_effects.rainbow()
        """

        return SyncLightEffects(self._linefollower.light_effects)

    @as_sync
    async def move(self, distance_mm: float, speed_mps: float) -> None:
        """
        Move the robot in a straight line.

        Move the robot forward by the given distance at the given speed when the given distance is positive; or move it backwards when the distance is negative.

        :param distance_mm: Distance to move in millimeters. If negative, the robot moves backwards.
        :param speed_mmps: Movement speed at millimeters per second. The sign is ignored.
        :See also: :py:meth:`rotate`, :py:meth:`set_velocity`

        .. code-block:: python

            # move robot 200mm forward and backward
            robot.move(200, 50)
            robot.move(-200, 50)
        """
        await self._linefollower.move(distance_mm, speed_mps)

    @as_sync
    async def rotate(self, angle_deg: float, angular_speed_degps: float) -> None:
        """
        Rotate the robot.

        Rotate the robot counter-clockwise when the angle is positive, or clockwise when the angle is negative.

        :param angle_deg: Angle to rotate counter-clockwise in degrees. If negative, the robot rotates clockwise.
        :param angular_speed_degps: Rotation speed in degrees per second. The sign is ignored.
        :See also: :py:meth:`move`, :py:meth:`set_velocity`

        .. code-block:: python

            # move robot 90deg counter-clockwise and clockwise
            robot.rotate(90, 45)
            robot.rotate(-90, 45)
        """
        await self._linefollower.rotate(angle_deg, angular_speed_degps)

    @as_sync
    async def set_velocity(self, linear_mps: float, angular_degps: float, duration_s: float) -> None:
        """
        Move for a specified duration.

        Given linear and angular velocity components, the robot moves at the specified velocity for the given duration, then stops.

        :param linear_mmps: Linear velocity component in millimeters per second
        :param angular_degps: Angular velocity component in degrees per second
        :param duration: Movement duration in seconds, -1 for infinity.
        :See also: :py:meth:`move`, :py:meth:`rotate`

        .. code-block:: python

            # move straight forward for 2.5 seconds
            robot.set_velocity(100, 0, 2.5)
        """
        await self._linefollower.set_velocity(linear_mps, angular_degps, duration_s)

    @as_sync
    async def play_tone(self, frequency_hz: int, duration_s: float) -> None:
        """
        Play sound defined by frequency.

        Given a frequency and a duration, play the sound.

        :param frequency_hz: Sound frequency in Hertz
        :param duration_s: Sound duration in seconds
        :See also: :py:meth:`play_note`, :py:meth:`play_midi`

        .. code-block:: python

            # play 440 Hz (A4) for one second
            robot.play_tone(440, 1)
        """
        await self._linefollower.play_tone(frequency_hz, duration_s)

    @as_sync
    async def play_midi(self, midi_number: int, duration_s: float) -> None:
        """
        Play tone defined by its MIDI number.

        Given a MIDI number and a duration, play the sound.

        :param midi_number: Tone MIDI number, 0-127
        :param duration_s: Sound duration in seconds
        :See also: :py:meth:`play_tone`, :py:meth:`play_note`

        .. code-block:: python

            # play MIDI 69 (A4, 440Hz) for one second
            robot.play_midi(69, 1)
        """
        await self._linefollower.play_midi(midi_number, duration_s)

    @as_sync
    async def play_note(self, note: TNote, octave: int, duration_s: float) -> None:
        """
        Play sound defined by a note and an octave.

        Given a note, octave and a duration, play the sound.

        :param note: The note represented by a capital letter and a sharp sign, such as A or F#
        :param octave: Sound octave number. Middle C and A 440 Hz are in octave 4
        :param duration_s: Sound duration in seconds
        :See also: :py:meth:`play_tone`, :py:meth:`play_midi`

        .. code-block:: python

            # play A4 (440Hz) for one second
            robot.play_note("A", 4, 1)
        """
        await self._linefollower.play_note(note, octave, duration_s)

    @as_sync
    async def play_audio(self, name: TAudio) -> None:
        """
        Play audio file.

        Play audio file given by name. These files are stored in the robot and cannot be modified. Playing arbitrary audio files is not supported.

        :param name: Audio name

        :raises AudioFileNotFoundError: When the audio file does not exist
        :See also: :py:meth:`say_color`, :py:meth:`say_direction`, :py:meth:`say_number`

        .. code-block:: python

            # play audio file called "happy"
            robot.play_audio("happy")
        """
        await self._linefollower.play_audio(name)

    @as_sync
    async def say_number(self, number: int | float) -> None:
        """
        Say number.

        Play audio file(s) saying the given number. Only integers from -199 to 199 are supported.

        :param number: Number to say

        :raises ValueError: When the number is out of bounds
        :See also: :py:meth:`say_color`, :py:meth:`say_direction`, :py:meth:`play_audio`

        .. code-block:: python

            # say number 95
            robot.say_number(95)

            # say number -15
            robot.say_number(-15)
        """
        await self._linefollower.say_number(number)

    @as_sync
    async def say_color(self, color: NamedColor) -> None:
        """
        Say one of named (classified) colors.

        Play audio file given by :py:class:`~ozobot.linefollower.datatypes.NamedColor` such as `NamedColor.BLACK`. Raw colors defined by RGB value are not supported.

        :param color: Classified color to say

        :raises InvalidNamedColorError: If the parameter is not a known color the robot can classify.
        :See also: :py:meth:`say_direction`, :py:meth:`say_number`, :py:meth:`play_audio`

        .. code-block:: python

            from ozobot.linefollower import NamedColor

            # say "red"
            robot.say_color(NamedColor.RED)
        """
        await self._linefollower.say_color(color)

    @as_sync
    async def say_direction(self, direction: Direction) -> None:
        """
        Say direction.

        Play audio file given by :py:class:`~ozobot.linefollower.datatypes.Direction` such as `Direction.RIGHT`.

        :param color: Direction to say

        :raises InvalidDirectionError: If the parameter is not a valid Direction.
        :See also: :py:meth:`say_color`, :py:meth:`say_number`, :py:meth:`play_audio`

        .. code-block:: python

            from ozobot.linefollower import Direction

            # say "left"
            robot.say_direction(Direction.LEFT)

            # can't handle groupped directions, so this would fail
            # robot.say_direction(Direction.LEFT | Direction.STRAIGHT)
        """
        await self._linefollower.say_direction(direction)

    @as_sync
    async def set_led(self, mask: LEDMask, color: Color) -> None:
        """
        Set LED color.

        Change color of LEDs selected by :py:class:`~ozobot.linefollower.datatypes.LEDMask`. The function accepts both
        :py:class:`~ozobot.linefollower.datatypes.RawColor` and :py:class:`~ozobot.linefollower.datatypes.NamedColor`.

        :param mask: Mask defining which LEDs will be affected
        :param color: Either :py:class:`~ozobot.linefollower.datatypes.RawColor` or :py:class:`~ozobot.linefollower.datatypes.NamedColor` defining the new LED color.

        .. note::
            Set the color to :py:data:`~ozobot.linefollower.datatypes.NamedColor.BLACK` to turn the selected LED off.

        .. code-block:: python

            from ozobot.linefollower import LEDMask, RawColor, NamedColor

            # set the TOP to red
            robot.set_led(LEDMask.TOP, NamedColor.RED)

            # set the LEFT and RIGHT by RGB value
            robot.set_led(LEDMask.FRONT_LEFT | LEDMask.FRONT_RIGHT, RawColor(0, 0.4, 0))

            # turn off ALL
            robot.set_led(LEDMask.ALL_ROBOT, NamedColor.BLACK)
        """
        await self._linefollower.set_led(mask, color)

    @as_sync
    async def follow_line(self, direction: Direction) -> tuple[Direction, list[ColorCode]]:
        """
        Follow the line until the next intersection.

        Direction in which to follow the line must be given. If there is no line in the given direction, the robot does not move.

        While the robot follows the line, the color codes are not interpreted, therefore no action is taken when reading the color code. The robot
        stops at the first intersection or line end. A subsequent call to this function can be made to pick a direction at the intersection.

        Line-following speed can be changed by calling :py:meth:`.data.line_following_speed.write`.

        Returns the intersection where it stopped at and a list of detected color codes.


        :param direction: Direction to take when the line-following starts
        :raises ValueError: If zero or more than one flag is passed as the direction
        :returns: Union of directions forming the final intersection the robot stopped at, and list of color codes encountered.

        :See also: :py:meth:`face_line_direction`

        .. note::
            Exactly one flag needs to be passed to the `direction` parameter. For example `Direction.LEFT` is valid,
            while `Direction.LEFT | Direction.RIGHT` is not.


        .. code-block:: python

            # turn right at the current intersection, follow the line until the next intersection and collect all color codes on the line segment
            intersection, codes = robot.follow_line(Direction.RIGHT)
        """
        async with self._linefollower.data.color_code.watch() as color_codes:
            intersection = await self._linefollower.follow_line(direction)

        cc = [sample.value for sample in color_codes.collect()]
        return intersection, cc

    @as_sync
    async def face_line_direction(self, direction: Direction) -> None:
        """
        Reorient to the given direction while on a line.

        If the robot was previously following a line (see :py:meth:`follow_line`), calling this function rotates the robot to face the given direction relative to the current direction. When the direction is
        not valid (e.g., :py:obj:`Direction.LEFT` is given on a straight line) or if the robot was not previously following a line, this is no-op.

        The call can be made at intersections, at the end of a line, or on a straight line after the previous line-following was cancelled. This method is semantically similar to :py:meth:`follow_line`, but it does not snap to the line
        when the robot was not previously following a line and it does not start the actual line-following process, it just reorients the robot.

        :param direction: Direction of a line to orient to
        :raises ValueError: If zero or more than one flag is passed as the direction
        :See also: :py:meth:`follow_line`

        .. note::
            Exactly one flag needs to be passed to the `direction` parameter. For example `Direction.LEFT` is valid,
            while `Direction.LEFT | Direction.RIGHT` is not.

        .. code-block:: python

            # make the robot rotate right at the current intersection, but do not start line-following
            robot.face_line_direction(Direction.RIGHT)
        """
        await self._linefollower.face_line_direction(direction)
