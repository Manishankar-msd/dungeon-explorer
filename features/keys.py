"""US-16 keys are collected into an inventory, US-17 a key opens a closed door."""

from game import DungeonGame, Position, on_bump, on_enter, register_tile

register_tile("k", "key", walkable=True)
register_tile("D", "closed_door", walkable=False)
register_tile("d", "open_door", walkable=True)


@on_enter("k")
def pick_up_key(game: DungeonGame, pos: Position) -> None:
    game.level.set_tile(pos, ".")
    game.player.inventory.append("key")


@on_bump("D")
def open_door(game: DungeonGame, pos: Position) -> None:
    if "key" in game.player.inventory:
        game.player.inventory.remove("key")  # removes exactly one key
        game.level.set_tile(pos, "d")
