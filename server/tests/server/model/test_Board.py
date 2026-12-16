import random

import pytest

from model.Biome import Biome
from model.Board import Board

SEEDS = range(25)
QUADRANT_BIOMES = {Biome.T, Biome.G, Biome.O, Biome.D, Biome.S}


@pytest.fixture
def board() -> Board:
    random.seed(1234)
    return Board(9, 21, 9, 21)


@pytest.fixture(params=SEEDS)
def seeded_board(request) -> Board:
    random.seed(request.param)
    return Board(9, 21, 9, 21)


# --- construction -----------------------------------------------------------


def test_dimensions_within_range(seeded_board):
    assert 9 <= seeded_board.width <= 21
    assert 9 <= seeded_board.height <= 21


def test_array_matches_dimensions(seeded_board):
    assert len(seeded_board.array) == seeded_board.height
    assert all(len(row) == seeded_board.width for row in seeded_board.array)


def test_fixed_range_gives_fixed_size():
    b = Board(11, 11, 13, 13)
    assert (b.width, b.height) == (11, 13)


def test_picks_four_distinct_biomes(seeded_board):
    assert len(seeded_board.biomes) == 4
    assert len(set(seeded_board.biomes)) == 4
    assert set(seeded_board.biomes) <= QUADRANT_BIOMES


def test_every_cell_is_filled(seeded_board):
    for row in seeded_board.array:
        assert None not in row


def test_only_expected_biomes_on_board(seeded_board):
    allowed = set(seeded_board.biomes) | {Biome.W, Biome.F, Biome.C}
    cells = {cell for row in seeded_board.array for cell in row}
    assert cells <= allowed


def test_all_four_biomes_appear(seeded_board):
    cells = {cell for row in seeded_board.array for cell in row}
    assert set(seeded_board.biomes) <= cells


def test_same_seed_gives_same_board():
    random.seed(42)
    a = Board(9, 21, 9, 21)
    random.seed(42)
    b = Board(9, 21, 9, 21)
    assert a == b


# --- walls ------------------------------------------------------------------


def test_border_is_all_walls(seeded_board):
    b = seeded_board
    for x in range(b.width):
        assert b.get(x, 0) is Biome.W
        assert b.get(x, b.height - 1) is Biome.W
    for y in range(b.height):
        assert b.get(0, y) is Biome.W
        assert b.get(b.width - 1, y) is Biome.W


def test_no_walls_inside_border(seeded_board):
    b = seeded_board
    for y in range(1, b.height - 1):
        for x in range(1, b.width - 1):
            assert b.get(x, y) is not Biome.W


# --- fountain ---------------------------------------------------------------


def test_fountain_center(seeded_board):
    fx, fy = seeded_board.fountain_point
    assert seeded_board.get(fx, fy) is Biome.C


def test_fountain_ring(seeded_board):
    fx, fy = seeded_board.fountain_point
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            if (dx, dy) != (0, 0):
                assert seeded_board.get(fx + dx, fy + dy) is Biome.F


def test_exactly_one_center_and_eight_fountain_tiles(seeded_board):
    cells = [cell for row in seeded_board.array for cell in row]
    assert cells.count(Biome.C) == 1
    assert cells.count(Biome.F) == 8


def test_fountain_ring_does_not_touch_walls(seeded_board):
    # the linker starts two cells out from the fountain, so the ring
    # needs at least one biome cell between it and the border
    b = seeded_board
    fx, fy = b.fountain_point
    assert fx - 1 >= 2
    assert fx + 1 <= b.width - 3
    assert fy - 1 >= 2
    assert fy + 1 <= b.height - 3


def test_biomes_on_each_side_of_fountain(seeded_board):
    b = seeded_board
    fx, fy = b.fountain_point
    sides = [b.get(fx, fy - 2), b.get(fx + 2, fy), b.get(fx, fy + 2), b.get(fx - 2, fy)]
    assert set(sides) == set(b.biomes)


# --- in_bounds / get / set --------------------------------------------------


def test_in_bounds_corners(board):
    assert board.in_bounds(0, 0)
    assert board.in_bounds(board.width - 1, board.height - 1)


@pytest.mark.parametrize("offset", [(-1, 0), (0, -1)])
def test_in_bounds_negative(board, offset):
    assert not board.in_bounds(*offset)


def test_in_bounds_past_edges(board):
    assert not board.in_bounds(board.width, 0)
    assert not board.in_bounds(0, board.height)


def test_set_then_get(board):
    board.set(3, 4, "x")
    assert board.get(3, 4) == "x"
    assert board.array[4][3] == "x"  # array is [y][x]


def test_get_out_of_bounds_raises(board):
    with pytest.raises(IndexError):
        board.get(board.width, 0)
    with pytest.raises(IndexError):
        board.get(-1, 0)


def test_set_out_of_bounds_raises(board):
    with pytest.raises(IndexError):
        board.set(0, board.height, Biome.W)


# --- copy / eq --------------------------------------------------------------


def test_copy_is_equal(board):
    assert Board.copy(board) == board


def test_copy_keeps_dimensions(board):
    c = Board.copy(board)
    assert (c.width, c.height) == (board.width, board.height)


def test_copy_is_deep(board):
    c = Board.copy(board)
    c.set(1, 1, "changed")
    assert board.get(1, 1) != "changed"
    assert c != board


def test_copy_biomes_list_is_independent(board):
    c = Board.copy(board)
    c.biomes.append(Biome.W)
    assert Biome.W not in board.biomes


def test_not_equal_to_non_board(board):
    assert board != "board"
    assert board != None  # noqa: E711


def test_not_equal_with_different_fountain(board):
    c = Board.copy(board)
    c.fountain_point = (0, 0)
    assert c != board


def test_not_equal_with_different_biomes(board):
    c = Board.copy(board)
    c.biomes = list(reversed(c.biomes))
    assert c != board


# --- __str__ ----------------------------------------------------------------


def test_str_shape(board):
    lines = str(board).splitlines()
    assert len(lines) == board.height
    assert all(len(line) == board.width for line in lines)


def test_str_uses_biome_letters(board):
    fx, fy = board.fountain_point
    assert str(board).splitlines()[fy][fx] == "C"


def test_str_shows_none_as_dash(board):
    board.set(1, 1, None)
    assert str(board).splitlines()[1][1] == "-"
