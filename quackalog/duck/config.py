from pathlib import Path

ASSETS = Path(__file__).parent / "assets"

# Swap the duck by editing only this file.
DUCK_NAME = "Ducky"
SHEET_PATH = ASSETS / "ducky_3_spritesheet.png"
QUACK_PATH = ASSETS / "quack.wav"
FRAME_SIZE = 32
SCALE = 4
ANIMATION_ROWS = {"idle": (0, 2), "walk": (1, 6)}
ANIMATION_SLOWDOWN = {"idle": 4, "walk": 1}

TICK_MS = 100
WALK_STEP = 4
MIN_ACTION_TICKS = 20
MAX_ACTION_TICKS = 60
HOP_HEIGHTS = (0, 12, 20, 24, 20, 12)
ALERT_QUACK_TICKS = 25
KEY_COLOUR = "#ff00ff"

DOUBLE_CLICK_MS = 280
DRAG_THRESHOLD = 6
NAP_MS = 30 * 60 * 1000

CARD_WIDTH = 380
CARD_PAD = 18
CARD_RADIUS = 16
TAIL_SIZE = 14
CARD_GAP = 4

SURFACE = "#26272d"
SURFACE_RAISED = "#30313a"
INPUT_BG = "#1d1e22"
BORDER = "#3d3f48"
TEXT = "#ececef"
MUTED = "#9a9ba6"
ACCENT = "#f5c84c"
ACCENT_INK = "#26272d"

TEXT_FONT = ("Segoe UI", 10)
NAME_FONT = ("Segoe UI Semibold", 10)
HINT_FONT = ("Segoe UI", 9)
CODE_FONT = ("Consolas", 10)

SAMPLE_RATE = 16_000
CHUNK_FRAMES = 1_600
WHISPER_MODEL = "base.en"

DUCK_SIZE = FRAME_SIZE * SCALE
