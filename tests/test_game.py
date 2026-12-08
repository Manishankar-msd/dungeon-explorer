"""Tests for the core game logic: data model, movement, walls, stairs, graphics notification."""

import pytest
from pydantic import ValidationError

import game as g
from game import DIRECTIONS, TILES, Level, Position, damage, make_game, move_player, start_game


class RecordingGraphics:
    """A dummy graphics engine: same interface as the real one, only writes down what it was told."""

    def __init__(self):
        self.moves = []

    def create_move(self, tile, start, direction):
        self.moves.append((tile, (start.x, start.y), direction))


OPEN_ROOM = """
#####
#...#
#.@.#
#...#
#####
"""

# --- data model --------------------------------------------------------------------------


def test_start_game_has_10_by_10_map():
    game = start_game()
    assert (game.level.width, game.level.height) == (10, 10)
    assert game.status == "running"
    assert game.player.pos == game.level.start


def test_player_starts_with_health_and_empty_pockets():
    player = start_game().player
    assert (player.health, player.coins, player.inventory) == (3, 0, [])


def test_every_tile_type_has_a_picture_name():
    for tile in TILES.values():
        assert tile.image


def test_make_game_reads_the_start_marker():
    game = make_game(OPEN_ROOM)
    assert game.player.pos == Position(x=2, y=2)
    assert "@" not in "".join(game.level.rows)


def test_rows_of_different_length_are_rejected():
    with pytest.raises(ValidationError, match="same length"):
        Level(name="bad", rows=["###", "##"], start=Position(x=0, y=0))


def test_unknown_symbol_is_rejected():
    with pytest.raises(ValidationError, match="unknown map symbols"):
        Level(name="bad", rows=["#?#"], start=Position(x=0, y=0))


def test_start_on_a_wall_is_rejected():
    with pytest.raises(ValidationError, match="not a walkable"):
        Level(name="bad", rows=["###", "#.#", "###"], start=Position(x=0, y=0))


def test_set_tile_changes_one_tile():
    game = make_game(OPEN_ROOM)
    game.level.set_tile(Position(x=1, y=1), "#")
    assert game.level.rows[1] == "##..#"


# --- US-04 four directions ------------------------------------------------------------------


@pytest.mark.parametrize(
    ("direction", "expected"),
    [("left", (1, 2)), ("right", (3, 2)), ("up", (2, 1)), ("down", (2, 3))],
)
def test_player_moves_in_all_four_directions(direction, expected):
    game = make_game(OPEN_ROOM)
    move_player(game, direction)
    assert (game.player.pos.x, game.player.pos.y) == expected


# --- US-06 floor, US-07 walls -----------------------------------------------------------------


def test_level_1_has_a_wall_border():
    rows = start_game().level.rows
    assert set(rows[0]) == set(rows[-1]) == {"#"}
    assert all(row[0] == "#" and row[-1] == "#" for row in rows)


def test_wall_stops_the_player():
    game = make_game("""
        ###
        #@#
        ###
    """)
    for direction in DIRECTIONS:
        move_player(game, direction)
    assert game.player.pos == Position(x=1, y=1)


def test_map_edge_is_never_crossed_even_without_walls():
    game = make_game("@.")
    for direction in DIRECTIONS:
        move_player(game, direction)
        assert game.level.inside(game.player.pos)


# --- US-09 stairs -------------------------------------------------------------------------------


def test_stepping_on_stairs_finishes_the_game():
    game = make_game("#@x#")
    move_player(game, "right")
    assert game.status == "finished"


def reachable(level, passable_extra=""):
    """All tiles the player can reach from the start; teleporters jump to their partner."""
    seen, todo = {(level.start.x, level.start.y)}, [level.start]
    while todo:
        pos = todo.pop()
        steps = [pos.step(d) for d in DIRECTIONS]
        if level.rows[pos.y][pos.x] == "t":
            steps += level.find("t")
        for nxt in steps:
            ok = level.inside(nxt) and (level.is_walkable(nxt) or level.rows[nxt.y][nxt.x] in passable_extra)
            if ok and (nxt.x, nxt.y) not in seen:
                seen.add((nxt.x, nxt.y))
                todo.append(nxt)
    return {level.rows[y][x] for x, y in seen}


