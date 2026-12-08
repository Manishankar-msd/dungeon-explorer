"""Create the coloured key and door pictures by tinting tiles/key.png and tiles/closed_door.png.

Run from the project folder:  uv run python tools/make_coloured_tiles.py
"""

import os

import cv2
import numpy as np

TILES = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tiles")
# colour name -> (blue, green, red) tint, OpenCV order
COLOURS = {"blue": (255, 80, 20), "red": (30, 30, 255)}
SOURCES = {"key": "key.png", "door": "closed_door.png"}


def tint(image: np.ndarray, bgr: tuple[int, int, int]) -> np.ndarray:
    """Keep the shading (brightness) of the picture, replace its colour; alpha stays as it is."""
    colour = image[:, :, :3].astype(np.float32)
    grey = colour.mean(axis=2, keepdims=True)
    brightness = np.clip(grey / max(float(grey.max()), 1.0), 0, 1) * 0.6 + 0.4
    out = image.copy()
    out[:, :, :3] = np.clip(np.array(bgr, np.float32) * brightness, 0, 255).astype(np.uint8)
    return out


def main() -> None:
    for colour, bgr in COLOURS.items():
        for kind, filename in SOURCES.items():
            image = cv2.imread(os.path.join(TILES, filename), cv2.IMREAD_UNCHANGED)
            assert image is not None, filename
            target = os.path.join(TILES, f"{colour}_{kind}.png")
            cv2.imwrite(target, tint(image, bgr))
            print("wrote", target)


if __name__ == "__main__":
    main()
