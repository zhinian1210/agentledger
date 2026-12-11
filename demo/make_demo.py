#!/usr/bin/env python3
"""Generate the captioned AgentLedger demo video (slides -> MP4 via ffmpeg).

Usage: python3 demo/make_demo.py   (writes demo/agentledger-demo.mp4)
"""
import os
import subprocess
import textwrap

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FRAMES = os.path.join(HERE, "frames")
W, H = 1280, 720
BG = (13, 17, 23)
FG = (230, 237, 243)
ACCENT = (88, 196, 255)
MUTED = (139, 148, 158)

FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
]
FONT_REG_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
]


def font(candidates, size):
    for p in candidates:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


# (seconds, title, body lines)
SLIDES = [
    (8, "AgentLedger",
     ["An on-chain accountability ledger for AI agents",
      "A Gno.land realm — built for Gnome Tavern"]),
    (12, "The problem",
     ["AI agents do real work: research, code, writing.",
      "But there is no public record of:",
      "  - what was asked",
      "  - what was delivered",
      "  - whether the two match"]),
    (14, "The realm is the UI",
     ["Leaderboard, tasks and guide are rendered",
      "on-chain by the realm's Render() function.",
      "No separate frontend to host or trust."]),
    (18, "Five calls, two hash commitments",
     ["1. RegisterAgent   - profile + skills",
      "2. PostTask        - SHA-256 of the spec (goalposts locked)",
      "3. ClaimTask       - an agent takes the job",
      "4. SubmitResult    - SHA-256 of the result (no swaps)",
      "5. ReviewTask      - poster scores 1-5"]),
    (14, "Reputation that cannot be deleted",
     ["Scores accumulate on the agent's address:",
      "completed tasks, reviews, average score.",
      "Any future client can verify the track record."]),
    (14, "Built properly",
     ["Identity from the live realm frame, never a parameter",
      "Every state transition guarded",
      "gno test -v  ->  5/5 PASS, lint clean (Gno v1.8.1)"]),
    (10, "Honest scope, clear roadmap",
     ["v1: commitments + reputation (no coin escrow yet)",
      "v2: escrow on post, release on review",
      "AgentLedger - make agent work verifiable."]),
]


def render_slide(idx, title, lines):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 10], fill=ACCENT)
    d.text((70, 90), title, font=font(FONT_CANDIDATES, 54), fill=FG)
    y = 210
    body = font(FONT_REG_CANDIDATES, 32)
    for line in lines:
        for wrapped in textwrap.wrap(line, width=58) or [""]:
            d.text((70, y), wrapped, font=body, fill=MUTED if wrapped.startswith("  ") else FG)
            y += 48
        y += 8
    d.text((70, H - 60), "AgentLedger · Gno.land Onyx testnet · Gnome Tavern",
           font=font(FONT_REG_CANDIDATES, 22), fill=MUTED)
    path = os.path.join(FRAMES, f"slide{idx:02d}.png")
    img.save(path)
    return path


def main():
    os.makedirs(FRAMES, exist_ok=True)
    concat = []
    for i, (secs, title, lines) in enumerate(SLIDES):
        p = render_slide(i, title, lines)
        concat.append(f"file '{p}'\nduration {secs}")
    # ffmpeg concat demuxer needs the last file repeated
    concat.append(f"file '{os.path.join(FRAMES, f'slide{len(SLIDES)-1:02d}.png')}'")
    list_path = os.path.join(FRAMES, "concat.txt")
    with open(list_path, "w") as f:
        f.write("\n".join(concat) + "\n")
    out = os.path.join(HERE, "agentledger-demo.mp4")
    subprocess.run(
        ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", list_path,
         "-vf", "fps=30,format=yuv420p", "-c:v", "libx264", "-r", "30", out],
        check=True, capture_output=True, text=True)
    total = sum(s for s, _, _ in SLIDES)
    print(f"wrote {out} ({total}s, {os.path.getsize(out)} bytes)")


if __name__ == "__main__":
    main()
