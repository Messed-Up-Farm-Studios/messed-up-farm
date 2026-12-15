import random
from collections import deque

import pytest

from model.Biome import Biome
from model.Board import Board
from model.Direction import Direction
from model.Linker import Linker
from model.Tile import Tile

SEEDS = range(25)
NEIGHBOURS = {"n": (0, -1), "e": (1, 0), "s": (0, 1), "w": (-1, 0)}
OPPOSITE = {"n": "s", "s": "n", "e": "w", "w": "e"}


@pytest.fixture(params=SEEDS)
def setup(request) -> tuple[Board, Linker]:
    random.seed(request.param)
    board = Board(9, 21, 9, 21)
    return board, Linker(board)


def tiles(board: Board) -> list[Tile]:
    return [cell for row in board.array for cell in row if isinstance(cell, Tile)]


def reachable_from(start: Tile) -> set[Tile]:
    seen = {start}
    queue = deque([start])
    while queue:
        t = queue.popleft()
        for attr in NEIGHBOURS:
            nxt = getattr(t, attr)
            if nxt is not None and nxt not in seen:
                seen.add(nxt)
                queue.append(nxt)
    return seen


# --- original board is left alone -------------------------------------------


def test_does_not_modify_input_board(setup):
    original, linker = setup
    assert linker.board is not original
    assert not tiles(original)


# --- every non-wall cell becomes a tile -------------------------------------


def test_every_non_wall_cell_is_a_tile(setup):
    _, linker = setup
    for row in linker.board.array:
        for cell in row:
            assert cell is Biome.W or isinstance(cell, Tile)


def test_walls_are_untouched(setup):
    original, linker = setup
    b = linker.board
    for y in range(b.height):
        for x in range(b.width):
            if original.get(x, y) is Biome.W:
                assert b.get(x, y) is Biome.W


def test_tile_biome_matches_original_cell(setup):
    original, linker = setup
    for t in tiles(linker.board):
        assert t.biome is original.get(t.x, t.y)


def test_tile_coordinates_match_position(setup):
    _, linker = setup
    b = linker.board
    for y in range(b.height):
        for x in range(b.width):
            cell = b.get(x, y)
            if isinstance(cell, Tile):
                assert (cell.x, cell.y) == (x, y)


# --- link structure ----------------------------------------------------------


def test_links_are_to_adjacent_cells(setup):
    _, linker = setup
    for t in tiles(linker.board):
        for attr, (dx, dy) in NEIGHBOURS.items():
            other = getattr(t, attr)
            if other is not None:
                assert (other.x, other.y) == (t.x + dx, t.y + dy)


def test_links_are_symmetric(setup):
    _, linker = setup
    for t in tiles(linker.board):
        for attr in NEIGHBOURS:
            other = getattr(t, attr)
            if other is not None:
                assert getattr(other, OPPOSITE[attr]) is t


def test_linked_string_matches_pointers(setup):
    _, linker = setup
    for t in tiles(linker.board):
        expected = "".join(d.upper() for d in "nesw" if getattr(t, d) is not None)
        assert t.linked == expected


def test_no_tile_links_to_itself_twice(setup):
    _, linker = setup
    for t in tiles(linker.board):
        assert len(t.linked) == len(set(t.linked))


def test_biome_tiles_only_link_within_biome_or_to_fountain(setup):
    _, linker = setup
    for t in tiles(linker.board):
        if t.biome in (Biome.F, Biome.C):
            continue
        for attr in NEIGHBOURS:
            other = getattr(t, attr)
            if other is not None:
                assert other.biome in (t.biome, Biome.F, Biome.C)


def test_every_tile_has_a_printable_char(setup):
    _, linker = setup
    for t in tiles(linker.board):
        assert str(t) is not None


# --- maze properties ---------------------------------------------------------


def test_whole_board_reachable_from_fountain(setup):
    _, linker = setup
    fx, fy = linker.board.fountain_point
    center = linker.board.get(fx, fy)
    assert reachable_from(center) == set(tiles(linker.board))


def test_biome_areas_are_trees(setup):
    # each biome is carved as a spanning tree: one link per tile back
    # toward where it came from, so links == tiles (incl. the entry link)
    _, linker = setup
    for biome in linker.board.biomes:
        biome_tiles = [t for t in tiles(linker.board) if t.biome is biome]
        links = sum(len(t.linked) for t in biome_tiles)
        entry = 1  # the link into the fountain ring is only counted once
        internal = (links - entry) // 2
        assert internal == len(biome_tiles) - 1


def test_fountain_center_links_all_four_ways(setup):
    _, linker = setup
    fx, fy = linker.board.fountain_point
    center = linker.board.get(fx, fy)
    assert center.biome is Biome.C
    assert center.linked == "NESW"


def test_fountain_edges_connect_out_to_biomes(setup):
    _, linker = setup
    b = linker.board
    fx, fy = b.fountain_point
    assert b.get(fx, fy - 1).n is b.get(fx, fy - 2)
    assert b.get(fx, fy + 1).s is b.get(fx, fy + 2)
    assert b.get(fx + 1, fy).e is b.get(fx + 2, fy)
    assert b.get(fx - 1, fy).w is b.get(fx - 2, fy)


# --- link_biome base cases ---------------------------------------------------


@pytest.fixture
def small_board() -> Board:
    random.seed(0)
    return Board(9, 9, 9, 9)


def test_link_biome_out_of_bounds_does_nothing(small_board):
    before = Board.copy(small_board)
    other = Tile(Biome.G, 0, 0, small_board)
    Linker.link_biome(small_board, -1, -1, Biome.G, Direction.S, other)
    assert small_board == before
    assert other.linked == ""


def test_link_biome_wrong_biome_does_nothing(small_board):
    before = Board.copy(small_board)
    other = Tile(Biome.G, 1, 1, small_board)
    # (0, 0) is always a wall
    Linker.link_biome(small_board, 0, 0, Biome.G, Direction.S, other)
    assert small_board == before
    assert other.linked == ""


def test_link_biome_already_visited_does_nothing(small_board):
    b = small_board
    fx, fy = b.fountain_point
    x, y = fx, fy - 2
    biome = b.get(x, y)
    before = Board.copy(b)
    other = Tile(Biome.F, x, y + 1, b)
    Linker.link_biome(b, x, y, biome, Direction.S, other, visited={(x, y)})
    assert b == before
    assert other.linked == ""
