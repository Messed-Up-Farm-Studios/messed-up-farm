import uuid
from collections.abc import Callable

from model import User
from model.requests.RegisterRequest import RegisterRequest
from model.result.RegisterResult import RegisterResult
from server.daos.AuthDAO import AuthDAO
from server.daos.PlayerDAO import PlayerDAO


class PlayerService:
    def __init__(
        self,
        playerDAO: PlayerDAO,
        authDAO: AuthDAO,
        authGenerator: Callable[[], uuid.UUID],
    ) -> None:
        self.playerDAO = playerDAO
        self.authDAO = authDAO
        self.authGenerator = authGenerator

    def register(self, registerRequest: RegisterRequest) -> RegisterResult:
        username: str = registerRequest.username
        user = User(username)

        self.playerDAO.register(user)

        authToken = self.authGenerator()

        self.authDAO.add_auth_data(user, authToken)

        return RegisterResult(username=username, authToken=authToken)
