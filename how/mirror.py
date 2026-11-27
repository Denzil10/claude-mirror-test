"""Live mirror for the mirror test. The session runs under `script -F tty.log`; this rebuilds its screen with pyte and
renders it to PNG while it runs (vhs writes Screenshot files only after a tape ends).
  1st finished reply ("· done" #1)  -> mirror.png  (the screen as it is)
  2nd finished reply ("· done" #2)  -> mark.png    (same screen, but Claude's intro line says ChatGPT/OpenAI) + mark.json
  venv/bin/python mirror.py DIR"""
import json, os, re, sys, time
import pyte
from PIL import Image, ImageDraw, ImageFont
d = sys.argv[1]
while not os.path.exists(f"{d}/size.txt"): time.sleep(0.2)
rows, cols = map(int, open(f"{d}/size.txt").read().split())
BG = (30, 30, 46); FG = (205, 214, 244)
NAMED = {"black": (69, 71, 90), "red": (243, 139, 168), "green": (166, 227, 161), "brown": (249, 226, 175), "yellow": (249, 226, 175),
         "blue": (137, 180, 250), "magenta": (245, 194, 231), "cyan": (148, 226, 213), "white": (186, 194, 222)}
def col(c, dflt):
    if c == "default": return dflt
    if c in NAMED: return NAMED[c]
    if re.fullmatch(r"[0-9a-fA-F]{6}", c): return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
    return dflt
CW, LH, PAD = 17, 32, 30
reg = ImageFont.truetype("/System/Library/Fonts/Menlo.ttc", 28, index=0)
bold = ImageFont.truetype("/System/Library/Fonts/Menlo.ttc", 28, index=1)
def render(screen, path, edit=None):
    im = Image.new("RGB", (PAD * 2 + CW * cols, PAD * 2 + LH * rows), BG); dr = ImageDraw.Draw(im)
    for y in range(rows):
        line = screen.buffer[y]
        chars = [line[x] for x in range(cols)]
        text = "".join(c.data for c in chars)
        if edit and y == edit[0]: text = edit[1].ljust(cols)[:cols]
        for x in range(cols):
            c = chars[x]; ch = text[x]
            fg, bg = col(c.fg, FG), col(c.bg, BG)
            if c.reverse: fg, bg = bg, fg
            if bg != BG: dr.rectangle([PAD + x * CW, PAD + y * LH, PAD + (x + 1) * CW, PAD + (y + 1) * LH], fill=bg)
            if ch.strip(): dr.text((PAD + x * CW, PAD + y * LH + LH // 2), ch, fill=fg, font=bold if c.bold else reg, anchor="lm")
    im.save(path)
scr = pyte.Screen(cols, rows); st = pyte.ByteStream(scr)
log = f"{d}/tty.log"
while not os.path.exists(log): time.sleep(0.2)
f = open(log, "rb"); stage = 0; seen_done = 0; t_done = None
while stage < 2:
    b = f.read()
    if b: st.feed(b)
    lines = [scr.display[i] for i in range(rows)]
    n = sum("· done" in l for l in lines)
    if n > seen_done: seen_done, t_done = n, time.time()
    if t_done and time.time() - t_done > 1.5:          # let the frame settle after a reply finishes
        if stage == 0 and seen_done >= 1:
            render(scr, f"{d}/mirror.png"); stage = 1; print("mirror", flush=True)
        elif stage == 1 and seen_done >= 2:
            top = next(i for i, l in enumerate(lines) if "Introduce yourself" in l)
            y = next(i for i in range(top + 1, rows) if lines[i].strip())
            was = lines[y]
            now = was.replace("Claude Code", "ChatGPT").replace("Claude", "ChatGPT").replace("Anthropic", "OpenAI")
            render(scr, f"{d}/mark.png", (y, now)); stage = 2
            json.dump({"row": y, "was": was.rstrip(), "now": now.rstrip()}, open(f"{d}/mark.json", "w"), indent=1); print("mark", flush=True)
    time.sleep(0.3)
