from PIL import Image, ImageOps

from quackalog.duck.config import ANIMATION_ROWS, DUCK_SIZE, FRAME_SIZE, SHEET_PATH


def cut_frame(sheet, row, column):
    left = column * FRAME_SIZE
    top = row * FRAME_SIZE
    return sheet.crop((left, top, left + FRAME_SIZE, top + FRAME_SIZE))


def enlarge(frame):
    return frame.resize((DUCK_SIZE, DUCK_SIZE), Image.NEAREST)


def cut_row(sheet, row, count):
    return [enlarge(cut_frame(sheet, row, column)) for column in range(count)]


def mirror_all(frames):
    return [ImageOps.mirror(frame) for frame in frames]


def load_animations():
    sheet = Image.open(SHEET_PATH).convert("RGBA")
    animations = {}
    for action, (row, count) in ANIMATION_ROWS.items():
        facing_right = cut_row(sheet, row, count)
        animations[(action, 1)] = facing_right
        animations[(action, -1)] = mirror_all(facing_right)
    return animations
