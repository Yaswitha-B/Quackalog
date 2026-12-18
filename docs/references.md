# References

Every tool, library and asset we use that we did not write, with its license.

## AI coding tools
| Tool | Used for | Link |
|---|---|---|
| Claude Code (Anthropic) | Helps write code, one reviewed piece at a time | https://claude.com/claude-code |

## Libraries
| Library | Used for | License | Link |
|---|---|---|---|
| tkinter (Python standard library) | Desktop duck window | Python Software Foundation License | https://docs.python.org/3/library/tkinter.html |
| Pillow | Cuts the sprite sheet into frames and scales them | MIT-CMU | https://github.com/python-pillow/Pillow |
| Textual | Terminal UI | MIT | https://github.com/Textualize/textual |

## Assets
| Asset | Author | Used for | License | Link |
|---|---|---|---|---|
| Ducky 3 (32x32 sprite sheet: idle, walk, bounce) | CazBee | The duck | CC0 1.0 | https://caz-bee.itch.io/ducky-3 |

## Considered, not chosen
| Option | License | Why not |
|---|---|---|
| PySide6 (Qt) | LGPL-3.0 | Smoother transparency, but a large install; tkinter is enough for pixel art |
| rich-pixels (duck inside the terminal) | MIT | The duck now roams the desktop instead; https://github.com/darrenburns/rich-pixels |
| textual-image (Kitty/Sixel images) | LGPL-3.0 | Sixel needs Windows Terminal 1.22+, and VS Code's terminal is patchy |
| Ducky (48x48: idle, walk) | CC0 1.0 | Ducky 3 has more moves (bounce); https://caz-bee.itch.io/ducky |
| character spritesheet duck (OpenGameArt) | Not stated | No clear license, so we can't use it |
