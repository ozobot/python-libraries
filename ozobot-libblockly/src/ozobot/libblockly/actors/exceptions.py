from ozobot.actors.exceptions import ActorError


class ActorNotOpenedError(ActorError):
    def __init__(self, handle: type, actor: str):
        super().__init__(
            f"Actor not opened, use it with `async with`: {handle.__name__}(name={actor!r})",
            context={"name": actor},
        )
