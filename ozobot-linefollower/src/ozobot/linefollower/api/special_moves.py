from __future__ import annotations

import asyncio
import math
import typing

if typing.TYPE_CHECKING:
    from ozobot.linefollower.api.core import LineFollower


class SpecialMoves:
    """
    Predefined movements.

    Available as :py:attr:`~ozobot.linefollower.api.core.LineFollower.special_moves` of the robot.
    """

    def __init__(self, robot: LineFollower) -> None:
        self._robot = robot

    async def zigzag(self, speed_mmps: float) -> None:
        """
        Move forward in a zigzag pattern.

        :param speed_mmps: Movement speed in millimeters per second. The sign is ignored.

        .. code-block:: python

            await robot.special_moves.zigzag(50)
        """

        linear_speed_mmps = abs(speed_mmps)
        angular_speed_degps = linear_speed_mmps * 2.85
        await self._robot.rotate(-45, angular_speed_degps)
        await self._robot.move(10, linear_speed_mmps)
        for _ in range(2):
            await self._robot.rotate(90, angular_speed_degps)
            await self._robot.move(20, linear_speed_mmps)
            await self._robot.rotate(-90, angular_speed_degps)
            await self._robot.move(20, linear_speed_mmps)
        await self._robot.rotate(90, angular_speed_degps)
        await self._robot.move(10, linear_speed_mmps)
        await self._robot.rotate(-45, angular_speed_degps)

    async def wave(self, speed_mmps: float) -> None:
        """
        Move in a wave pattern.

        :param speed_mmps: Movement speed in millimeters per second. If negative, the robot moves backwards.
        :raises ValueError: when the speed is zero

        .. code-block:: python

            await robot.special_moves.wave(50)
        """

        if speed_mmps == 0:
            raise ValueError("Speed must not be zero")

        angular_speed_radps = abs(speed_mmps / 20)
        angular_speed_degps = math.degrees(angular_speed_radps)
        segment_s = 2 / angular_speed_radps

        # Each segment is started shortly before the previous one ends, so that the robot does not stop in between.
        # The new command overrides the running one, which then fails or does not finish at all, depending on
        # the robot, so the results of the overridden commands are ignored.
        #
        # A task group is not used on purpose: it would wrap the errors of the final command in an exception group.
        overridden: list[asyncio.Task[None]] = []
        try:
            overridden.append(asyncio.create_task(self._robot.rotate(math.degrees(1), angular_speed_degps)))
            await asyncio.sleep(segment_s / 2 - 0.05)
            overridden.append(
                asyncio.create_task(self._robot.set_velocity(speed_mmps, -angular_speed_degps, segment_s))
            )
            await asyncio.sleep(segment_s - 0.05)
            overridden.append(asyncio.create_task(self._robot.set_velocity(speed_mmps, angular_speed_degps, segment_s)))
            await asyncio.sleep(segment_s - 0.05)
            await self._robot.rotate(-math.degrees(1), angular_speed_degps)
        finally:
            for task in overridden:
                task.cancel()
            await asyncio.gather(*overridden, return_exceptions=True)

    async def circle(self, radius_mm: float, speed_mmps: float, duration_s: float, *, clockwise: bool = False) -> None:
        """
        Move in a circle.

        The robot moves along a circle with the given radius for the given duration. The circle is
        counter-clockwise by default.

        :param radius_mm: Circle radius in millimeters
        :param speed_mmps: Movement speed in millimeters per second. If negative, the robot moves backwards.
        :param duration_s: Movement duration in seconds, -1 for infinity
        :param clockwise: Move clockwise instead of counter-clockwise
        :raises ValueError: when the radius is not positive

        .. code-block:: python

            # move counter-clockwise along a circle with 100mm radius for 5 seconds
            await robot.special_moves.circle(100, 50, 5)

            # the same but clockwise
            await robot.special_moves.circle(100, 50, 5, clockwise=True)
        """

        if radius_mm <= 0:
            raise ValueError(f"Radius must be positive, got: {radius_mm}")

        angular_degps = math.degrees(speed_mmps / radius_mm)
        if clockwise:
            angular_degps = -angular_degps

        await self._robot.set_velocity(speed_mmps, angular_degps, duration_s)
