# Dungeon Explorer

[![CI](https://github.com/Manishankar-msd/dungeon-explorer/actions/workflows/ci.yml/badge.svg)](https://github.com/Manishankar-msd/dungeon-explorer/actions/workflows/ci.yml)

A small 2D dungeon game in Python. The player walks through a map built from 32 × 32 pixel tiles,
collects coins and keys, opens doors and avoids traps and monsters.

## Run

```bash
uv sync
uv run python main.py      # A / D / W / S to move, Q to quit
```

## Checks

```bash
uv run ruff check . && uv run ruff format --check .
uv run ty check --exit-zero-on-warning
uv run pytest -q
```

Git hooks (prek) run ruff on commit and ty + pytest on push: `uv run prek install && uv run prek install -t pre-push`.

## Credits and licenses

- **Graphics:** Dungeon Crawl 32×32 tiles, released under **CC0** (public domain) by the Crawl Stone Soup
  artists. Licence and artist credits are in `tiles/LICENSE.txt` and `tiles/ART_LICENSE.txt`.
  Source: https://opengameart.org/content/dungeon-crawl-32x32-tiles
- **Game idea and prototype:** based on the Dungeon Explorer project by https://www.academis.eu/dungeon_explorer

## License

Code: MIT (see `LICENSE`). Graphics: CC0 (see `tiles/LICENSE.txt`).
