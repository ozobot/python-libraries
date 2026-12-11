import sys

import pytest
from ozobot.common.platform import (
    Platform,
    PlatformNotSupportedError,
    UnknownPlatformError,
    current_platform,
    select_platform,
)


@pytest.mark.parametrize(
    ("sys_platform", "platform"),
    [
        ("emscripten", Platform.WEB),
        ("android", Platform.ANDROID),
        ("linux", Platform.NATIVE),
        ("darwin", Platform.NATIVE),
        ("win32", Platform.NATIVE),
    ],
)
def test_current_platform(monkeypatch: pytest.MonkeyPatch, sys_platform: str, platform: Platform) -> None:
    monkeypatch.setattr(sys, "platform", sys_platform)
    assert current_platform() is platform


def test_unknown_platform(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(sys, "platform", "freebsd")
    with pytest.raises(UnknownPlatformError, match="freebsd"):
        current_platform()


@pytest.mark.parametrize(
    ("sys_platform", "expected"),
    [("emscripten", "web"), ("android", "android"), ("linux", "native")],
)
def test_select_platform(monkeypatch: pytest.MonkeyPatch, sys_platform: str, expected: str) -> None:
    monkeypatch.setattr(sys, "platform", sys_platform)
    assert select_platform("Feature", web=lambda: "web", android=lambda: "android", native=lambda: "native") == expected


def test_select_platform_only_calls_selected(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(sys, "platform", "android")

    def fail() -> str:
        raise AssertionError("factory of another platform called")

    assert select_platform("Feature", web=fail, android=lambda: "android", native=fail) == "android"


def test_select_platform_not_supported(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(sys, "platform", "android")
    with pytest.raises(PlatformNotSupportedError):
        select_platform("Camera", web=lambda: "web")
