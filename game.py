"""
The Dungeon Explorer game logic: the data model and the rules.

No drawing code lives here. The game only *tells* a graphics object that something moves
(observer pattern / dependency inversion), so everything in this file is tested without a window.

Features (coins, keys, traps …) live in their own modules in `features/`. Each one registers
its tile types and what happens when the player enters or bumps into a tile.
"""

import importlib
import pkgutil
from collections.abc import Callable
from typing import Any, Literal, Protocol

from pydantic import BaseModel, ConfigDict, Field, model_validator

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


# --- registries: features plug in here -------------------------------------------------

TILES: dict[str, TileType] = {}
# called after the player stepped onto a tile with this symbol
ON_ENTER: dict[str, Callable[["DungeonGame", Position], None]] = {}
# called when the player walks into a tile that is not walkable (e.g. a door)
ON_BUMP: dict[str, Callable[["DungeonGame", Position], None]] = {}


def register_tile(symbol: str, image: str, walkable: bool) -> None:
    TILES[symbol] = TileType(symbol=symbol, image=image, walkable=walkable)


def on_enter(symbol: str):
    """Decorator: run this function when the player steps onto `symbol`."""

    def decorator(func):
        ON_ENTER[symbol] = func
        return func

    return decorator


def on_bump(symbol: str):
    """Decorator: run this function when the player walks into a non-walkable `symbol`."""

    def decorator(func):
        ON_BUMP[symbol] = func
        return func

    return decorator


# things that act on their own, once per tick (monsters, timers …)
ON_TICK: list[Callable[["DungeonGame"], None]] = []
# map symbol -> (monster kind, start direction); the symbol is replaced by floor when the game starts
SPAWNS: dict[str, tuple[str, str]] = {}


def every_tick(func):
    """Decorator: run this function once per game tick."""
    ON_TICK.append(func)
    return func


def register_monster(symbol: str, kind: str, direction: str = "right") -> None:
    """A map symbol that places a monster. `kind` is also the name of its picture."""
    SPAWNS[symbol] = (kind, direction)


register_tile(".", "floor", walkable=True)
register_tile("#", "wall", walkable=False)
register_tile("x", "stairs_down", walkable=True)


def load_features() -> None:
    """Import every module in features/, so that each one registers itself."""
    import features

    for module in pkgutil.iter_modules(features.__path__):
        importlib.import_module(f"features.{module.name}")


# --- the data model ------------------------------------------------------------------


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

    def set_tile(self, pos: Position, symbol: str) -> None:
        """Change one tile, e.g. a collected coin becomes floor, a door opens."""
        row = self.rows[pos.y]
        self.rows[pos.y] = row[: pos.x] + symbol + row[pos.x + 1 :]

    def find(self, symbol: str) -> list[Position]:
        """All positions of a symbol, row by row."""
        return [
            Position(x=x, y=y) for y, row in enumerate(self.rows) for x, s in enumerate(row) if s == symbol
        ]


class Player(BaseModel):
    """The hero."""

    pos: Position
    health: int = 3
    coins: int = 0
    inventory: list[str] = []


class Monster(BaseModel):
    """Something that moves by itself: a fireball, a skeleton …"""

    kind: str
    pos: Position
    direction: str = "right"


class Graphics(Protocol):
    """What the game needs from any graphics engine: be told that something moves."""

    def create_move(self, tile: str, start: Position, direction: str) -> None: ...


class NoGraphics:
    """A graphics engine that ignores everything (default; used in tests)."""

    def create_move(self, tile: str, start: Position, direction: str) -> None:
        pass


class DungeonGame(BaseModel):
    """Everything the game needs to know at one moment."""

    model_config = ConfigDict(arbitrary_types_allowed=True)

    status: Literal["running", "finished", "lost", "exited"] = "running"
    level: Level
    player: Player
    monsters: list[Monster] = []
    # not part of the game state: excluded when saving
    graphics: Any = Field(default_factory=NoGraphics, exclude=True)


# --- the rules ------------------------------------------------------------------------


def damage(game: DungeonGame, amount: int = 1) -> None:
    """US-14: lose health; at zero or less the game is lost."""
    game.player.health -= amount
    if game.player.health <= 0:
        game.status = "lost"


def monster_at(game: DungeonGame, pos: Position) -> Monster | None:
    return next((m for m in game.monsters if m.pos == pos), None)


def is_free(game: DungeonGame, pos: Position) -> bool:
    """A monster may move here: a walkable tile with no other monster on it."""
    return game.level.is_walkable(pos) and monster_at(game, pos) is None


def tick(game: DungeonGame) -> None:
    """One step of time: everything registered with @every_tick acts once."""
    for action in ON_TICK:
        if game.status != "running":
            return
        action(game)


@on_enter("x")
def reach_stairs(game: DungeonGame, pos: Position) -> None:
    game.status = "finished"  # US-09: the stairs end the game


def move_player(game: DungeonGame, direction: str) -> None:
    """Things that happen when the player tries to walk one tile."""
    level = game.level
    target = game.player.pos.step(direction)
    if not level.inside(target):
        return
    if not level.tile_at(target).walkable:
        bump = ON_BUMP.get(level.tile_at(target).symbol)
        if bump:
            bump(game, target)  # e.g. a door may open
        if not level.tile_at(target).walkable:
            return  # US-07: walls stop the player
    start = game.player.pos
    game.player.pos = target
    game.graphics.create_move("player", start, direction)  # US-10: the graphics animate it
    enter = ON_ENTER.get(level.tile_at(target).symbol)
    if enter:
        enter(game, target)


# --- creating games -------------------------------------------------------------------


def make_game(ascii_map: str, graphics: Graphics | None = None) -> DungeonGame:
    """A game from an ASCII map; '@' marks the player's start (on floor). Handy for tests."""
    load_features()
    rows = [line.strip() for line in ascii_map.strip().splitlines()]
    (start,) = [Position(x=x, y=y) for y, row in enumerate(rows) for x, s in enumerate(row) if s == "@"]
    rows = [row.replace("@", ".") for row in rows]
    monsters = []
    for y, row in enumerate(rows):
        for x, symbol in enumerate(row):
            if symbol in SPAWNS:
                kind, direction = SPAWNS[symbol]
                monsters.append(Monster(kind=kind, pos=Position(x=x, y=y), direction=direction))
    for symbol in SPAWNS:
        rows = [row.replace(symbol, ".") for row in rows]
    level = Level(name="test", rows=rows, start=start)
    return DungeonGame(
        level=level, player=Player(pos=start), monsters=monsters, graphics=graphics or NoGraphics()
    )


def start_game(graphics: Graphics | None = None) -> DungeonGame:
    from levels import LEVEL_1

    return make_game(LEVEL_1, graphics)
