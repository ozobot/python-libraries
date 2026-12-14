# Backward compatibility, use `ozobot.libblockly.actors` instead.
# TODO: deprecate in a later release
# warnings.warn(
#     "`ozobot.libblockly.motion` is deprecated, use `ozobot.libblockly.actors` instead",
#     DeprecationWarning,
#     stacklevel=2,
# )
from ozobot.libblockly.actors.motion import set_wheel_speed

__all__ = ["set_wheel_speed"]
