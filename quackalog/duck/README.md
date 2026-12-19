# duck

The desktop duck: a small pet that walks and idles around your Windows screen.

## Plan
- Window: tkinter, frameless (`overrideredirect`), always on top (`-topmost`), see-through background (`-transparentcolor`).
- Sprite: Ducky 3 by CazBee (CC0), recoloured as a yellow rubber duck in a Santa hat and red scarf (`winter_duck.png`; `yellow_duck.png` has a bow tie instead), cut into frames with Pillow and scaled up with nearest-neighbour so the pixels stay sharp.
- Moves: idle, walk left, walk right. Turns around at the screen edge.
- Sprite sheet goes in `assets/`.

## Controls
- **How do I talk to the duck?** Click it. It listens until you click it again or press Done.
- **How do I type instead?** Double-click it. Ctrl+Enter sends, so Enter still adds lines to pasted code.
- **The duck is in my way.** Drag it anywhere and it sits there. Right-click: Go to top, or Nap 30 min to hide it.
- **How do I send it back to walking?** Right-click, then Roam.
- **How do I know it wants my attention?** It quacks and shows a bubble. The bubble stays until you press OK or click the duck.
- **Can I copy what it said?** Press Copy on the bubble.
- **Can I call it by name?** Not yet. That needs the mic on all the time.
- **How do I quit?** Right-click, then Quit.

## Look
- Dark grey rounded bubble with a thin border and a tail pointing at the duck; above the duck, or below it near the top of the screen.
- The duck's name and the main button use the duck's yellow; everything else stays grey.
- The window is DPI-aware so text stays crisp at 125% display scaling.

## Files
- `config.py`: every setting in one place. Swap or resize the duck here.
- `sprites.py`: cuts the sprite sheet into frames.
- `motion.py`: decides where the duck goes and what it does.
- `window.py`: the see-through window.
- `card.py`: the bubble shape, sized to its content and pointed at the duck.
- `dialogue.py`: what's in the bubble: message, listening, thinking, typing.
- `pointer.py`: tells click, double-click and drag apart.
- `menu.py`: the right-click menu.
- `voice.py`: mic to text, offline with Whisper (`base.en`, downloads about 145 MB on first use).
- `sound.py`: the quack.
- `reply.py`: placeholder answer until Bedrock.
- `main.py`: ties them together.

## Run
Run with Windows Python, not WSL2. `-transparentcolor` only works on Windows.

```
pip install -r requirements.txt
duck init
duck run
```

`duck run` is the only way to start the duck, so the one-duck-per-repo lock always applies.

Right-click the duck, then Quit.
