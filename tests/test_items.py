"""Tests for coins, healing potions and the score area."""

from game import make_game, move_player
from main import SCREEN_SIZE_Y, GraphicsEngine, read_images, render

ROW = """
#######
#@$$p.#
#######
"""


def test_coin_is_collected():
    game = make_game(ROW)
    move_player(game, "right")
    assert game.player.coins == 1
    assert game.level.rows[1][2] == "."


def test_two_coins():
    game = make_game(ROW)
    move_player(game, "right")
    move_player(game, "right")
    assert game.player.coins == 2


def test_potion_heals():
    game = make_game(ROW)
    game.player.health = 1
    for _ in range(3):
        move_player(game, "right")
    assert game.player.health == 2
    assert game.level.rows[1][3] == "."


def test_potion_does_not_exceed_start_health():
    game = make_game(ROW)
    for _ in range(3):
        move_player(game, "right")
    assert game.player.health == 3


def test_render_has_score_area():
    frame = render(make_game(ROW, GraphicsEngine()), read_images())
    assert frame.shape == (SCREEN_SIZE_Y, 832, 3)
