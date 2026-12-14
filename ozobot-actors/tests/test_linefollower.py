import typing
from unittest.mock import AsyncMock, patch

import pytest
from ozobot.actors.actors import ActorDispatcher, context, set_actor_dispatcher
from ozobot.actors.exceptions import SuitableActorNotFoundError
from ozobot.actors.linefollower import light_effects, special_moves
from ozobot.linefollower.api.core import LineFollower
from ozobot.linefollower.datatypes import LEDMask


@pytest.fixture
def dispatcher() -> typing.Iterator[ActorDispatcher]:
    original = context.dispatcher
    dispatcher = ActorDispatcher()
    set_actor_dispatcher(dispatcher)
    try:
        yield dispatcher
    finally:
        set_actor_dispatcher(original)


async def test_special_moves_dispatched_to_selected_actor(dispatcher: ActorDispatcher) -> None:
    driver_1, driver_2 = AsyncMock(), AsyncMock()
    dispatcher.add("one", LineFollower(driver_1))
    dispatcher.add("two", LineFollower(driver_2))

    with dispatcher.actor("two"):
        await special_moves.circle(100, 100, 2)

    driver_1.velocity.assert_not_awaited()
    driver_2.velocity.assert_awaited_once()


async def test_light_effects_skip_unsupported_actor(dispatcher: ActorDispatcher) -> None:
    driver = AsyncMock()
    dispatcher.add("robot", LineFollower(driver))
    dispatcher.add("other", object())

    with dispatcher.actor("other"), patch("asyncio.sleep"):
        await light_effects.traffic_lights()

    driver.set_led.assert_any_await(LEDMask.FRONT_LEFT | LEDMask.FRONT_RIGHT, 0, 1, 0)


async def test_special_moves_without_actor(dispatcher: ActorDispatcher) -> None:
    with pytest.raises(SuitableActorNotFoundError):
        await special_moves.zigzag(50)


def test_special_attributes_not_dispatched(dispatcher: ActorDispatcher) -> None:
    assert not hasattr(special_moves, "__code__")
