import random

import pytest

from model.Biome import Biome
from model.Board import Board
from model.Direction import Direction
from model.Player import Player
from model.Tile import Tile


@pytest.fixture
def board() -> Board:
    random.seed(0)
    return Board(9, 9, 9, 9)


@pytest.fixture
def tile(board) -> Tile:
    return Tile(Biome.G, 3, 3, board)


def make(board, x=3, y=3, biome=Biome.G) -> Tile:
    return Tile(biome, x, y, board)


# --- construction -----------------------------------------------------------


def test_new_tile_has_no_links(tile):
    assert tile.linked == ""
    assert (tile.n, tile.e, tile.s, tile.w) == (None, None, None, None)


def test_new_tile_keeps_position_and_biome(tile, board):
    assert (tile.x, tile.y) == (3, 3)
    assert tile.biome is Biome.G
    assert tile.board is board


def test_new_tile_has_no_visitors(tile):
    assert tile.playersVisited == []


# --- place_in_board ---------------------------------------------------------


def test_place_in_board(tile, board):
    tile.place_in_board()
    assert board.get(3, 3) is tile


def test_place_out_of_bounds_raises(board):
    with pytest.raises(IndexError):
        make(board, x=board.width).place_in_board()


# --- link_tile --------------------------------------------------------------


@pytest.mark.parametrize(
    ("direction", "attr", "back_attr", "link", "back_link"),
    [
        (Direction.N, "n", "s", "N", "S"),
        (Direction.E, "e", "w", "E", "W"),
        (Direction.S, "s", "n", "S", "N"),
        (Direction.W, "w", "e", "W", "E"),
    ],
)
def test_link_is_two_way(board, direction, attr, back_attr, link, back_link):
    a, b = make(board), make(board, x=4)
    a.link_tile(direction, b)
    assert getattr(a, attr) is b
    assert getattr(b, back_attr) is a
    assert a.linked == link
    assert b.linked == back_link


def test_links_are_sorted_nesw(board):
    center = make(board)
    for d in (Direction.W, Direction.S, Direction.N, Direction.E):
        center.link_tile(d, make(board))
    assert center.linked == "NESW"


def test_links_sorted_when_added_out_of_order(board):
    t = make(board)
    t.link_tile(Direction.W, make(board))
    t.link_tile(Direction.N, make(board))
    assert t.linked == "NW"


def test_link_with_invalid_direction_does_nothing(board):
    a, b = make(board), make(board)
    a.link_tile("N", b)
    assert a.linked == b.linked == ""
    assert a.n is None


# --- __str__ ----------------------------------------------------------------


def test_str_without_links_is_biome_letter(board):
    assert str(make(board, biome=Biome.O)) == "O"


@pytest.mark.parametrize(
    ("linked", "char"),
    [
        ("NESW", "┼"),
        ("NS", "│"),
        ("EW", "─"),
        ("NE", "└"),
        ("NW", "┘"),
        ("ES", "┌"),
        ("SW", "┐"),
        ("NEW", "┴"),
        ("NES", "├"),
        ("NSW", "┤"),
        ("ESW", "┬"),
        ("S", "╷"),
        ("W", "╴"),
        ("N", "╵"),
        ("E", "╶"),
    ],
)
def test_str_for_links(tile, linked, char):
    tile.linked = linked
    assert str(tile) == char


@pytest.mark.parametrize(
    "dirs",
    [
        [Direction.N, Direction.S],
        [Direction.E, Direction.W],
        [Direction.S, Direction.E, Direction.N],
        [Direction.W, Direction.N, Direction.E, Direction.S],
    ],
)
def test_every_real_link_combo_has_a_char(board, dirs):
    t = make(board)
    for d in dirs:
        t.link_tile(d, make(board))
    assert str(t) not in (None, "G")


# --- playerVisits -----------------------------------------------------------


def test_player_visit_is_recorded(tile):
    p = Player(username="jimmy", age=20)
    tile.playerVisits(p)
    assert tile.playersVisited == [p]


def test_different_players_are_both_recorded(tile):
    a = Player(username="a", age=20)
    b = Player(username="b", age=30)
    tile.playerVisits(a)
    tile.playerVisits(b)
    assert tile.playersVisited == [a, b]


def test_same_player_visiting_twice_is_recorded_once(tile):
    p = Player(username="jimmy", age=20)
    tile.playerVisits(p)
    tile.playerVisits(p)
    assert tile.playersVisited == [p]
