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


if __name__ == "__main__":
    biome_board = Board(9, 21, 9, 21)
    print(biome_board)
    linky = Linker(biome_board)
    print(linky.board)

    # TODO:
# Arcade doesn't display your Board or Tile objects automatically. Your current setup already has the basic rendering pattern:
# GameView owns SpriteLists and draws them in on_draw; MessedUpFarmApp adds a cow sprite and one dirt sprite.
# Each board cell will need to be translated into a sprite, positioned on screen, and added to a list.
# Arcade batches each SpriteList for drawing. Arcade SpriteLists
# How your model can drive the display
# Your model already contains the useful rendering data:
# - Board.array is the grid of cells.
# - Each Tile has a biome, grid coordinates, and a linked string such as "NS" or "NESW".
# - Tile.__str__() turns those links into characters for a text preview. That string is a debugging representation;
# Arcade needs an image texture for the cell.
# A renderer could select an image using the tile's biome and links together, conceptually:

# (biome, linked) → sprite texture

# That lets the same connection shape have different art in different biomes. It also keeps the board generation independent of drawing.

# One coordinate detail to account for: board rows grow downward, while Arcade's world Y axis grows upward.
# So converting a row to a sprite position requires flipping the row direction. Arcade coordinates use a bottom-left origin.
# Arcade coordinate system
# Your sprite sheet
# StoneWalls_SpriteSheet.png is 192x192 pixels and appears arranged as a 4x4 sheet.
# The corresponding Piskel project describes 48x48 art, so it looks like the individual cells are 48x48 pixels.
# Arcade's SpriteSheet can slice one image into separate textures in memory;
# you don't necessarily need to export every slice as a separate image. Arcade SpriteSheet

# Before wiring it to the model, make a small lookup table from each connection pattern to the right sheet cell
# and check that all patterns your generator can produce have an image.
# The model's linked string is a better key than the Unicode character: it describes the actual connections directly.
# Collision and Tiled
# Tiled can define collision shapes on tiles in its Tile Collision Editor. Tiled tile collision editor Arcade can also load Tiled JSON maps and create sprite lists for their layers, with options such as spatial hashing for collision checks. Arcade Tiled map reader

# For this project, the important choice is how movement should work:
# - Grid-step movement: use the Tile links to decide whether a move to a neighboring cell is allowed.
# That fits your current graph model and avoids making every rendered tile's art carry collision behavior.
# - Continuous movement: use collision shapes for the actual wall parts, because a corridor tile may be partly walkable.
#  A full-square collision on every wall-looking tile would block the corridor too.
# Tiled is useful for editing the tileset's collision shapes and for hand-authored maps.
# Since your maze is generated at runtime, it won't by itself turn a generated Board into a Tiled map; your game still needs to use the generated cells to choose textures and apply movement rules. No files or code were changed.
