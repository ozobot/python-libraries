import typing
from unittest.mock import AsyncMock, call, patch

import pytest
from ozobot.linefollower.api.core import LineFollower
from ozobot.linefollower.api.light_effects import LightEffects
from ozobot.linefollower.datatypes import LEDMask, NamedColor, RawColor

_EFFECTS = ["police_lights", "rainbow", "traffic_lights", "disco", "christmas_tree", "firework"]


@pytest.fixture
def sleep_mock() -> typing.Iterator[AsyncMock]:
    with patch("asyncio.sleep") as mock:
        yield mock


@pytest.mark.parametrize("effect", _EFFECTS)
async def test_effect_only_sets_leds_and_turns_them_off(effect: str, sleep_mock: AsyncMock) -> None:
    robot = AsyncMock()
    await getattr(LightEffects(robot), effect)()

    assert {c[0] for c in robot.mock_calls} == {"set_led"}
    assert robot.set_led.await_args_list[0].args[1] == NamedColor.BLACK
    assert robot.set_led.await_args_list[-1].args[1] == NamedColor.BLACK
    sleep_mock.assert_awaited()


async def test_traffic_lights(sleep_mock: AsyncMock) -> None:
    robot = AsyncMock()
    await LightEffects(robot).traffic_lights()

    orange = RawColor(1, 0.5, 0)
    off = call.set_led(LEDMask.ALL_ROBOT, NamedColor.BLACK)
    assert robot.mock_calls == [
        off,
        call.set_led(LEDMask.FRONT_LEFT | LEDMask.FRONT_RIGHT, RawColor(0, 1, 0)),
        off,
        call.set_led(LEDMask.FRONT_LEFT_CENTER | LEDMask.FRONT_RIGHT_CENTER, orange),
        off,
        call.set_led(LEDMask.FRONT_CENTER | LEDMask.TOP, RawColor(1, 0, 0)),
        off,
        call.set_led(LEDMask.FRONT_LEFT_CENTER | LEDMask.FRONT_RIGHT_CENTER, orange),
        off,
    ]
    assert sleep_mock.await_args_list == [call(4), call(1), call(4), call(1)]


async def test_linefollower_light_effects(sleep_mock: AsyncMock) -> None:
    driver = AsyncMock()
    robot = LineFollower(driver)

    await robot.light_effects.traffic_lights()

    driver.set_led.assert_any_await(LEDMask.FRONT_LEFT | LEDMask.FRONT_RIGHT, 0, 1, 0)
