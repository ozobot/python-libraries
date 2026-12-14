import asyncio
import typing
from unittest.mock import AsyncMock, Mock, patch, sentinel

import pytest
import pytest_asyncio
from ozobot.linefollower.api.sync import SyncDataAccessRead, SyncLightEffects, SyncLineFollower, SyncSpecialMoves
from ozobot.linefollower.datatypes import Sample


@pytest_asyncio.fixture(scope="function")
async def patched_runner() -> typing.AsyncIterator[None]:
    """This patches the singleton runner for each test. Otherwise we'd get 'loop closed' errors (pytest-asyncio closes the loop)"""
    with patch("ozobot.common.sync._runner", asyncio.Runner()):
        yield


class _ReadableRegion:
    async def read(self) -> Sample[int]:
        return Sample(sentinel.value1, 0)


def test_data_read(patched_runner) -> None:
    sync_watcher = SyncDataAccessRead(_ReadableRegion())

    sample = sync_watcher.read()
    assert isinstance(sample, Sample)
    assert sample.value == sentinel.value1
    assert sample.timestamp == 0


@pytest.mark.parametrize(
    ("method", "args", "kwargs"),
    [
        ("zigzag", (50,), {}),
        ("wave", (50,), {}),
        ("circle", (100, 50, 2), {"clockwise": True}),
    ],
)
def test_special_moves(patched_runner, method: str, args: tuple, kwargs: dict) -> None:
    special_moves = AsyncMock()

    getattr(SyncSpecialMoves(special_moves), method)(*args, **kwargs)

    getattr(special_moves, method).assert_awaited_once_with(*args, **kwargs)


@pytest.mark.parametrize(
    "method", ["police_lights", "rainbow", "traffic_lights", "disco", "christmas_tree", "firework"]
)
def test_light_effects(patched_runner, method: str) -> None:
    light_effects = AsyncMock()

    getattr(SyncLightEffects(light_effects), method)()

    getattr(light_effects, method).assert_awaited_once_with()


def test_namespaces_wrap_async_robot_namespaces() -> None:
    robot = Mock()
    sync_robot = SyncLineFollower(robot)

    assert sync_robot.special_moves._special_moves is robot.special_moves
    assert sync_robot.light_effects._light_effects is robot.light_effects
