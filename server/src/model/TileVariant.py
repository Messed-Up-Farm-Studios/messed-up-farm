from dataclasses import dataclass


@dataclass
class TileVariant:
    name: str
    openings: set[str]
    # which index in the spritesheet our tile image is
    texture_index: int
    # each tuple is offset x, offset y, width, height
    # these offsets are relative to a tiles' center
    collision_tuples: list[tuple[int, int, int, int]]


# d
