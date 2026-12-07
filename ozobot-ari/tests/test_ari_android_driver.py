from __future__ import annotations

import sys
import typing

import pytest
from ozobot.ari import AriHandle
from ozobot.ari.driver.android import AriAndroidDriver
from ozobot.ari.exceptions import RobotAlreadyOpenError


async def test_open() -> None:
    async with AriAndroidDriver.open() as driver:
        assert isinstance(driver, AriAndroidDriver)


@pytest.mark.parametrize(
    "options",
    [
        {"name": "Ari"},
        {"address": "00:11:22:33:44:55"},
        {"id": "0123456789ABCDEF0123456789ABCDEF"},
        {"connection_key": "key"},
        {"transport_backend": "ble"},
        {"transport_backend": "webrtc"},
    ],
    ids=lambda options: repr(options),
)
async def test_unsupported_options(options: dict[str, typing.Any]) -> None:
    with pytest.raises(ValueError):
        async with AriAndroidDriver.open(**options):
            pass

    # nothing stays open
    async with AriAndroidDriver.open():
        pass


async def test_open_twice_fails() -> None:
    async with AriAndroidDriver.open():
        with pytest.raises(RobotAlreadyOpenError):
            async with AriAndroidDriver.open():
                pass

    # open again once closed
    async with AriAndroidDriver.open():
        pass


async def test_closed_on_exception() -> None:
    with pytest.raises(RuntimeError, match="program failed"):
        async with AriAndroidDriver.open():
            raise RuntimeError("program failed")

    async with AriAndroidDriver.open():
        pass


async def test_two_robots_on_android_fail(monkeypatch: pytest.MonkeyPatch) -> None:
    # A program written for two robots - on Android both handles would control the robot it runs on.
    monkeypatch.setattr(sys, "platform", "android")
    async with AriHandle():
        with pytest.raises(RobotAlreadyOpenError):
            async with AriHandle():
                pass
