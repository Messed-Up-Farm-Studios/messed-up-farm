from model import User


class PlayerDAO:
    def __init__(self) -> None:
        self.players: list[User] = []

    def register(self, user: User) -> None:
        self.players.append(user)
