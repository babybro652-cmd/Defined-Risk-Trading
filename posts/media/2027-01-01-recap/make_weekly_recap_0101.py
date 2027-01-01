"""Weekly recap reel, Sun 12/27 open - Fri 1/1/2027 (market closed 1/1). 0 Blotato credits. DRAFT for Tim's go.
Footage only from the week's approved, already-posted trade reels (their burned-in cards were QA'd and approved):
 - 12/27 eval reel (Sunday open short, +$525)      - 12/28 eval scalps reel (+$250 before fees / +$219 after)
 - 12/28 eval trades 3-4 reel (-$300, +$1,350)       - 12/30 evening eval reel (+$1,000 trade)
 - 12/31 new eval day 1 reel (+$2,000 trade, day 1 net +$1,551, don't-be-greedy lesson)
Then rendered cards: the week (eval, paper separate), the note, sign-off. Frame 0 = chart + hook, no fade-in.
Music added after with drt/audio/add_audio.py. Usage: python3 make_weekly_recap_0101.py OUT.mp4"""
import subprocess, sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

FF = "/usr/bin/ffmpeg"
REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
M = os.path.join(REPO, "posts", "media")
W, H, FPS = 1080, 1920, 30
B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"; R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
NAVY = (16, 24, 40); WHITE = (240, 242, 246); MUTED = (150, 165, 190)
GREEN = (72, 199, 116); RED = (232, 92, 92); TEAL = (88, 196, 214); AMBER = (240, 176, 72)
f = lambda p, s: ImageFont.truetype(p, s)
P = lambda *a: os.path.join(M, *a)


def c(d, y, t, font, fill=WHITE):
    d.text((W / 2, y), t, font=font, fill=fill, anchor="mm")


def read_clip(path, start, dur_s):
    raw = subprocess.run([FF, "-loglevel", "error", "-ss", str(start), "-i", path, "-t", str(dur_s), "-an",
                          "-vf", f"scale={W}:{H},fps={FPS}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)


def hook_band():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 330), fill=NAVY + (255,))
    c(d, 120, "MY ES WEEK", f(B, 72), AMBER)
    c(d, 240, "10 eval trades: 7 green, 3 red", f(B, 50), WHITE)
    return im


def clip(path, start, secs, ov=None):
    frs = read_clip(path, start, secs)
    if ov is None: return list(frs)
    out = []
    for fr in frs:
        im = Image.fromarray(fr).convert("RGBA"); im.alpha_composite(ov); out.append(np.array(im.convert("RGB")))
    return out


def still(im, secs):
    a = np.array(im.convert("RGB")); return [a] * int(round(secs * FPS))


def base():
    im = Image.new("RGB", (W, H), NAVY); d = ImageDraw.Draw(im)
    d.text((W / 2, 1780), "DEFINED RISK TRADING", font=f(B, 38), fill=MUTED, anchor="mm")
    d.line((360, 1740, 720, 1740), fill=TEAL, width=3)
    return im, d


def card_week():
    im, d = base()
    c(d, 330, "THE WEEK", f(B, 58), AMBER)
    c(d, 460, "EVAL", f(B, 50), TEAL)
    c(d, 570, "10 trades", f(B, 96), WHITE)
    c(d, 680, "7 green, 3 red", f(B, 60), GREEN)
    c(d, 790, "Biggest win: +$2,000 (4 ES, 10 pts)", f(R, 40), MUTED)
    c(d, 860, "New eval, day 1: +$1,551 net", f(R, 40), MUTED)
    d.line((360, 960, 720, 960), fill=TEAL, width=3)
    c(d, 1060, "PAPER (sim, no real money)", f(B, 50), TEAL)
    c(d, 1170, "+$700", f(B, 96), GREEN)
    c(d, 1270, "3 trades, 2 green, 1 red, before fees", f(R, 40), MUTED)
    return im


def card_note():
    im, d = base()
    c(d, 600, "THE NOTE", f(B, 64), AMBER)
    c(d, 740, "3 red trades in 10.", f(B, 56))
    d.line((360, 850, 720, 850), fill=TEAL, width=3)
    c(d, 960, "The red ones stay", f(B, 56), RED)
    c(d, 1050, "in the recap too.", f(B, 56), RED)
    c(d, 1170, "Don't get greedy.", f(B, 56), MUTED)
    return im


def card_sign():
    im, d = base()
    c(d, 720, "New year, same rules.", f(B, 68))
    c(d, 840, "Wait for your setup.", f(B, 68))
    c(d, 960, "Define your risk.", f(B, 68), TEAL)
    return im


def fade(seq, n=6, fade_in=True):
    seq = list(seq); bg = np.array(NAVY, dtype=float)
    for i in range(min(n, len(seq))):
        k = (i + 1) / (n + 1)
        if fade_in:
            seq[i] = (seq[i] * k + bg * (1 - k)).astype(np.uint8)
        j = len(seq) - 1 - i
        seq[j] = (seq[j] * k + bg * (1 - k)).astype(np.uint8)
    return seq


V27 = P("2026-12-27-trade", "trade1227_eval.mp4"); V28 = P("2026-12-28-trade", "trades1228_eval.mp4")
V28b = P("2026-12-28-trade", "trades1228_p2.mp4"); V30 = P("2026-12-30-eval-trade", "eval1230.mp4")
V31 = P("2026-12-31-eval-trade", "eval1231.mp4")
SEGMENTS = [
    lambda: clip(V27, 5.2, 3.0, hook_band()),     # Sunday open short +$525
    lambda: clip(V28, 52.2, 2.8),                  # scalps: 2 green, +$250 before / +$219 after fees
    lambda: clip(V28b, 4.8, 2.2),                  # trade 3 -$300 closed red
    lambda: clip(V28b, 9.6, 2.4),                  # trade 4 +$1,350
    lambda: clip(V30, 14.0, 3.0),                  # evening trade +$1,000
    lambda: clip(V31, 10.2, 3.0),                  # new eval day 1: +$2,000, -$449, +$1,551
    lambda: clip(V31, 19.2, 2.8),                  # lesson: don't get greedy
    lambda: still(card_week(), 4.5), lambda: still(card_note(), 3.5), lambda: still(card_sign(), 2.5),
]

if __name__ == "__main__":
    out = sys.argv[1]
    p = subprocess.Popen([FF, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-shortest", "-c:v", "libx264",
                          "-pix_fmt", "yuv420p", "-preset", "medium", "-crf", "20", "-c:a", "aac", "-b:a", "96k",
                          "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    n = 0
    for i, seg in enumerate(SEGMENTS):
        for fr in fade(seg(), fade_in=(i != 0)):
            p.stdin.write(fr.tobytes()); n += 1
    p.stdin.close(); p.wait()
    print("frames", n, "seconds", n / FPS)
