```mermaid
classDiagram

class DAO {}
class AuthDAO {
    add_auth_data(User user, UUID auth_token)
}
class PlayerDAO {
    register(User user) None
}

class Handler {}
class PlayerHandler {
    +PlayerService playerService
    handle_registration(RegisterRequest registerReqeust) RegisterResponse
}

class Service {}
class PlayerService {
    +PlayerDAO playerDAO
    +AuthDAO authDAO
    +Callable[[], uuid.UUID] authGenerator

    register(RegisterRequest registerRequest) RegisterResult
}

class ConnectionManager {
    +games
    player_game
    connect(str gameId WebSocket ws)
    disconnect(WebSocket ws)
    broadcast_all(str gameId, dict message)
    broadcast_to_game(str gameId, dict message, Websocket | none exclude)

}
class WebSocketHandler {
    receive()
    send()
    accept()
    close()
}

DAO <|--AuthDAO
DAO <|--PlayerDAO

Handler <|.. PlayerHandler

Service <|.. PlayerService


```
