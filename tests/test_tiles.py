"""Tests for decoration, traps and teleporters."""

from game import Position, make_game, move_player


def test_fountain_and_statue_block():
    game = make_game("""
    #####
    #F@S#
    #####
    """)
    move_player(game, "left")
    assert game.player.pos == Position(x=2, y=1)
    move_player(game, "right")
    assert game.player.pos == Position(x=2, y=1)


def test_trap_hurts_every_time_and_stays():
    game = make_game("""
    #####
    #@T.#
    #####
    """)
    move_player(game, "right")
    assert game.player.health == 2
    move_player(game, "left")
    move_player(game, "right")
    assert game.player.health == 1
    assert game.level.rows[1][2] == "T"


def test_three_traps_lose_the_game():
    game = make_game("""
    #######
    #@TTT.#
    #######
    """)
    for _ in range(3):
        move_player(game, "right")
    assert game.player.health == 0
    assert game.status == "lost"


TELEPORT_MAP = """
#######
#@t.#t#
#######
"""


def test_teleporter_moves_to_the_other_one():
    game = make_game(TELEPORT_MAP)
    move_player(game, "right")
    assert game.player.pos == Position(x=5, y=1)


def test_single_teleporter_does_nothing():
    game = make_game("""
    #####
    #@t.#
    #####
    """)
    move_player(game, "right")
    assert game.player.pos == Position(x=2, y=1)


def test_teleporting_back_after_stepping_off_and_on():
    game = make_game("""
    #######
    #@t.t.#
    #######
    """)
    move_player(game, "right")
    assert game.player.pos == Position(x=4, y=1)
    move_player(game, "right")
    move_player(game, "left")
    assert game.player.pos == Position(x=2, y=1)
