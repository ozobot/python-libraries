from unittest.mock import AsyncMock, patch

import pytest
from ozobot.libblockly.actors import special


@patch("ozobot.libblockly.actors.special.special_moves", new_callable=AsyncMock)
async def test_special_moves(special_moves_mock: AsyncMock) -> None:
    await special.move_circle(100, 50, 2, clockwise=True)
    await special.move_zigzag(50)
    await special.move_wave(40)

    special_moves_mock.circle.assert_awaited_once_with(100, 50, 2, clockwise=True)
    special_moves_mock.zigzag.assert_awaited_once_with(50)
    special_moves_mock.wave.assert_awaited_once_with(40)


@pytest.mark.parametrize(
    ("function", "effect"),
    [
        ("animate_police_lights", "police_lights"),
        ("animate_rainbow", "rainbow"),
        ("animate_traffic_lights", "traffic_lights"),
        ("animate_disco", "disco"),
        ("animate_christmas_tree", "christmas_tree"),
        ("animate_firework", "firework"),
    ],
)
@patch("ozobot.libblockly.actors.special.light_effects", new_callable=AsyncMock)
async def test_light_effects(light_effects_mock: AsyncMock, function: str, effect: str) -> None:
    await getattr(special, function)()

    getattr(light_effects_mock, effect).assert_awaited_once_with()
