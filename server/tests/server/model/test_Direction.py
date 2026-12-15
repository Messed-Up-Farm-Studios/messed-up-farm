import pytest

from model.Direction import Direction


@pytest.mark.parametrize(
    ("direction", "expected"),
    [
        (Direction.N, (0, -1)),
        (Direction.S, (0, 1)),
        (Direction.E, (1, 0)),
        (Direction.W, (-1, 0)),
    ],
)
def test_get_changes(direction, expected):
    assert Direction.get_changes(direction) == expected


@pytest.mark.parametrize(
    ("direction", "expected"),
    [
        (Direction.N, Direction.S),
        (Direction.S, Direction.N),
        (Direction.E, Direction.W),
        (Direction.W, Direction.E),
    ],
)
def test_get_opposite(direction, expected):
    assert Direction.get_opposite(direction) is expected


@pytest.mark.parametrize("direction", list(Direction))
def test_opposite_of_opposite_is_self(direction):
    assert Direction.get_opposite(Direction.get_opposite(direction)) is direction


@pytest.mark.parametrize("direction", list(Direction))
def test_opposite_changes_cancel_out(direction):
    dx, dy = Direction.get_changes(direction)
    ox, oy = Direction.get_changes(Direction.get_opposite(direction))
    assert (dx + ox, dy + oy) == (0, 0)


def test_get_changes_rejects_non_direction():
    # no branch matches, so the locals are never assigned
    with pytest.raises(UnboundLocalError):
        Direction.get_changes("N")


def test_get_opposite_of_non_direction_is_none():
    assert Direction.get_opposite("N") is None
