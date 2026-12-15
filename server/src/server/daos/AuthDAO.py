from uuid import UUID

from model import User


class AuthDAO:
    def __init__(self) -> None:
        pass

    def add_auth_data(self, user: User, auth_token: UUID) -> None:
        pass
