import pytest

from app.switchboard import ActiveCall, Switchboard
from app.users import ForeignUser, LocalUser


def test_register_call_creates_local_and_foreign_users() -> None:
    switchboard = Switchboard()

    active_call = switchboard.register_call(
        "1,Ivan Ivanov,+79990000000,2,John Smith,+15551234567"
    )

    assert isinstance(active_call.caller, LocalUser)
    assert isinstance(active_call.receiver, ForeignUser)
    assert active_call.caller.id == 1
    assert active_call.receiver.id == 2


def test_register_call_counts_active_calls() -> None:
    switchboard = Switchboard()

    switchboard.register_call(
        "1,Ivan Ivanov,+79990000000,2,Petr Petrov,+78880000000"
    )
    switchboard.register_call(
        "3,John Smith,+15551234567,4,Jane Doe,+33123456789"
    )

    assert switchboard.get_active_calls_count() == 2


def test_register_call_counts_calls_between_local_and_foreign_users() -> None:
    switchboard = Switchboard()

    switchboard.register_call(
        "1,Ivan Ivanov,+79990000000,2,John Smith,+15551234567"
    )
    switchboard.register_call(
        "3,Petr Petrov,+78880000000,4,Maria Petrova,+79991112233"
    )
    switchboard.register_call(
        "5,Jane Doe,+33123456789,6,Alex Doe,+442012345678"
    )

    assert switchboard.get_active_calls_count() == 3
    assert switchboard.get_cross_border_calls_count() == 1

def test_register_call_returns_active_call() -> None:
    switchboard = Switchboard()

    active_call = switchboard.register_call(
        "1,Ivan Ivanov,+79990000000,2,Petr Petrov,+78880000000"
    )

    assert isinstance(active_call, ActiveCall)
    assert isinstance(active_call.caller, LocalUser)
    assert isinstance(active_call.receiver, LocalUser)


@pytest.mark.parametrize(
    ("raw_call", "is_cross_border"),
    [
        ("1,Ivan Ivanov,+79990000000,2,Petr Petrov,+78880000000", False),
        ("3,John Smith,+15551234567,4,Jane Doe,+33123456789", False),
        ("5,Ivan Ivanov,+79990000000,6,John Smith,+15551234567", True),
        ("7,John Smith,+15551234567,8,Ivan Ivanov,+79990000000", True),
    ],
)
def test_register_call_tracks_cross_border_calls(raw_call: str, is_cross_border: bool) -> None:
    switchboard = Switchboard()

    active_call = switchboard.register_call(raw_call)

    assert active_call.is_cross_border is is_cross_border
    assert switchboard.get_cross_border_calls_count() == int(is_cross_border)


@pytest.mark.parametrize(
    "raw_call",
    [
        "1,Ivan Ivanov,+79990000000,2,John Smith",
        "1,Ivan Ivanov,+79990000000,2,John Smith,+15551234567,extra",
        "1,,+79990000000,2,John Smith,+15551234567",
        "1,Ivan Ivanov,+79990000000,2, ,+15551234567",
    ],
)
def test_register_call_validates_raw_call_fields(raw_call: str) -> None:
    switchboard = Switchboard()

    with pytest.raises(ValueError):
        switchboard.register_call(raw_call)


def test_register_call_validates_raw_call_type() -> None:
    switchboard = Switchboard()

    with pytest.raises(TypeError):
        switchboard.register_call(None)  # type: ignore[arg-type]


@pytest.mark.parametrize(
    "raw_call",
    [
        "1,Ivan Ivanov,79990000000,2,John Smith,+15551234567",
        "1,Ivan Ivanov,+79990000000,2,John Smith,15551234567",
    ],
)
def test_register_call_validates_phone_prefix(raw_call: str) -> None:
    switchboard = Switchboard()

    with pytest.raises(ValueError):
        switchboard.register_call(raw_call)
