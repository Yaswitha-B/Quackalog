import random
from dataclasses import dataclass

from quackalog.duck.config import (ANIMATION_ROWS, ANIMATION_SLOWDOWN, HOP_HEIGHTS, MAX_ACTION_TICKS, MIN_ACTION_TICKS,
                                   WALK_STEP)


@dataclass
class Duck:
    x: int
    y: int
    direction: int = 1
    action: str = "idle"
    ticks_left: int = 0
    tick_count: int = 0
    paused: bool = False
    sitting: bool = False


def clamp(value, low, high):
    return min(max(value, low), high)


def pick_action(duck):
    duck.action = random.choice(list(ANIMATION_ROWS))
    duck.direction = random.choice([1, -1])
    duck.ticks_left = random.randint(MIN_ACTION_TICKS, MAX_ACTION_TICKS)


def walk(duck, max_x):
    duck.x = clamp(duck.x + duck.direction * WALK_STEP, 0, max_x)
    if duck.x in (0, max_x):
        duck.direction = -duck.direction


def step(duck, max_x):
    duck.tick_count += 1
    if duck.paused:
        duck.action = "idle"
        return
    if duck.ticks_left == 0:
        pick_action(duck)
    duck.ticks_left -= 1
    if duck.action == "walk":
        walk(duck, max_x)


def hop_height(duck):
    return HOP_HEIGHTS[duck.tick_count % len(HOP_HEIGHTS)]


def frame_index(duck, frame_count):
    return duck.tick_count // ANIMATION_SLOWDOWN[duck.action] % frame_count
