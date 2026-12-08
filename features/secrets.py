"""US-11 a hidden door opens at a trigger spot, US-12 a switch opens gates."""

from game import DIRECTIONS, DungeonGame, Position, on_enter, register_tile

register_tile("H", "wall", walkable=False)  # looks exactly like a wall
register_tile("^", "floor", walkable=True)  # looks like floor
register_tile("G", "gate", walkable=False)
register_tile("/", "switch", walkable=True)
register_tile("\\", "switch_used", walkable=True)


def slide_away(game: DungeonGame, pos: Position, image: str) -> None:
    """Turn the tile into floor and let its picture slide toward a walkable neighbour."""
    direction = next((d for d in DIRECTIONS if game.level.is_walkable(pos.step(d))), "down")
    game.level.set_tile(pos, ".")
    game.graphics.create_move(image, pos, direction)


@on_enter("^")
def hidden_door_trigger(game: DungeonGame, pos: Position) -> None:
    game.level.set_tile(pos, ".")  # fires only once
    for target in game.level.find("H"):
        slide_away(game, target, "wall")


@on_enter("/")
def switch_pressed(game: DungeonGame, pos: Position) -> None:
    game.level.set_tile(pos, "\\")  # used: does not fire twice
    for target in game.level.find("G"):
        slide_away(game, target, "gate")