def test_level_1_locks_really_block():
    """Without opening anything, neither the stairs nor the red key can be reached."""
    level = start_game().level
    assert "x" not in reachable(level)
    assert "r" not in reachable(level)


# the walkthrough: hidden room -> switch -> blue door + potion -> red key behind the gate -> red door -> stairs
WALKTHROUGH = (
    "down down down down down right left up up up up up "  # trigger opens the hidden wall: 2 coins, blue key
    "right right right down down down down down down down "  # coin, trap, corridor, switch opens the gate
    "left left left right right right "  # blue key opens the blue door, potion heals the trap damage
    "up up up up right right down down up up "  # through the gate: red key
    "right right up up up"  # red key opens the red door, stairs
)


def test_level_1_can_be_won():
    game = start_game()  # no ticks here, so the fireball stays put
    for direction in WALKTHROUGH.split():
        move_player(game, direction)
    assert game.status == "finished"
    assert game.player.coins == 3
    assert game.player.health == 3  # trap -1, potion +1
    assert game.player.inventory == []  # both coloured keys used


# --- US-10 observer: the game tells the graphics that something moves --------------------------------


def test_a_move_is_reported_to_the_graphics():
    graphics = RecordingGraphics()
    game = make_game(OPEN_ROOM, graphics=graphics)
    move_player(game, "right")
    assert graphics.moves == [("player", (2, 2), "right")]


def test_a_blocked_move_is_not_reported():
    graphics = RecordingGraphics()
    game = make_game("#@#", graphics=graphics)
    move_player(game, "left")
    assert graphics.moves == []


# --- US-14 damage (used by traps and monsters) -------------------------------------------------------


def test_damage_reduces_health():
    game = make_game(OPEN_ROOM)
    damage(game)
    assert (game.player.health, game.status) == (2, "running")


def test_health_zero_loses_the_game():
    game = make_game(OPEN_ROOM)
    damage(game, 3)
    assert game.status == "lost"


# --- plug-in mechanism for features -------------------------------------------------------------------


def test_bump_handler_can_make_a_tile_walkable(monkeypatch):
    monkeypatch.setitem(g.TILES, "G", g.TileType(symbol="G", image="wall", walkable=False))
    monkeypatch.setitem(g.ON_BUMP, "G", lambda game, pos: game.level.set_tile(pos, "."))
    game = make_game("#@G.#")
    move_player(game, "right")
    assert game.player.pos == Position(x=2, y=0)


def test_enter_handler_runs_after_the_step(monkeypatch):
    seen = []
    monkeypatch.setitem(g.TILES, "E", g.TileType(symbol="E", image="floor", walkable=True))
    monkeypatch.setitem(g.ON_ENTER, "E", lambda game, pos: seen.append((pos.x, game.player.pos.x)))
    game = make_game("#@E#")
    move_player(game, "right")
    assert seen == [(2, 2)]


# --- ticks and monsters (core for US-21 and later) -------------------------------------------------


def test_spawn_symbol_becomes_a_monster_on_floor(monkeypatch):
    monkeypatch.setitem(g.SPAWNS, "m", ("fireball", "left"))
    game = make_game("#@.m#")
    assert [(m.kind, m.pos.x, m.direction) for m in game.monsters] == [("fireball", 3, "left")]
    assert game.level.rows[0] == "#...#"


def test_tick_runs_every_registered_action(monkeypatch):
    calls = []
    monkeypatch.setattr(g, "ON_TICK", [lambda game: calls.append("a"), lambda game: calls.append("b")])
    g.tick(make_game("@"))
    assert calls == ["a", "b"]


def test_tick_stops_when_the_game_is_over(monkeypatch):
    calls = []
    monkeypatch.setattr(g, "ON_TICK", [lambda game: damage(game, 3), lambda game: calls.append("late")])
    g.tick(make_game("@"))
    assert calls == []


def test_is_free_checks_walls_and_other_monsters(monkeypatch):
    monkeypatch.setitem(g.SPAWNS, "m", ("fireball", "left"))
    game = make_game("#@.m#")
    assert g.is_free(game, Position(x=2, y=0))
    assert not g.is_free(game, Position(x=3, y=0))  # a monster is there
    assert not g.is_free(game, Position(x=0, y=0))  # wall
