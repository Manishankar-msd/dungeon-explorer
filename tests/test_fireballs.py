"""Tests for US-21: fireballs."""

from game import make_game, tick


def fireballs(game):
    return [(m.pos.x, m.pos.y, m.direction) for m in game.monsters if m.kind == "fireball"]


def test_fireball_moves_one_tile_per_tick():
    game = make_game("#######\n#>....#\n#....@#\n#######")
    assert fireballs(game) == [(1, 1, "right")]
    tick(game)
    assert fireballs(game) == [(2, 1, "right")]
    tick(game)
    assert fireballs(game) == [(3, 1, "right")]


def test_fireball_bounces_at_a_wall_and_stays():
    game = make_game("####\n#.>#\n#@.#\n####")
    tick(game)  # wall ahead: turn around, no move
    assert fireballs(game) == [(2, 1, "left")]
    tick(game)
    assert fireballs(game) == [(1, 1, "left")]


def test_fireball_flies_over_a_coin_without_taking_it():
    game = make_game("#####\n#>$.#\n#@..#\n#####")
    tick(game)
    assert fireballs(game) == [(2, 1, "right")]
    assert game.level.tile_at(game.monsters[0].pos).symbol == "$"
    assert game.player.coins == 0


def test_two_fireballs_do_not_overlap():
    game = make_game("#####\n#>.>#\n#@..#\n#####")
    for _ in range(6):
        tick(game)
        positions = [(x, y) for x, y, _ in fireballs(game)]
        assert len(set(positions)) == 2


def test_fireball_treats_the_other_as_an_obstacle():
    game = make_game("#####\n#>>.#\n#@..#\n#####")
    tick(game)
    by_x = sorted(fireballs(game))
    # the front one moved, the rear one was blocked and turned around
    assert by_x == [(1, 1, "left"), (3, 1, "right")]


def test_vertical_fireball():
    game = make_game("####\n#v.#\n#..#\n#.@#\n####")
    tick(game)
    assert fireballs(game) == [(1, 2, "down")]
    tick(game)
    assert fireballs(game) == [(1, 3, "down")]
    tick(game)  # wall below: turn
    assert fireballs(game) == [(1, 3, "up")]


def test_moving_into_the_player_costs_one_health():
    game = make_game("#####\n#>@.#\n#...#\n#####")
    tick(game)
    assert game.player.health == 2
    assert game.status == "running"


def test_three_hits_lose_the_game():
    game = make_game("#####\n#>@.#\n#...#\n#####")
    for _ in range(30):
        tick(game)
        if game.status == "lost":
            break
    assert game.player.health == 0
    assert game.status == "lost"
