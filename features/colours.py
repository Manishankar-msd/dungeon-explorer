"""US-18 keys and doors in different colours: a key only opens a door of its own colour."""

from game import DungeonGame, Position, on_bump, on_enter, register_tile

# colour -> (key symbol, door symbol)
COLOURS = {"blue": ("b", "B"), "red": ("r", "R")}

for _colour, (_key, _door) in COLOURS.items():
    register_tile(_key, f"{_colour}_key", walkable=True)
    register_tile(_door, f"{_colour}_door", walkable=False)


def _make_handlers(colour: str, key_symbol: str, door_symbol: str) -> None:
    item = f"{colour}_key"

    @on_enter(key_symbol)
    def pick_up(game: DungeonGame, pos: Position) -> None:
        game.level.set_tile(pos, ".")
        game.player.inventory.append(item)

    @on_bump(door_symbol)
    def open_door(game: DungeonGame, pos: Position) -> None:
        if item in game.player.inventory:
            game.player.inventory.remove(item)  # exactly one key of this colour
            game.level.set_tile(pos, "d")


for _colour, (_key, _door) in COLOURS.items():
    _make_handlers(_colour, _key, _door)
