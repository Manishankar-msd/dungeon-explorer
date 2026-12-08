"""Collectible items: coins (US-13) and healing potions (US-19)."""

from game import DungeonGame, Position, on_enter, register_tile

MAX_HEALTH = 3  # the start value of the player

register_tile("$", "coin", walkable=True)
register_tile("p", "potion", walkable=True)


@on_enter("$")
def collect_coin(game: DungeonGame, pos: Position) -> None:
    game.level.set_tile(pos, ".")
    game.player.coins += 1


@on_enter("p")
def drink_potion(game: DungeonGame, pos: Position) -> None:
    game.level.set_tile(pos, ".")
    game.player.health = min(game.player.health + 1, MAX_HEALTH)
