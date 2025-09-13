#!/usr/bin/env python
"""
ascii_gif_server.py (Windows-friendly)

Usage:
    python ascii.py your.gif

Dependencies:
    pip install flask pillow
    Install ffmpeg and add to PATH (https://www.gyan.dev/ffmpeg/builds/)
"""

import os, sys, time, glob, subprocess
from flask import Flask, Response
from PIL import Image

# ==== CONFIG ====
FPS = 10
DELAY = 1.0 / FPS
WIDTH, HEIGHT = 80, 40
CHARS = "@%#*+=-:. "  # ASCII gradient

# ==== CLI ====
if len(sys.argv) < 2:
    print("Usage: python ascii.py your.gif")
    sys.exit(1)

gif_file = sys.argv[1]
if not os.path.exists(gif_file):
    print(f"File not found: {gif_file}")
    sys.exit(1)

# ==== FOLDERS ====
os.makedirs("frames", exist_ok=True)

# ==== STEP 1: Extract GIF frames ====
print("Extracting frames with ffmpeg...")
subprocess.run([
    "ffmpeg", "-y", "-i", gif_file, "frames/frame_%03d.png"
], check=True)

# ==== STEP 2: Convert frames to ASCII using Pillow ====
print("Converting frames to ASCII with Pillow...")
frames = []
for f in sorted(glob.glob("frames/*.png")):
    img = Image.open(f).convert("L")  # grayscale
    img = img.resize((WIDTH, HEIGHT))
    ascii_frame = ""
    for y in range(HEIGHT):
        for x in range(WIDTH):
            pixel = img.getpixel((x, y))
            ascii_frame += CHARS[pixel * len(CHARS) // 256]
        ascii_frame += "\n"
    frames.append(ascii_frame)

print(f"Loaded {len(frames)} ASCII frames")

# ==== STEP 3: Flask streaming server ====
app = Flask(__name__)

@app.route("/gif")
def gif_ascii():
    def generate():
        i = 0
        while True:
            yield "\x1b[H" + frames[i] + "\n"
            i = (i + 1) % len(frames)
            time.sleep(DELAY)
    headers = {
        "Content-Type": "text/plain; charset=utf-8",
        "Cache-Control": "no-cache",
        "Connection": "keep-alive"
    }
    return Response(generate(), headers=headers)

@app.route("/")
def home():
    return "ASCII GIF Server: try /gif with curl (e.g., curl -s http://localhost:5000/gif)"

if __name__ == "__main__":
    print("Starting server on http://localhost:5000/gif ...")
    app.run(host="0.0.0.0", port=5000)
