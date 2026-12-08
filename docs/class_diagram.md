# Class diagram: the in-game objects

The game rules (`game.py`, green) never import the drawing code. They only *tell* a graphics object that
something moves (observer pattern / dependency inversion). Features plug into the rules through registries.

```mermaid
classDiagram
    direction LR
    class DungeonGame {
        status: running | finished | lost | exited
        level: Level
        player: Player
        graphics: Graphics
    }
    class Level {
        name: str
        rows: list~str~
        start: Position
        tile_at(pos) TileType
        is_walkable(pos) bool
        set_tile(pos, symbol)
    }
    class TileType {
        symbol: str
        image: str
        walkable: bool
    }
    class Player {
        pos: Position
        health: int
        coins: int
        inventory: list~str~
    }
    class Position {
        x: int
        y: int
        step(direction) Position
    }
    class Graphics {
        <<interface>>
        create_move(tile, start, direction)
    }
    class GraphicsEngine {
        moves: list~Move~
        create_move(tile, start, direction)
    }
    class NoGraphics {
        create_move(tile, start, direction)
    }
    class Move {
        tile: str
        speed_x, speed_y: int
        progress: int
    }
    class Features {
        <<registries>>
        TILES: symbol → TileType
        ON_ENTER: symbol → rule
        ON_BUMP: symbol → rule
    }
    DungeonGame *-- Level
    DungeonGame *-- Player
    DungeonGame --> Graphics : "something moves"
    GraphicsEngine ..|> Graphics : main.py (OpenCV)
    NoGraphics ..|> Graphics : tests
    GraphicsEngine *-- "0..*" Move
    Level ..> Features : looks up symbols
    Player --> Position
    Level --> Position : start
    style DungeonGame fill:#e0f5e0,stroke:#2a2
    style Level fill:#e0f5e0,stroke:#2a2
    style Player fill:#e0f5e0,stroke:#2a2
    style Position fill:#e0f5e0,stroke:#2a2
    style TileType fill:#e0f5e0,stroke:#2a2
```

**Key ideas**

- The map is text: each character is one tile (`#` wall, `.` floor, `x` stairs, `@` start).
- Each feature module in `features/` registers its tiles (`register_tile`) and rules (`@on_enter`, `@on_bump`).
- Things that move (player, later monsters) are **not** in the map; they have their own `Position`.
- Animations (`Move`) belong to the graphics engine, not to the game rules.
