"""US-21 fireballs fly back and forth over the floor and hurt the player."""

from game import DungeonGame, damage, every_tick, is_free, register_monster

register_monster(">", "fireball", "right")
register_monster("v", "fireball", "down")

OPPOSITE = {"left": "right", "right": "left", "up": "down", "down": "up"}


@every_tick
def fly_fireballs(game: DungeonGame) -> None:
    """Each fireball moves one tile; if blocked it turns around instead (and stays this tick).

    Coins, keys etc. are walkable, so a fireball flies over them without touching them.
    Damage happens only when a fireball moves onto the player's tile."""
    for fireball in [m for m in game.monsters if m.kind == "fireball"]:
        target = fireball.pos.step(fireball.direction)
        if is_free(game, target):
            fireball.pos = target
            if target == game.player.pos:
                damage(game)
                if game.status != "running":
                    return
        else:
            fireball.direction = OPPOSITE[fireball.direction]
