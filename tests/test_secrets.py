"""Tests for US-11 (hidden door opens at a location) and US-12 (switch opens gates)."""

from game import Position, make_game, move_player


class RecordingGraphics:
    def __init__(self):
        self.moves = []

    def create_move(self, tile, start, direction):
        self.moves.append((tile, (start.x, start.y), direction))


def walls(graphics):
    return [m for m in graphics.moves if m[0] == "wall"]


def gates(graphics):
    return [m for m in graphics.moves if m[0] == "gate"]


def test_hidden_wall_blocks_before_trigger():
    game = make_game("#####\n#@H.#\n#####")
    move_player(game, "right")
    assert game.player.pos == Position(x=1, y=1)
    assert game.level.rows[1][2] == "H"


def test_trigger_opens_all_hidden_walls_with_animation():
    graphics = RecordingGraphics()
    game = make_game("#######\n#@^H.H#\n#######", graphics)
    move_player(game, "right")
    assert game.level.find("H") == []
    assert game.level.rows[1] == "#.....#"
    assert sorted(walls(graphics)) == [("wall", (3, 1), "left"), ("wall", (5, 1), "left")]


def test_hidden_wall_slides_towards_floor_or_down():
    graphics = RecordingGraphics()
    game = make_game("#####\n#@^H#\n#####", graphics)
    move_player(game, "right")
    # the trigger became floor first, so the wall slides left onto it
    assert walls(graphics) == [("wall", (3, 1), "left")]
    graphics = RecordingGraphics()
    game = make_game("###\n#@#\n#^#\n#H#\n###", graphics)
    move_player(game, "down")
    assert walls(graphics) == [("wall", (1, 3), "up")]
    game = make_game("#@^#\n####\n#H##", graphics)
    graphics.moves.clear()
    move_player(game, "right")
    assert walls(graphics) == [("wall", (1, 2), "down")]


def test_trigger_fires_once():
    graphics = RecordingGraphics()
    game = make_game("#####\n#@^H#\n#####", graphics)
    move_player(game, "right")
    assert game.level.rows[1][2] == "."
    count = len(graphics.moves)
    move_player(game, "left")
    move_player(game, "right")
    assert len(walls(graphics)) == 1
    assert len(graphics.moves) == count + 2  # only the two player moves


def test_gate_blocks_before_switch():
    game = make_game("#####\n#@G.#\n#####")
    move_player(game, "right")
    assert game.player.pos == Position(x=1, y=1)
    assert game.level.rows[1][2] == "G"


def test_switch_opens_all_gates_with_animation():
    graphics = RecordingGraphics()
    game = make_game("#######\n#@/G.G#\n#######", graphics)
    move_player(game, "right")
    assert game.level.find("G") == []
    assert game.level.rows[1] == "#.\\...#"
    assert sorted(gates(graphics)) == [("gate", (3, 1), "left"), ("gate", (5, 1), "left")]
    move_player(game, "right")
    move_player(game, "right")
    assert game.player.pos == Position(x=4, y=1)


def test_switch_fires_once():
    graphics = RecordingGraphics()
    game = make_game("#####\n#@/G#\n#####", graphics)
    move_player(game, "right")
    assert game.level.rows[1][2] == "\\"
    move_player(game, "left")
    move_player(game, "right")
    assert len(gates(graphics)) == 1
    assert game.level.rows[1][2] == "\\"
