from random import shuffle

from model.Biome import Biome
from model.Board import Board
from model.Direction import Direction
from model.Tile import Tile


class Linker:
    def __init__(self, board: Board):
        self.board = Board.copy(board)

        self.tile_and_link_board()

    def tile_fountain(self):
        fpx, fpy = self.board.fountain_point

        # make and place center
        c = Tile(Biome.C, fpx, fpy, self.board)
        c.place_in_board()

        # make and place f tiles around center
        n = Tile(Biome.F, fpx, fpy - 1, self.board)
        n.place_in_board()
        s = Tile(Biome.F, fpx, fpy + 1, self.board)
        s.place_in_board()
        e = Tile(Biome.F, fpx + 1, fpy, self.board)
        e.place_in_board()
        w = Tile(Biome.F, fpx - 1, fpy, self.board)
        w.place_in_board()
        ne = Tile(Biome.F, fpx + 1, fpy - 1, self.board)
        ne.place_in_board()
        se = Tile(Biome.F, fpx + 1, fpy + 1, self.board)
        se.place_in_board()
        nw = Tile(Biome.F, fpx - 1, fpy - 1, self.board)
        nw.place_in_board()
        sw = Tile(Biome.F, fpx - 1, fpy + 1, self.board)
        sw.place_in_board()

        # link together
        c.link_tile(Direction.N, n)
        c.link_tile(Direction.S, s)
        c.link_tile(Direction.E, e)
        c.link_tile(Direction.W, w)

        n.link_tile(Direction.E, ne)
        n.link_tile(Direction.W, nw)

        s.link_tile(Direction.E, se)
        s.link_tile(Direction.W, sw)

        e.link_tile(Direction.N, ne)
        e.link_tile(Direction.S, se)

        w.link_tile(Direction.N, nw)
        w.link_tile(Direction.S, sw)

    def tile_and_link_board(self):
        # tile the fountain area
        self.tile_fountain()

        fpx, fpy = self.board.fountain_point

        # start with whatever biome is north
        bpx, bpy = fpx, fpy - 2
        biome = self.board.get(bpx, bpy)

        # now start recursively linking northwards
        # we say Direction.S here because we are coming from South
        self.link_biome(
            self.board, bpx, bpy, biome, Direction.S, self.board.get(bpx, bpy + 1)
        )

        # now south
        bpx, bpy = fpx, fpy + 2
        biome = self.board.get(bpx, bpy)
        self.link_biome(
            self.board, bpx, bpy, biome, Direction.N, self.board.get(bpx, bpy - 1)
        )

        # now east
        bpx, bpy = fpx + 2, fpy
        biome = self.board.get(bpx, bpy)
        self.link_biome(
            self.board, bpx, bpy, biome, Direction.W, self.board.get(bpx - 1, bpy)
        )

        # now west
        bpx, bpy = fpx - 2, fpy
        biome = self.board.get(bpx, bpy)
        self.link_biome(
            self.board, bpx, bpy, biome, Direction.E, self.board.get(bpx + 1, bpy)
        )

    # recursive func for linking biomes
    @staticmethod
    def link_biome(
        board: Board, x, y, biome: Biome, dir_from: Direction, other: Tile, visited=None
    ):
        # this keeps track of all the x, y we have visited, and ensures we don't loop forever
        if visited is None:
            visited = set()

        # base cases 1, 2 & 3
        # 1 are we in bounds? just in case
        if not board.in_bounds(x, y):
            # debug
            # print(f'out of bounds! x: {x}, y: {y}')
            return

        # 2 are we on a different biome? includes walls, fountain, etc
        if board.get(x, y) != biome:
            # debug
            # print(f'biome is different! biome: {board.get(x, y)} should be: {biome}')
            return

        # 3 have we already visited this space?
        if (x, y) in visited:
            return

        # proceed 1 & 2
        # 1 make a tile here and link it to where we came from
        tile = Tile(biome, x, y, board)
        board.set(x, y, tile)
        tile.link_tile(dir_from, other)
        visited.add((x, y))
        # debug
        # print(board)

        # 2 recurse in all directions except the one we came from
        directions = [Direction.N, Direction.E, Direction.S, Direction.W]
        shuffle(directions)

        if dir_from == Direction.S:
            directions.remove(Direction.S)
        elif dir_from == Direction.N:
            directions.remove(Direction.N)
        elif dir_from == Direction.E:
            directions.remove(Direction.E)
        elif dir_from == Direction.W:
            directions.remove(Direction.W)

        for dir in directions:
            cx, cy = Direction.get_changes(dir)
            opposite_dir = Direction.get_opposite(dir)
            Linker.link_biome(board, x + cx, y + cy, biome, opposite_dir, tile, visited)

        # return if finished with all directions
        return
