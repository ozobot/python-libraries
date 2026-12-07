from ozobot.common.exceptions import OzobotError


class TransportError(OzobotError): ...


class DuplicateMessageIdError(TransportError):
    def __init__(self, id: int) -> None:
        super().__init__(f"Request with this message id is already pending: {id}")


class MalformedMessageError(TransportError):
    def __init__(self) -> None:
        super().__init__("Unable to parse received message")


class MissingMessageIdError(TransportError):
    def __init__(self, msg: str) -> None:
        super().__init__(f"Message id is missing: {msg}")


class AriProtocolError(OzobotError): ...


class AriProtocolCommandError(AriProtocolError):
    def __init__(self, command: str, return_value: str, *, description: str | None = None) -> None:
        if description:
            details = f"(returned: {return_value}, description: {description})"
        else:
            details = f"({return_value})"

        super().__init__(f"Ari protocol command failed: {command} {details}")


class DriverError(OzobotError): ...


class MemoryWriteUnsuccessfulError(DriverError):
    """Virtual memory write operation fails."""

    def __init__(self, name: str, reason: str) -> None:
        super().__init__(f"Could not write virtual memory value: '{reason}' on {name}'")


class MemoryReadUnsuccessfulError(DriverError):
    """Virtual memory read operation fails."""

    def __init__(self, name: str, reason: str) -> None:
        super().__init__(f"Could not read virtual memory: '{reason}' on '{name}'")


class HealthcheckTimeoutError(DriverError):
    """Healthcheck response not received within expiration time."""

    def __init__(self, expiration_s: float) -> None:
        super().__init__(f"Healthcheck response not received within {expiration_s}s")


class RobotAlreadyOpenError(DriverError):
    """The Android driver is opened again while it is open - there is only the robot it runs on."""

    def __init__(self) -> None:
        super().__init__(
            "The robot is already open - on Android there is only the robot the program runs on, "
            "close it before opening it again"
        )


class BlocklyApplicationNotResponding(DriverError):
    """Blockly application on Ari provided invalid or empty routing key"""

    def __init__(self) -> None:
        super().__init__("The Blockly application on Ari is unresponsive or not running")
