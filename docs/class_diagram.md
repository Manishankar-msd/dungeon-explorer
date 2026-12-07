# Class diagram: the in-game objects

Solid boxes exist in `game.py` today. Classes marked `<<planned>>` arrive with their user stories.

```mermaid
classDiagram
    direction LR
    class DungeonGame {
        status: running | finished | exited
        level: Level
        player: Player
        moves: list~Move~
    }
    class Level {
        name: str
        rows: list~str~
        start: Position
        tile_at(pos) TileType
        is_walkable(pos) bool
    }
    class TileType {
        symbol: str
        image: str
        walkable: bool
    }
    class Player {
        pos: Position
    }
    class Position {
        x: int
        y: int
        step(direction) Position
    }
    class Move {
        tile: str
        progress: int
        complete: bool
    }
    class Monster {
        <<planned>>
        kind: fireball | skeleton
        pos: Position
        direction: str
    }
    class Inventory {
        <<planned>>
        health: int
        coins: int
        keys: list~str~
    }
    DungeonGame *-- Level : plays on
    DungeonGame *-- Player : controls
    DungeonGame *-- "0..*" Move : animates
    DungeonGame *-- "0..*" Monster : planned
    Level ..> TileType : symbol looked up in TILES
    Level --> Position : start
    Player --> Position : stands at
    Player ..> Inventory : planned
    Monster --> Position
```

**Key ideas**

- The map is text: each character is one tile (`#` wall, `.` floor, `x` stairs).
- `TILES` maps each character to a `TileType` (picture + walkable). A new tile kind is one new line.
- Things that move (player, later monsters) are **not** in the map; they have their own `Position`.
- The rules (`move_player`) only use these classes, never OpenCV, so they are tested without a window.
