"""Test collisions against a 3-pixel border around a 48x48 tile.

Put this file beside:
    StoneWallFullBorder.png (or .jpg/.jpeg/.webp)
    cow.png (or .jpg/.jpeg/.webp)

Run with:
    python arcade_collision_test.py

Move the cow with WASD or the arrow keys. The wall colliders are separate
invisible rectangles, so the player should stay inside the tile's 42x42 center.
"""

from pathlib import Path
import math

import arcade

TILE_SIZE = 48
WALL_THICKNESS = 3
PLAYER_MAX_SIZE = 24
PLAYER_SPEED = 3  # pixels per physics-engine update
WINDOW_WIDTH = 640
WINDOW_HEIGHT = 480


def find_image(stem: str) -> Path:
    """Find an image by filename stem, ignoring the extension and letter case."""
    folder = Path(__file__).resolve().parent
    supported_extensions = {".png", ".jpg", ".jpeg", ".webp", ".bmp"}

    for path in folder.iterdir():
        if path.is_file() and path.stem.casefold() == stem.casefold():
            if path.suffix.casefold() in supported_extensions:
                return path

    expected = ", ".join(stem + ext for ext in sorted(supported_extensions))
    raise FileNotFoundError(
        f"Couldn't find {stem!r} beside this test file. Expected one of: {expected}"
    )


def add_wall_border(
    wall_colliders: arcade.SpriteList,
    center_x: float,
    center_y: float,
) -> None:
    """Add four colliders for the outside 3-pixel rim of one 48x48 tile."""
    inner_size = TILE_SIZE - 2 * WALL_THICKNESS  # 42 pixels
    half_tile = TILE_SIZE / 2
    half_wall = WALL_THICKNESS / 2

    # Left/right bars cover the corners too. Top/bottom fill the gap between them.
    parts = [
        (WALL_THICKNESS, TILE_SIZE, center_x - half_tile + half_wall, center_y),
        (WALL_THICKNESS, TILE_SIZE, center_x + half_tile - half_wall, center_y),
        (inner_size, WALL_THICKNESS, center_x, center_y + half_tile - half_wall),
        (inner_size, WALL_THICKNESS, center_x, center_y - half_tile + half_wall),
    ]

    for width, height, x, y in parts:
        # These sprites are not drawn; they are only used as physics walls.
        collider = arcade.SpriteSolidColor(
            width,
            height,
            center_x=x,
            center_y=y,
            color=arcade.color.WHITE,
        )
        wall_colliders.append(collider)


class CollisionTest(arcade.Window):
    def __init__(self) -> None:
        super().__init__(WINDOW_WIDTH, WINDOW_HEIGHT, "Arcade Tile Collision Test")
        self.background_color = arcade.color.DARK_SLATE_GRAY

        wall_image = find_image("StoneWallFullBorder")
        cow_image = find_image("cow")

        self.tile = arcade.Sprite(str(wall_image))
        if round(self.tile.width) != TILE_SIZE or round(self.tile.height) != TILE_SIZE:
            raise ValueError(
                f"StoneWallFullBorder must be {TILE_SIZE}x{TILE_SIZE}; "
                f"found {self.tile.width:g}x{self.tile.height:g}."
            )
        self.tile.center_x = WINDOW_WIDTH / 2
        self.tile.center_y = WINDOW_HEIGHT / 2
        self.tile_list = arcade.SpriteList()
        self.tile_list.append(self.tile)

        # Keep colliders separate from the sprites drawn in on_draw().
        self.wall_colliders = arcade.SpriteList(
            use_spatial_hash=True,
            spatial_hash_cell_size=TILE_SIZE,
        )
        add_wall_border(
            self.wall_colliders,
            center_x=self.tile.center_x,
            center_y=self.tile.center_y,
        )

        self.player = arcade.Sprite(str(cow_image))
        scale = min(
            PLAYER_MAX_SIZE / self.player.width,
            PLAYER_MAX_SIZE / self.player.height,
        )
        self.player.scale = scale
        self.player.center_x = self.tile.center_x
        self.player.center_y = self.tile.center_y
        self.player_list = arcade.SpriteList()
        self.player_list.append(self.player)

        self.physics_engine = arcade.PhysicsEngineSimple(
            self.player,
            self.wall_colliders,
        )
        self.pressed_keys: set[int] = set()

    def on_draw(self) -> None:
        self.clear()
        self.tile_list.draw()
        self.player_list.draw()
        arcade.draw_text(
            "Move with WASD or arrow keys. Try pushing into the border.",
            12,
            12,
            arcade.color.WHITE,
            14,
        )

    def on_key_press(self, key: int, modifiers: int) -> None:
        if key == arcade.key.ESCAPE:
            self.close()
            return

        self.pressed_keys.add(key)
        self.update_player_velocity()

    def on_key_release(self, key: int, modifiers: int) -> None:
        self.pressed_keys.discard(key)
        self.update_player_velocity()

    def update_player_velocity(self) -> None:
        dx = int(
            arcade.key.D in self.pressed_keys or arcade.key.RIGHT in self.pressed_keys
        ) - int(
            arcade.key.A in self.pressed_keys or arcade.key.LEFT in self.pressed_keys
        )
        dy = int(
            arcade.key.W in self.pressed_keys or arcade.key.UP in self.pressed_keys
        ) - int(
            arcade.key.S in self.pressed_keys or arcade.key.DOWN in self.pressed_keys
        )

        # Normalize diagonal movement so it isn't faster than horizontal/vertical.
        length = math.hypot(dx, dy)
        if length:
            self.player.change_x = dx / length * PLAYER_SPEED
            self.player.change_y = dy / length * PLAYER_SPEED
        else:
            self.player.change_x = 0
            self.player.change_y = 0

    def on_update(self, delta_time: float) -> None:
        self.physics_engine.update()


def main() -> None:
    CollisionTest()
    arcade.run()


if __name__ == "__main__":
    main()
