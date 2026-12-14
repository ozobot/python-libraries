from __future__ import annotations

from ozobot.actors.linefollower import light_effects, special_moves


async def move_circle(radius_mm: float, speed_mmps: float, duration_s: float, *, clockwise: bool = False) -> None:
    await special_moves.circle(radius_mm, speed_mmps, duration_s, clockwise=clockwise)


async def move_zigzag(speed_mmps: float) -> None:
    await special_moves.zigzag(speed_mmps)


async def move_wave(speed_mmps: float) -> None:
    await special_moves.wave(speed_mmps)


async def animate_police_lights() -> None:
    await light_effects.police_lights()


async def animate_rainbow() -> None:
    await light_effects.rainbow()


async def animate_traffic_lights() -> None:
    await light_effects.traffic_lights()


async def animate_disco() -> None:
    await light_effects.disco()


async def animate_christmas_tree() -> None:
    await light_effects.christmas_tree()


async def animate_firework() -> None:
    await light_effects.firework()
