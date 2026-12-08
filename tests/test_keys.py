"""Tests for US-16 (keys into the inventory) and US-17 (doors open with a key)."""

from game import Position, make_game, move_player


def test_key_is_picked_up():
    game = make_game("#####\n#@k.#\n#####")
    move_player(game, "right")
    assert game.player.inventory == ["key"]
    assert game.level.rows[1][2] == "."
    assert game.player.pos == Position(x=2, y=1)


def test_two_keys_are_collected_in_order():
    game = make_game("######\n#@kk.#\n######")
    move_player(game, "right")
    move_player(game, "right")
    assert game.player.inventory == ["key", "key"]


def test_door_without_key_blocks():
    game = make_game("#####\n#@D.#\n#####")
    move_player(game, "right")
    assert game.player.pos == Position(x=1, y=1)
    assert game.level.rows[1][2] == "D"


def test_door_with_key_opens_and_uses_one_key():
    game = make_game("######\n#@kD.#\n######")
    move_player(game, "right")
    move_player(game, "right")
    assert game.player.pos == Position(x=3, y=1)
    assert game.level.rows[1][3] == "d"
    assert game.player.inventory == []


def test_two_keys_one_door_leaves_one_key():
    game = make_game("#######\n#@kkD.#\n#######")
    for _ in range(2):
        move_player(game, "right")
    assert game.player.inventory == ["key", "key"]
    move_player(game, "right")
    assert game.level.rows[1][4] == "d"
    assert game.player.inventory == ["key"]


def test_open_door_is_walkable():
    game = make_game("#####\n#@d.#\n#####")
    move_player(game, "right")
    move_player(game, "right")
    assert game.player.pos == Position(x=3, y=1)
    assert game.level.rows[1][2] == "d"
