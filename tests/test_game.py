"""Tests for the game logic: data model (step 3) and the first features (step 4)."""

import pytest
from pydantic import ValidationError

from game import DIRECTIONS, TILES, Level, Position, move_player, start_game


def game_at(x: int, y: int):
    game = start_game()
    game.player.pos = Position(x=x, y=y)
    return game


# --- step 3: data model ---------------------------------------------------------


def test_start_game_has_10_by_10_map():
    game = start_game()
    assert (game.level.width, game.level.height) == (10, 10)
    assert game.status == "running"
    assert game.player.pos == game.level.start


def test_every_tile_type_has_a_picture_name():
    for tile in TILES.values():
        assert tile.image


def test_rows_of_different_length_are_rejected():
    with pytest.raises(ValidationError, match="same length"):
        Level(name="bad", rows=["###", "##"], start=Position(x=0, y=0))


def test_unknown_symbol_is_rejected():
    with pytest.raises(ValidationError, match="unknown map symbols"):
        Level(name="bad", rows=["#?#"], start=Position(x=0, y=0))


def test_start_on_a_wall_is_rejected():
    with pytest.raises(ValidationError, match="not a walkable"):
        Level(name="bad", rows=["###", "#.#", "###"], start=Position(x=0, y=0))


# --- step 4: US-04 four directions ------------------------------------------------


@pytest.mark.parametrize(
    ("direction", "expected"),
    [("left", (1, 3)), ("right", (3, 3)), ("up", (2, 2)), ("down", (2, 4))],
)
def test_player_moves_in_all_four_directions(direction, expected):
    game = start_game()
    game.level = Level(
        name="open", rows=["#####", "#...#", "#...#", "#...#", "#...#", "#####"], start=Position(x=2, y=3)
    )
    game.player.pos = Position(x=2, y=3)
    move_player(game, direction)
    assert (game.player.pos.x, game.player.pos.y) == expected


# --- step 4: US-06 floor, US-07 walls -----------------------------------------------


def test_level_1_has_a_wall_border():
    rows = start_game().level.rows
    assert set(rows[0]) == set(rows[-1]) == {"#"}
    assert all(row[0] == "#" and row[-1] == "#" for row in rows)


def test_wall_stops_the_player():
    game = game_at(1, 1)  # wall above and to the left
    move_player(game, "up")
    move_player(game, "left")
    assert game.player.pos == Position(x=1, y=1)


def test_floor_lets_the_player_walk():
    game = game_at(1, 1)
    move_player(game, "right")
    assert game.player.pos == Position(x=2, y=1)


def test_map_edge_is_never_crossed_even_without_walls():
    game = start_game()
    game.level = Level(name="no walls", rows=[".."], start=Position(x=0, y=0))
    game.player.pos = Position(x=0, y=0)
    for direction in DIRECTIONS:
        move_player(game, direction)
        assert game.level.inside(game.player.pos)


# --- step 4: US-09 stairs ---------------------------------------------------------------


def test_stepping_on_stairs_finishes_the_game():
    game = game_at(8, 7)  # stairs are just below
    move_player(game, "down")
    assert game.status == "finished"


def test_stairs_can_be_reached_from_the_start():
    """Level 1 must be solvable: search all walkable tiles from the start."""
    level = start_game().level
    seen, todo = {(level.start.x, level.start.y)}, [level.start]
    while todo:
        pos = todo.pop()
        for direction in DIRECTIONS:
            nxt = pos.step(direction)
            if level.is_walkable(nxt) and (nxt.x, nxt.y) not in seen:
                seen.add((nxt.x, nxt.y))
                todo.append(nxt)
    assert any(level.rows[y][x] == "x" for x, y in seen)
