from __future__ import annotations

import json
from dataclasses import dataclass

import keyring

SERVICE = "ntu-cool"
USER_ID_KEY = "__current_user__"


class NoSessionError(Exception):
    pass


@dataclass(frozen=True)
class Session:
    user_id: str
    cookies: dict[str, str]


class SessionStore:
    def save(self, user_id: str, cookies: dict[str, str]) -> None:
        keyring.set_password(SERVICE, USER_ID_KEY, user_id)
        keyring.set_password(SERVICE, user_id, json.dumps(cookies))

    def load(self) -> Session:
        user_id = keyring.get_password(SERVICE, USER_ID_KEY)
        if not user_id:
            raise NoSessionError("no session stored; run: ntu-cool setup")
        raw = keyring.get_password(SERVICE, user_id)
        if not raw:
            raise NoSessionError("session record missing; run: ntu-cool setup")
        return Session(user_id=user_id, cookies=json.loads(raw))

    def clear(self) -> None:
        user_id = keyring.get_password(SERVICE, USER_ID_KEY)
        if user_id:
            keyring.delete_password(SERVICE, user_id)
        keyring.delete_password(SERVICE, USER_ID_KEY)
