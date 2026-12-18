from pathlib import Path

# Swap the duck by editing only this file.
SHEET_PATH = Path(__file__).parent / "assets" / "ducky_3_spritesheet.png"
FRAME_SIZE = 32
SCALE = 3
ANIMATION_ROWS = {"idle": (0, 2), "walk": (1, 6)}
ANIMATION_SLOWDOWN = {"idle": 4, "walk": 1}

TICK_MS = 100
WALK_STEP = 4
MIN_ACTION_TICKS = 20
MAX_ACTION_TICKS = 60
TASKBAR_HEIGHT = 48
KEY_COLOUR = "#ff00ff"

DIALOGUE_WIDTH = 340
DIALOGUE_HEIGHT = 240
DIALOGUE_BG = "#fff8dc"
TEXT_FONT = ("Segoe UI", 10)
CODE_FONT = ("Consolas", 10)

DUCK_SIZE = FRAME_SIZE * SCALE
