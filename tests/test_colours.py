"""Tests for US-18 (keys and doors in different colours)."""

import cv2

import main
from game import Position, make_game, move_player


def walk(game, n):
    for _ in range(n):
        move_player(game, "right")


def test_blue_key_opens_blue_door():
    game = make_game("######\n#@bB.#\n######")
    walk(game, 1)
    assert game.player.inventory == ["blue_key"]
    walk(game, 1)
    assert game.player.pos == Position(x=3, y=1)
    assert game.level.rows[1][3] == "d"
    assert game.player.inventory == []


def test_red_key_opens_red_door():
    game = make_game("######\n#@rR.#\n######")
    walk(game, 2)
    assert game.level.rows[1][3] == "d"
    assert game.player.inventory == []


def test_blue_key_does_not_open_red_door():
    game = make_game("######\n#@bR.#\n######")
    walk(game, 2)
    assert game.player.pos == Position(x=2, y=1)
    assert game.level.rows[1][3] == "R"
    assert game.player.inventory == ["blue_key"]


def test_plain_key_does_not_open_coloured_door():
    game = make_game("######\n#@kB.#\n######")
    walk(game, 2)
    assert game.player.pos == Position(x=2, y=1)
    assert game.level.rows[1][3] == "B"
    assert game.player.inventory == ["key"]


def test_coloured_key_does_not_open_plain_door():
    game = make_game("######\n#@bD.#\n######")
    walk(game, 2)
    assert game.level.rows[1][3] == "D"
    assert game.player.inventory == ["blue_key"]


def test_two_colours_in_pickup_order():
    game = make_game("######\n#@rb.#\n######")
    walk(game, 3)
    assert game.player.inventory == ["red_key", "blue_key"]


def test_one_key_used_per_door():
    game = make_game("#######\n#@bbB.#\n#######")
    walk(game, 2)
    assert game.player.inventory == ["blue_key", "blue_key"]
    walk(game, 1)
    assert game.level.rows[1][4] == "d"
    assert game.player.inventory == ["blue_key"]


def test_hud_shows_coloured_keys():
    game = make_game("######\n#@br.#\n######", graphics=main.GraphicsEngine())
    walk(game, 2)
    assert game.player.inventory == ["blue_key", "red_key"]
    frame = main.render(game, main.read_images())
    assert frame.shape == (640, 832, 3)
    assert frame[2 * 64 : 3 * 64, 640:704].any()
    assert frame[3 * 64 : 4 * 64, 640:704].any()


def test_tinted_tiles_exist():
    images = main.read_images()
    for name in ("blue_key", "red_key", "blue_door", "red_door"):
        assert name in images
    assert cv2.mean(images["blue_key"])[0] > cv2.mean(images["blue_key"])[2]
    assert cv2.mean(images["red_door"])[2] > cv2.mean(images["red_door"])[0]
