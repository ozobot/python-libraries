from __future__ import annotations

import asyncio
import typing

from ozobot.linefollower.datatypes import Color, LEDMask, NamedColor, RawColor

if typing.TYPE_CHECKING:
    from ozobot.linefollower.api.core import LineFollower

_ORANGE = RawColor(1, 0.5, 0)
_YELLOW = RawColor(1, 1, 0)
_CYAN = RawColor(0, 1, 1)
_MAGENTA = RawColor(1, 0, 1)
_PURPLE = RawColor(0.5, 0, 1)
_PINK = RawColor(100 / 127, 5 / 127, 29 / 127)


def _clamp(value: float) -> float:
    return max(0, min(value, 1))


class LightEffects:
    """
    Predefined LED animations.

    Available as :py:attr:`~ozobot.linefollower.api.core.LineFollower.light_effects` of the robot.
    """

    def __init__(self, robot: LineFollower) -> None:
        self._robot = robot

    async def police_lights(self) -> None:
        """
        Flash the front LEDs red and blue like police lights.

        .. code-block:: python

            await robot.light_effects.police_lights()
        """

        left = LEDMask.FRONT_LEFT | LEDMask.FRONT_LEFT_CENTER
        right = LEDMask.FRONT_RIGHT_CENTER | LEDMask.FRONT_RIGHT
        await self._robot.set_led(LEDMask.ALL_ROBOT, NamedColor.BLACK)
        for _ in range(3):
            for _ in range(6):
                await self._robot.set_led(left, RawColor(100 / 127, 0, 0))
                await asyncio.sleep(0.05)
                await self._robot.set_led(left, NamedColor.BLACK)
                await asyncio.sleep(0.02)
            for _ in range(6):
                await self._robot.set_led(right, RawColor(0, 0, 100 / 127))
                await asyncio.sleep(0.05)
                await self._robot.set_led(right, NamedColor.BLACK)
                await asyncio.sleep(0.02)
        await self._robot.set_led(LEDMask.ALL_ROBOT, NamedColor.BLACK)

    async def rainbow(self) -> None:
        """
        Smoothly cycle the front and top LEDs through the colors of the rainbow.

        .. code-block:: python

            await robot.light_effects.rainbow()
        """

        lights = LEDMask.ALL_FRONT | LEDMask.TOP
        await self._robot.set_led(LEDMask.ALL_ROBOT, NamedColor.BLACK)
        gradient = 0.0
        while gradient < 1:
            await self._robot.set_led(lights, RawColor(_clamp(1 - gradient), _clamp(gradient), 0))
            gradient = gradient + 1 / 127
            await asyncio.sleep(0.01)
        while gradient > 0:
            await self._robot.set_led(lights, RawColor(0, _clamp(gradient), _clamp(1 - gradient)))
            gradient = gradient - 1 / 127
            await asyncio.sleep(0.01)
        while gradient < 1:
            await self._robot.set_led(lights, RawColor(_clamp(gradient), 0, _clamp(1 - gradient)))
            gradient = gradient + 1 / 127
            await asyncio.sleep(0.01)
        await self._robot.set_led(lights, NamedColor.BLACK)

    async def traffic_lights(self) -> None:
        """
        Show a traffic light sequence: green, orange, red and orange again.

        .. code-block:: python

            await robot.light_effects.traffic_lights()
        """

        await self._robot.set_led(LEDMask.ALL_ROBOT, NamedColor.BLACK)
        await self._robot.set_led(LEDMask.FRONT_LEFT | LEDMask.FRONT_RIGHT, RawColor(0, 1, 0))
        await asyncio.sleep(4)
        await self._robot.set_led(LEDMask.ALL_ROBOT, NamedColor.BLACK)
        await self._robot.set_led(LEDMask.FRONT_LEFT_CENTER | LEDMask.FRONT_RIGHT_CENTER, _ORANGE)
        await asyncio.sleep(1)
        await self._robot.set_led(LEDMask.ALL_ROBOT, NamedColor.BLACK)
        await self._robot.set_led(LEDMask.FRONT_CENTER | LEDMask.TOP, RawColor(1, 0, 0))
        await asyncio.sleep(4)
        await self._robot.set_led(LEDMask.ALL_ROBOT, NamedColor.BLACK)
        await self._robot.set_led(LEDMask.FRONT_LEFT_CENTER | LEDMask.FRONT_RIGHT_CENTER, _ORANGE)
        await asyncio.sleep(1)
        await self._robot.set_led(LEDMask.ALL_ROBOT, NamedColor.BLACK)

    async def disco(self) -> None:
        """
        Quickly change colors of the front and top LEDs like disco lights.

        .. code-block:: python

            await robot.light_effects.disco()
        """

        await self._robot.set_led(LEDMask.ALL_ROBOT, NamedColor.BLACK)
        frames: list[tuple[Color, tuple[Color, Color, Color, Color, Color]]] = [
            (NamedColor.RED, (NamedColor.RED, NamedColor.GREEN, NamedColor.BLUE, _ORANGE, _CYAN)),
            (NamedColor.GREEN, (NamedColor.BLUE, _ORANGE, _CYAN, NamedColor.RED, _YELLOW)),
            (NamedColor.BLUE, (_CYAN, NamedColor.RED, _YELLOW, NamedColor.WHITE, NamedColor.GREEN)),
            (_ORANGE, (_YELLOW, NamedColor.WHITE, NamedColor.GREEN, NamedColor.RED, _PURPLE)),
            (_CYAN, (NamedColor.GREEN, NamedColor.RED, _MAGENTA, NamedColor.BLUE, _ORANGE)),
            (NamedColor.RED, (NamedColor.GREEN, NamedColor.BLUE, _ORANGE, _CYAN, NamedColor.RED)),
            (_YELLOW, (_ORANGE, _CYAN, NamedColor.RED, _YELLOW, NamedColor.WHITE)),
            (NamedColor.WHITE, (NamedColor.RED, _YELLOW, NamedColor.WHITE, NamedColor.GREEN, _PINK)),
            (_CYAN, (NamedColor.WHITE, NamedColor.GREEN, NamedColor.RED, NamedColor.GREEN, NamedColor.BLUE)),
        ]
        for top, front in frames:
            await self._robot.set_led(LEDMask.TOP, top)
            await self._set_front_lights(*front)
            await asyncio.sleep(0.1)
        await self._robot.set_led(LEDMask.ALL_ROBOT, NamedColor.BLACK)

    async def christmas_tree(self) -> None:
        """
        Slowly rotate colors of the front and top LEDs like Christmas tree lights.

        .. code-block:: python

            await robot.light_effects.christmas_tree()
        """

        await self._robot.set_led(LEDMask.ALL_ROBOT, NamedColor.BLACK)
        frames: list[tuple[Color, tuple[Color, Color, Color, Color, Color]]] = [
            (_CYAN, (NamedColor.GREEN, NamedColor.RED, _ORANGE, NamedColor.BLUE, _YELLOW)),
            (_YELLOW, (_CYAN, NamedColor.GREEN, NamedColor.RED, _ORANGE, NamedColor.BLUE)),
            (NamedColor.BLUE, (_YELLOW, _CYAN, NamedColor.GREEN, NamedColor.RED, _ORANGE)),
            (_ORANGE, (NamedColor.BLUE, _YELLOW, _CYAN, NamedColor.GREEN, NamedColor.RED)),
            (NamedColor.RED, (_ORANGE, NamedColor.BLUE, _YELLOW, _CYAN, NamedColor.GREEN)),
            (NamedColor.GREEN, (NamedColor.RED, _ORANGE, NamedColor.BLUE, _YELLOW, _CYAN)),
        ]
        for top, front in frames:
            await self._robot.set_led(LEDMask.TOP, top)
            await self._set_front_lights(*front)
            await asyncio.sleep(1)
        await self._robot.set_led(LEDMask.ALL_ROBOT, NamedColor.BLACK)

    async def firework(self) -> None:
        """
        Flash and fade the front and top LEDs like fireworks.

        .. code-block:: python

            await robot.light_effects.firework()
        """

        lights = LEDMask.ALL_FRONT | LEDMask.TOP
        white_threshold = 7
        await self._robot.set_led(lights, NamedColor.BLACK)

        # a white flash fading into red, green and blue
        for channel in range(3):
            for timer in range(127):
                if timer < white_threshold:
                    white_value = (127 - timer * 8) / 127
                    await self._robot.set_led(lights, RawColor(white_value, white_value, white_value))
                else:
                    components = [0.0, 0.0, 0.0]
                    components[channel] = (127 - timer) / 127
                    await self._robot.set_led(lights, RawColor(*components))
                await asyncio.sleep(0.01)
        await asyncio.sleep(0.5)

        # three times a white flash fading into blue, yellow and red
        for _ in range(3):
            for color_value in range(3):
                for timer in range(127, 0, -2):
                    value = timer / 127
                    if timer > 127 - white_threshold:
                        await self._robot.set_led(lights, RawColor(value, value, value))
                    else:
                        green = value if color_value == 1 else 0
                        blue = value if color_value == 0 else 0
                        await self._robot.set_led(lights, RawColor(value, green, blue))
                    await asyncio.sleep(0.01)
        await self._robot.set_led(lights, NamedColor.BLACK)

    async def _set_front_lights(
        self,
        front_left: Color,
        front_left_center: Color,
        front_center: Color,
        front_right_center: Color,
        front_right: Color,
    ) -> None:
        await self._robot.set_led(LEDMask.FRONT_LEFT, front_left)
        await self._robot.set_led(LEDMask.FRONT_LEFT_CENTER, front_left_center)
        await self._robot.set_led(LEDMask.FRONT_CENTER, front_center)
        await self._robot.set_led(LEDMask.FRONT_RIGHT_CENTER, front_right_center)
        await self._robot.set_led(LEDMask.FRONT_RIGHT, front_right)
