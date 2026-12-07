"""
graphics engine for 2D games
"""

import os

import cv2
import numpy as np

from game import TILES, move_player, start_game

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
SCREEN_SIZE_X, SCREEN_SIZE_Y = 640, 640
TILE_SIZE = 64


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


def clean_moves(game, moves):
    result = []
    for m in moves:
        if m.progress * max(abs(m.speed_x), abs(m.speed_y)) < TILE_SIZE:
            result.append(m)
        else:
            m.complete = True
            if m.finished is not None:
                m.finished(game)
    return result


def is_player_moving(moves):
    return any(m.tile == "player" for m in moves)


def draw_level(frame, level, images):
    """US-06/07/09: draw every tile of the map with the picture of its tile type."""
    for y, row in enumerate(level.rows):
        for x, symbol in enumerate(row):
            draw_tile(frame=frame, x=x, y=y, image=images[TILES[symbol].image])


def render(game, images, moves):
    """Build one complete picture of the game (without showing it)."""
    # initialize screen
    frame = np.zeros((SCREEN_SIZE_Y, SCREEN_SIZE_X, 3), np.uint8)

    # draw the dungeon first, so everything else appears on top of it
    draw_level(frame, game.level, images)

    # draw player
    while game.moves:
        moves.append(game.moves.pop())
    if not is_player_moving(moves):
        draw_tile(frame=frame, x=game.player.pos.x, y=game.player.pos.y, image=images["player"])

    # draw everything that moves
    for m in moves:
        draw_move(frame=frame, move=m, images=images)
    return frame


def draw(game, images, moves):
    # display complete image
    cv2.imshow(GAME_TITLE, render(game, images, moves))


def handle_keyboard(game):
    """keys are mapped to move commands"""
    key = chr(cv2.waitKey(1) & 0xFF)
    if key == "q":
        game.status = "exited"
    return MOVES.get(key)


def main():
    images = read_images()
    game = start_game()
    queued_move = None
    moves = []
    while game.status == "running":
        draw(game, images, moves)
        moves = clean_moves(game, moves)
        queued_move = handle_keyboard(game)
        if not is_player_moving(moves) and queued_move:
            move_player(game, queued_move)

    cv2.destroyAllWindows()
    if game.status == "finished":
        print("You found the stairs and escaped the dungeon!")


if __name__ == "__main__":
    main()
