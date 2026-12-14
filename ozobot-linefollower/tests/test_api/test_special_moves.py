import asyncio
import typing
from unittest.mock import AsyncMock, call, patch

import pytest
from ozobot.linefollower.api.core import LineFollower
from ozobot.linefollower.api.special_moves import SpecialMoves

_sleep = asyncio.sleep


@pytest.fixture
def sleep_mock() -> typing.Iterator[AsyncMock]:
    async def _yield(_delay: float) -> None:
        await _sleep(0)

    with patch("asyncio.sleep", side_effect=_yield) as mock:
        yield mock


async def test_zigzag() -> None:
    robot = AsyncMock()
    await SpecialMoves(robot).zigzag(-100)

    zig = [call.rotate(90, 285), call.move(20, 100), call.rotate(-90, 285), call.move(20, 100)]
    assert robot.mock_calls == [
        call.rotate(-45, 285),
        call.move(10, 100),
        *zig,
        *zig,
        call.rotate(90, 285),
        call.move(10, 100),
        call.rotate(-45, 285),
    ]


async def test_wave(sleep_mock: AsyncMock) -> None:
    robot = AsyncMock()
    await SpecialMoves(robot).wave(40)
    await _sleep(0)  # let the background commands run

    angular_degps = pytest.approx(114.59, abs=0.01)  # 2 rad/s
    negative_angular_degps = pytest.approx(-114.59, abs=0.01)
    assert robot.mock_calls == [
        call.rotate(pytest.approx(57.3, abs=0.01), angular_degps),
        call.set_velocity(40, negative_angular_degps, 1),
        call.set_velocity(40, angular_degps, 1),
        call.rotate(pytest.approx(-57.3, abs=0.01), angular_degps),
    ]


class _OverridingRobot:
    """Fake robot whose motion commands are only finished by the final rotation, like when overridden."""

    def __init__(self, *, overridden_error: Exception | None = None, final_error: Exception | None = None) -> None:
        self._overridden_error = overridden_error
        self._final_error = final_error
        self.started: list[asyncio.Task[typing.Any]] = []

    async def _overridden(self) -> None:
        task = asyncio.current_task()
        assert task
        self.started.append(task)
        if self._overridden_error:
            raise self._overridden_error
        await asyncio.Event().wait()

    async def rotate(self, angle_deg: float, angular_speed_degps: float) -> None:
        if angle_deg > 0:
            await self._overridden()
        elif self._final_error:
            raise self._final_error

    async def set_velocity(self, linear_mmps: float, angular_degps: float, duration_s: float) -> None:
        await self._overridden()


async def test_wave_cancels_overridden_commands(sleep_mock: AsyncMock) -> None:
    robot = _OverridingRobot()
    await SpecialMoves(robot).wave(40)  # type: ignore[arg-type]

    assert len(robot.started) == 3
    assert all(t.cancelled() for t in robot.started)


async def test_wave_ignores_failed_overridden_commands(sleep_mock: AsyncMock) -> None:
    robot = _OverridingRobot(overridden_error=RuntimeError("overridden"))
    await SpecialMoves(robot).wave(40)  # type: ignore[arg-type]

    assert len(robot.started) == 3


async def test_wave_raises_final_command_error(sleep_mock: AsyncMock) -> None:
    robot = _OverridingRobot(final_error=RuntimeError("final"))
    with pytest.raises(RuntimeError, match="final"):
        await SpecialMoves(robot).wave(40)  # type: ignore[arg-type]

    assert all(t.cancelled() for t in robot.started)


async def test_wave_cancellation_cancels_running_commands(sleep_mock: AsyncMock) -> None:
    robot = _OverridingRobot()
    wave = asyncio.create_task(SpecialMoves(robot).wave(40))  # type: ignore[arg-type]
    while not robot.started:
        await _sleep(0)

    wave.cancel()
    with pytest.raises(asyncio.CancelledError):
        await wave

    assert robot.started
    assert all(t.cancelled() for t in robot.started)


async def test_wave_zero_speed() -> None:
    with pytest.raises(ValueError):
        await SpecialMoves(AsyncMock()).wave(0)


@pytest.mark.parametrize(
    ("speed_mmps", "clockwise", "expected_angular_degps"),
    [
        (100, False, 57.2958),
        (100, True, -57.2958),
        (-100, False, -57.2958),
    ],
)
async def test_circle(speed_mmps: float, clockwise: bool, expected_angular_degps: float) -> None:
    robot = AsyncMock()
    await SpecialMoves(robot).circle(100, speed_mmps, 2.5, clockwise=clockwise)

    robot.set_velocity.assert_awaited_once_with(speed_mmps, pytest.approx(expected_angular_degps, abs=0.0001), 2.5)


@pytest.mark.parametrize("radius_mm", [0, -100])
async def test_circle_invalid_radius(radius_mm: float) -> None:
    with pytest.raises(ValueError):
        await SpecialMoves(AsyncMock()).circle(radius_mm, 100, 1)


async def test_linefollower_special_moves() -> None:
    driver = AsyncMock()
    robot = LineFollower(driver)

    await robot.special_moves.circle(100, 100, 2)

    driver.velocity.assert_awaited_once_with(100, pytest.approx(57.2958, abs=0.0001), 2000)
