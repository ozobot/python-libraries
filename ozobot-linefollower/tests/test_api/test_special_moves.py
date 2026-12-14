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
