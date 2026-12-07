"""
The Dungeon Explorer game logic: the data model and the rules.

No drawing code lives here (that is main.py), so everything in this file can be tested
without opening a window.
"""

from collections.abc import Callable
from typing import Literal

from pydantic import BaseModel, model_validator

# direction name -> change in (x, y); y grows downwards on screen
DIRECTIONS: dict[str, tuple[int, int]] = {
    "left": (-1, 0),
    "right": (1, 0),
    "up": (0, -1),
    "down": (0, 1),
}


class Position(BaseModel):
    """A place on the map, counted in tiles (not pixels)."""

    x: int
    y: int

    def step(self, direction: str) -> "Position":
        """The neighbouring position in the given direction."""
        dx, dy = DIRECTIONS[direction]
        return Position(x=self.x + dx, y=self.y + dy)


class TileType(BaseModel):
    """What one map symbol means: which picture to draw and whether you can walk on it."""

    symbol: str
    image: str
    walkable: bool


# The registry of all tile types. A new kind of tile = one new line here.
TILES: dict[str, TileType] = {
    tile.symbol: tile
    for tile in [
        TileType(symbol=".", image="floor", walkable=True),
        TileType(symbol="#", image="wall", walkable=False),
        TileType(symbol="x", image="stairs_down", walkable=True),
    ]
}


class Level(BaseModel):
    """One dungeon map: a grid of rows, one character per tile."""

    name: str
    rows: list[str]
    start: Position

    @model_validator(mode="after")
    def check_map(self) -> "Level":
        widths = {len(row) for row in self.rows}
        if len(widths) != 1:
            raise ValueError(f"all rows of {self.name!r} must have the same length, got {sorted(widths)}")
        unknown = {symbol for row in self.rows for symbol in row} - TILES.keys()
        if unknown:
            raise ValueError(f"unknown map symbols in {self.name!r}: {sorted(unknown)}")
        if not self.is_walkable(self.start):
            raise ValueError(f"start position of {self.name!r} is not a walkable tile")
        return self

    @property
    def width(self) -> int:
        return len(self.rows[0])

    @property
    def height(self) -> int:
        return len(self.rows)

    def inside(self, pos: Position) -> bool:
        return 0 <= pos.x < self.width and 0 <= pos.y < self.height

    def tile_at(self, pos: Position) -> TileType:
        return TILES[self.rows[pos.y][pos.x]]

    def is_walkable(self, pos: Position) -> bool:
        return self.inside(pos) and self.tile_at(pos).walkable


class Player(BaseModel):
    """The hero. Health, coins and inventory are added with their user stories."""

    pos: Position


class Move(BaseModel):
    """An animation of a tile sliding from one place to the next (used by main.py)."""

    tile: str
    from_x: int
    from_y: int
    speed_x: int
    speed_y: int
    progress: int = 0
    complete: bool = False
    finished: Callable | None = None


class DungeonGame(BaseModel):
    """Everything the game needs to know at one moment."""

    status: Literal["running", "finished", "exited"] = "running"
    level: Level
    player: Player
    moves: list[Move] = []


LEVEL_1 = [
    "##########",
    "#........#",
    "#.####...#",
    "#....#...#",
    "#.##.#.###",
    "#..#.#...#",
    "##.#.###.#",
    "#..#.....#",
    "#.##.###x#",
    "##########",
]


def move_player(game: DungeonGame, direction: str) -> None:
    """Things that happen when the player tries to walk one tile."""
    target = game.player.pos.step(direction)
    if not game.level.is_walkable(target):
        return  # US-07: walls (and the map edge) stop the player
    game.player.pos = target
    if game.level.tile_at(target).symbol == "x":
        game.status = "finished"  # US-09: the stairs end the game


def start_game() -> DungeonGame:
    level = Level(name="Level 1", rows=LEVEL_1, start=Position(x=1, y=1))
    return DungeonGame(level=level, player=Player(pos=level.start))
