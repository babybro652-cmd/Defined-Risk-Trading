"""Weekly recap reel, Mon 12/14 - Fri 12/18/2026 (0 Blotato credits). DRAFT for Tim's go.
Footage only from the approved 12/17 EVAL trade reel (trade1217_n_music.mp4, already posted). The 12/18 paper
trade was cancelled by Tim and is excluded. Frame 0 = 12/17 trade 1 chart, no fade-in.
Facts: posts/2026-12-17-trade.md. Top band covers the burned text and the blurred indicator panel; bottom band
covers the lower panel and order buttons. Music added after with drt/audio/add_audio.py.
Usage: python3 make_weekly_recap_1218.py OUT.mp4"""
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


def dur(path):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                                capture_output=True, text=True, check=True).stdout)


def c(d, y, t, font, fill=WHITE):
    d.text((W / 2, y), t, font=font, fill=fill, anchor="mm")


def overlay(l1, l2, c1, label, pts, col, sub):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 480), fill=NAVY + (255,))
    c(d, 180, l1, f(B, 64), c1); c(d, 320, l2, f(B, 46), WHITE)
    d.rectangle((0, 1420, W, H), fill=(10, 16, 28, 255))
    d.text((70, 1520), label, font=f(B, 50), fill=TEAL, anchor="lm")
    d.text((70, 1625), pts, font=f(B, 72), fill=col, anchor="lm")
    d.text((70, 1730), sub, font=f(R, 40), fill=MUTED, anchor="lm")
    return im


def read_clip(path, start, dur_s):
    raw = subprocess.run([FF, "-loglevel", "error", "-ss", str(start), "-i", path, "-t", str(dur_s), "-an",
                          "-vf", f"scale={W}:{H},fps={FPS}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)


def clip_at(path, start, secs, ov):
    out = []
    for fr in read_clip(path, start, secs):
        im = Image.fromarray(fr).convert("RGBA"); im.alpha_composite(ov); out.append(np.array(im.convert("RGB")))
    return out


def still(im, secs):
    a = np.array(im.convert("RGB")); return [a] * int(round(secs * FPS))


def base():
    im = Image.new("RGB", (W, H), NAVY); d = ImageDraw.Draw(im)
    d.text((W / 2, 1780), "DEFINED RISK TRADING", font=f(B, 38), fill=MUTED, anchor="mm")
    d.line((360, 1740, 720, 1740), fill=TEAL, width=3)
    return im, d


SRC = P("2026-12-17-trade", "trade1217_n_music.mp4")
HOOK = ("MY ES WEEK", "3 eval trades: 2 wins, 1 loss", AMBER)
TOP = ("EVAL ACCOUNT", "London session, ES shorts", AMBER)
CLIPS = [
    (0.0, HOOK, "TRADE 1  SHORT 2 ES", "-4 pts  -$400", RED, "7,118.00, stopped at 7,122.00"),
    (40.0, TOP, "TRADE 2  SHORT 2, ADDED 2", "+$550", GREEN, "7,123.00 and 7,118.00, out 7,117.75"),
    (56.0, TOP, "TRADE 3  SHORT 4 ES", "+$425", GREEN, "Out 7,114.00 and 7,115.00"),
]


def card_net():
    im, d = base()
    c(d, 430, "EVAL WEEK", f(B, 58), AMBER)
    c(d, 580, "+$575", f(B, 140), GREEN)
    c(d, 710, "3 ES trades, before fees", f(R, 42), MUTED)
    c(d, 830, "2 wins  |  1 loss", f(B, 56))
    d.line((360, 940, 720, 940), fill=TEAL, width=3)
    c(d, 1040, "Trade 1  -$400", f(B, 50), RED)
    c(d, 1120, "Trade 2  +$550", f(B, 50), GREEN)
    c(d, 1200, "Trade 3  +$425", f(B, 50), GREEN)
    return im


def card_note():
    im, d = base()
    c(d, 600, "THE LESSON", f(B, 64), AMBER)
    c(d, 740, "Trade 1 wasn't my strategy.", f(B, 56), RED)
    d.line((360, 850, 720, 850), fill=TEAL, width=3)
    c(d, 960, "Trades 2 and 3 were.", f(B, 56))
    c(d, 1060, "Following my plan paid.", f(B, 56), MUTED)
    return im


def card_sign():
    im, d = base()
    c(d, 720, "Same rules next week.", f(B, 72))
    c(d, 840, "Wait for your setup.", f(B, 72))
    c(d, 960, "Define your risk.", f(B, 72), TEAL)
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


SEGMENTS = [(lambda st=st, t=t, a=a, b=b, col=col, s=s: clip_at(SRC, st, 3.0, overlay(*t, a, b, col, s)))
            for st, t, a, b, col, s in CLIPS]
SEGMENTS += [lambda: still(card_net(), 4.0), lambda: still(card_note(), 3.5), lambda: still(card_sign(), 3.0)]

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
