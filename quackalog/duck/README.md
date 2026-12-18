# duck

The desktop duck: a small pet that walks and idles around your Windows screen.

## Plan
- Window: tkinter, frameless (`overrideredirect`), always on top (`-topmost`), see-through background (`-transparentcolor`).
- Sprite: Ducky 3 by CazBee (CC0), cut into frames with Pillow and scaled up with nearest-neighbour so the pixels stay sharp.
- Moves: idle, walk left, walk right. Turns around at the screen edge.
- Sprite sheet goes in `assets/`.

## Dialogue box
- Click the duck: a small box opens next to it. The duck stops walking while it's open.
- Speech bubble: shows the duck's replies.
- Text box: type a thought or question; Ctrl+Enter sends it, so Enter can still add lines to pasted code.
- Code snippets: paste works in the text box; a Copy button copies the duck's reply.
- Built with tkinter too: a second frameless, always-on-top window that follows the duck.
- Close with Esc or by clicking the duck again.

## Files
- `config.py`: every setting in one place. Swap or resize the duck here.
- `sprites.py`: cuts the sprite sheet into frames.
- `motion.py`: decides where the duck goes and what it does.
- `window.py`: the see-through window.
- `main.py`: ties them together.

## Run
Run with Windows Python, not WSL2. `-transparentcolor` only works on Windows.

```
pip install -r requirements.txt
duck init
duck run
```

`duck run` is the only way to start the duck, so the one-duck-per-repo lock always applies.

Right-click the duck to quit.
