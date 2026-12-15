from model.Biome import Biome
from model.Direction import Direction
from model.Player import Player
from model.Board import Board


class Tile:
    def __init__(self, biome: Biome, x: int, y: int, board: Board):
        self.biome = biome

        # this is to know for whom the tile should appear on the map
        # tiles will only appear once visited, except for the main fountain
        self.playersVisited: list[Player] = []

        # location of tile on the board
        self.x = x
        self.y = y
        self.board = board

        # set to none initially, will eventually get linked
        self.n: Tile | None = None
        self.e: Tile | None = None
        self.s: Tile | None = None
        self.w: Tile | None = None

        # this will be used to see what links it has, and based off of that ->
        # we can determine which pixel representation to use
        self.linked: str = ''


    def playerVisits(self, player: Player):
        if Player not in self.playersVisited:
            self.playersVisited.append(player)


    def place_in_board(self):
        self.board.set(self.x, self.y, self)


    def link_tile(self, dir_to_other: Direction, tileToConnect: "Tile"):
        # literally link tile, in both directions
        # also record link in string so that we can assign a char when printing
        if dir_to_other == Direction.N:
            self.n = tileToConnect
            tileToConnect.s = self
            self.linked += 'N'
            tileToConnect.linked += 'S'
        elif dir_to_other == Direction.E:
            self.e = tileToConnect
            tileToConnect.w = self
            self.linked += 'E'
            tileToConnect.linked += 'W'
        elif dir_to_other == Direction.S:
            self.s = tileToConnect
            tileToConnect.n = self
            self.linked += 'S'
            tileToConnect.linked += 'N'
        elif dir_to_other == Direction.W:
            self.w = tileToConnect
            tileToConnect.e = self
            self.linked += 'W'
            tileToConnect.linked += 'E'

        # sort linked so that we can match it easier, key is NESW
        for tile in [self, tileToConnect]:
            sorted_links = "".join(sorted(tile.linked, key= 'NESW'.index))
            tile.linked = sorted_links
        

    def __str__(self):
        # if no links, just represent with biome
        if not self.linked:
            return f'{self.biome.name}'

        # if there are links, match links to char
        match self.linked:
            case "NESW":
                return "┼"
            case "NS":
                return "│"
            case "EW":
                return "─"
            case "NE":
                return "└"
            case "NW":
                return "┘"
            case "ES":
                return "┌"
            case "SW":
                return "┐"
            case "NEW":
                return "┴"
            case "NES":
                return "├"
            case "NSW":
                return "┤"
            case "ESW":
                return "┬"
            case "S":
                return "╷"
            case "W":
                return "╴"
            case "N":
                return "╵"
            case "E":
                return "╶"


    def get_tile_variants(self):
        pass
