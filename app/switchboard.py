from __future__ import annotations

from dataclasses import dataclass

from app.users import ForeignUser, LocalUser, User


LOCAL_PHONE_PREFIX = "+7"


@dataclass(slots=True)
class ActiveCall:
    caller: User
    receiver: User

    @property
    def is_cross_border(self) -> bool:
        return type(self.caller) is not type(self.receiver)


class Switchboard:
    def __init__(self) -> None:
        self._active_calls: list[ActiveCall] = []
        self._cross_border_calls_count = 0

    def register_call(self, raw_call: str) -> ActiveCall:
        '''
        Метод должен принимать только 1 строку и возвращать класс ActiveCall.
        На входе строка должна быть вида "caller_id,caller_name,caller_phone,reciever_id,reciever_name,reciever_phone"

        Например: "1001,Иван Петров,+71234567890,1085,Адам Яковлев,+71255556666"
        '''
        caller_id, caller_name, caller_phone, receiver_id, receiver_name, receiver_phone, = self._parse_raw_call(raw_call)

        active_call = ActiveCall(
            caller=self._build_user(caller_id, caller_name, caller_phone),
            receiver=self._build_user(receiver_id, receiver_name, receiver_phone),
        )
        self._active_calls.append(active_call)
        if active_call.is_cross_border:
            self._cross_border_calls_count += 1
        return active_call

    def get_active_calls_count(self) -> int:
        return len(self._active_calls)

    def get_cross_border_calls_count(self) -> int:
        return self._cross_border_calls_count

    @staticmethod
    def _build_user(user_id: str, fullname: str, phone: str) -> User:
        if phone.startswith(LOCAL_PHONE_PREFIX):
            user = LocalUser(int(user_id), fullname, phone)
        else:
            user = ForeignUser(int(user_id), fullname, phone)
        return user

    @staticmethod
    def _parse_raw_call(raw_call: str) -> tuple[str, str, str, str, str, str]:
        if not isinstance(raw_call, str):
            raise TypeError("raw_call must be str")

        parts = [part.strip() for part in raw_call.split(",")]
        if len(parts) != 6:
            raise ValueError("raw_call must contain 6 comma-separated fields")
        if any(not part for part in parts):
            raise ValueError("raw_call fields cannot be empty")
        if not all(char.isalpha() or char.isspace() for char in parts[1]):
            raise ValueError("caller fullname must contain only letters and spaces")
        if not all(char.isalpha() or char.isspace() for char in parts[4]):
            raise ValueError("receiver fullname must contain only letters and spaces")
        if not parts[2].startswith("+") or not parts[5].startswith("+"):
            raise ValueError("phone fields must start with '+'")
        if not parts[2][1:].isdigit() or not parts[5][1:].isdigit():
            raise ValueError("phone fields must contain only digits after '+'")

        return tuple(parts)
