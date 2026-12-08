"""Tiles: decoration (US-08), traps (US-15) and teleporters (US-20)."""

from game import DungeonGame, Position, damage, on_enter, register_tile

# US-08: decoration that blocks like a wall
register_tile("F", "fountain", walkable=False)
register_tile("S", "statue", walkable=False)

# US-15: a trap hurts every time it is stepped on
register_tile("T", "trap", walkable=True)

# US-20: teleporters come in pairs
register_tile("t", "teleporter", walkable=True)


@on_enter("T")
def spring_trap(game: DungeonGame, pos: Position) -> None:
    damage(game)


@on_enter("t")
def teleport(game: DungeonGame, pos: Position) -> None:
    """Move to the other teleporter. Only the tile stepped onto triggers, so no bouncing."""
    others = [p for p in game.level.find("t") if p != pos]
    if len(others) == 1:
        game.player.pos = others[0]
