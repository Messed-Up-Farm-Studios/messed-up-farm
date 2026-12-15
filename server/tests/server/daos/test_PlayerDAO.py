from server.daos.PlayerDAO import PlayerDAO
from  model import User

def test_register_adds_player() -> None:
    dao = PlayerDAO()
    user = User("jimmy")
    dao.register(user)
    assert dao.players == [user]
