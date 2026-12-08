"""
graphics engine for 2D games: draws the game with OpenCV and reads the keyboard
"""

import os
import time
from dataclasses import dataclass

import cv2
import numpy as np

from game import DIRECTIONS, TILES, Position, move_player, start_game, tick

TILE_PATH = os.path.split(__file__)[0] + "/tiles"

# title of the game window
GAME_TITLE = "Dungeon Explorer"

# map keyboard keys to move commands
MOVES = {
    "a": "left",
    "d": "right",
    "w": "up",
    "s": "down",
}

#
# constants measured in pixels
#
SCREEN_SIZE_X, SCREEN_SIZE_Y = 832, 640  # 10 tiles of dungeon + 3 tiles of score area
HUD_X = 640  # the score area starts right of the dungeon
TILE_SIZE = 64
SLIDE_SPEED = 4  # pixels per frame while a tile slides (US-10)
FRAME_MS = 15  # wait per frame -> about 60 frames per second
TICK_SECONDS = 0.4  # monsters act every 0.4 s


def read_image(filename: str) -> np.ndarray:
    """
    Reads an image from the given filename and doubles its size.
    If the image file does not exist, an error is created.
    """
    img = cv2.imread(filename)  # sometimes returns None
    if img is None:
        raise OSError(f"Image not found: '{filename}'")
    img = np.kron(img, np.ones((2, 2, 1), dtype=img.dtype))  # double image size
    return img


def read_images():
    return {
        filename[:-4]: read_image(os.path.join(TILE_PATH, filename))
        for filename in os.listdir(TILE_PATH)
        if filename.endswith(".png")
    }


def draw_tile(frame, x, y, image, xbase=0, ybase=0):
    # calculate screen position in pixels
    xpos = xbase + x * TILE_SIZE
    ypos = ybase + y * TILE_SIZE
    # copy the image to the screen
    frame[ypos : ypos + TILE_SIZE, xpos : xpos + TILE_SIZE] = image


@dataclass
class Move:
    """A picture sliding from one tile to the next. Only the graphics know about this."""

    tile: str
    from_x: int
    from_y: int
    speed_x: int
    speed_y: int
    progress: int = 0


class GraphicsEngine:
    """Receives "something moves" from the game and animates it (observer pattern)."""

    def __init__(self):
        self.moves: list[Move] = []

    def create_move(self, tile: str, start: Position, direction: str) -> None:
        dx, dy = DIRECTIONS[direction]
        self.moves.append(Move(tile, start.x, start.y, dx * SLIDE_SPEED, dy * SLIDE_SPEED))

    def is_moving(self, tile: str) -> bool:
        return any(m.tile == tile for m in self.moves)

    def clean_moves(self) -> None:
        """Forget moves that have slid a full tile."""
        self.moves = [m for m in self.moves if m.progress * max(abs(m.speed_x), abs(m.speed_y)) < TILE_SIZE]


def draw_move(frame, move, images):
    draw_tile(
        frame,
        x=move.from_x,
        y=move.from_y,
        image=images[move.tile],
        xbase=move.progress * move.speed_x,
        ybase=move.progress * move.speed_y,
    )
    move.progress += 1


def draw_level(frame, level, images):
    """US-06/07/09: draw every tile of the map with the picture of its tile type."""
    for y, row in enumerate(level.rows):
        for x, symbol in enumerate(row):
            draw_tile(frame=frame, x=x, y=y, image=images[TILES[symbol].image])


KEY_ITEMS = ("key", "blue_key", "red_key")  # inventory items shown in the score area


def draw_hud(frame, game, images):
    """US-13/US-14: score area right of the dungeon: hearts, coins, keys."""
    player = game.player
    for i in range(player.health):
        draw_tile(frame, x=i, y=0, image=images["heart"], xbase=HUD_X)
    rows = [("coin", player.coins)]
    for name in KEY_ITEMS:  # one row per key type the player holds
        if name in player.inventory:
            rows.append((name, player.inventory.count(name)))
    for row, (name, count) in enumerate(rows, 1):
        draw_tile(frame, x=0, y=row, image=images[name], xbase=HUD_X)
        position = (HUD_X + TILE_SIZE + 10, row * TILE_SIZE + 42)
        cv2.putText(frame, str(count), position, cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255, 255, 255), 2)


def render(game, images):
    """Build one complete picture of the game (without showing it)."""
    engine = game.graphics
    # initialize screen
    frame = np.zeros((SCREEN_SIZE_Y, SCREEN_SIZE_X, 3), np.uint8)

    # draw the dungeon first, so everything else appears on top of it
    draw_level(frame, game.level, images)
    draw_hud(frame, game, images)

    # draw the player where it stands, unless it is sliding right now
    moving = isinstance(engine, GraphicsEngine) and engine.is_moving("player")
    if not moving:
        draw_tile(frame=frame, x=game.player.pos.x, y=game.player.pos.y, image=images["player"])

    # draw the monsters where they are
    for monster in game.monsters:
        draw_tile(frame=frame, x=monster.pos.x, y=monster.pos.y, image=images[monster.kind])

    # draw everything that moves
    for m in getattr(engine, "moves", []):
        draw_move(frame=frame, move=m, images=images)
    return frame


def handle_keyboard(game):
    """keys are mapped to move commands"""
    key = chr(cv2.waitKey(FRAME_MS) & 0xFF)
    if key == "q":
        game.status = "exited"
    return MOVES.get(key)


MESSAGES = {
    "finished": "You found the stairs and escaped the dungeon!",
    "lost": "You ran out of health. Game over.",
}


def main():
    images = read_images()
    engine = GraphicsEngine()
    game = start_game(graphics=engine)
    next_tick = time.monotonic() + TICK_SECONDS
    while game.status == "running":
        if time.monotonic() >= next_tick:
            tick(game)  # monsters and other timed things act
            next_tick += TICK_SECONDS
        cv2.imshow(GAME_TITLE, render(game, images))
        engine.clean_moves()
        queued_move = handle_keyboard(game)
        if not engine.is_moving("player") and queued_move:
            move_player(game, queued_move)

    cv2.destroyAllWindows()
    if game.status in MESSAGES:
        print(MESSAGES[game.status])


if __name__ == "__main__":
    main()
