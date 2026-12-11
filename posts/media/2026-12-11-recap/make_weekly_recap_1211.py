"""Weekly recap reel, Mon 12/7 - Fri 12/11/2026 (0 Blotato credits). DRAFT for Tim's go.
Footage only from the week's approved trade reels (all PAPER). Frame 0 = 12/7 trade 1 chart, no fade-in.
Facts: posts/2026-12-07-trade.md, 2026-12-09-trade.md, 2026-12-09-trade-2.md, 2026-12-11-trade.md, 2026-12-11-trade-2.md.
Top band covers each clip's indicator table and burned text; bottom band covers the order buttons.
Music added after with drt/audio/add_audio.py. Usage: python3 make_weekly_recap_1211.py OUT.mp4"""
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


def clip_tail(path, secs, ov):
    out = []
    for fr in read_clip(path, max(0.0, dur(path) - secs - 0.05), secs):
        im = Image.fromarray(fr).convert("RGBA"); im.alpha_composite(ov); out.append(np.array(im.convert("RGB")))
    return out


def still(im, secs):
    a = np.array(im.convert("RGB")); return [a] * int(round(secs * FPS))


def base():
    im = Image.new("RGB", (W, H), NAVY); d = ImageDraw.Draw(im)
    d.text((W / 2, 1780), "DEFINED RISK TRADING", font=f(B, 38), fill=MUTED, anchor="mm")
    d.line((360, 1740, 720, 1740), fill=TEAL, width=3)
    return im, d


HOOK = ("MY ES WEEK", "6 paper trades: 5 wins, 1 loss", AMBER)
TOP = ("PAPER TRADE", "Practice account, not real money", AMBER)
CLIPS = [
    (P("2026-12-07-trade", "trade1_asia_music.mp4"), HOOK, "MON  LONG 2 ES", "+13 pts  +$1,300", GREEN, "7,300.50 to 7,313.50"),
    (P("2026-12-07-trade", "trade2_revisit_music_30fps.mp4"), TOP, "MON  LONG 2 ES", "+8 pts avg  +$800", GREEN, "From 7,300.00: out 7,309.25 and 7,306.75"),
    (P("2026-12-09-trade", "trade_1209_short_music.mp4"), TOP, "WED  SHORT 2 ES", "+10.25 pts  +$1,025", GREEN, "7,286.25 to 7,276.00, trailed stop"),
    (P("2026-12-09-trade-2", "trade2_music.mp4"), TOP, "WED  LONG 2 ES", "+16.75 pts  +$1,675", GREEN, "7,203.25 to 7,220.00, target hit"),
    (P("2026-12-11-trade", "trade_1211_music.mp4"), TOP, "FRI  LONG 2 ES", "+3.75 pts  +$375", GREEN, "7,018.00 to 7,021.75, trailed stop"),
    (P("2026-12-11-trade-2", "trade2_p_music.mp4"), TOP, "FRI  SHORT 2 ES", "-5.25 pts  -$525", RED, "7,066.75, stop filled 7,072.00"),
]


def card_net():
    im, d = base()
    c(d, 430, "PAPER WEEK", f(B, 58), AMBER)
    c(d, 580, "+$4,650", f(B, 140), GREEN)
    c(d, 710, "6 trades, 2 ES each, before fees", f(R, 42), MUTED)
    c(d, 830, "5 wins  |  1 loss", f(B, 56))
    d.line((360, 940, 720, 940), fill=TEAL, width=3)
    c(d, 1040, "Mon +$2,100", f(B, 50), GREEN)
    c(d, 1120, "Wed +$2,700", f(B, 50), GREEN)
    c(d, 1200, "Fri -$150", f(B, 50), RED)
    return im


def card_note():
    im, d = base()
    c(d, 600, "THE 1 LOSS", f(B, 64), AMBER)
    c(d, 720, "-$525", f(B, 120), RED)
    d.line((360, 850, 720, 850), fill=TEAL, width=3)
    c(d, 960, "Not following my strategy.", f(B, 56))
    c(d, 1060, "The stop ended it there.", f(B, 56), MUTED)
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


SEGMENTS = [(lambda p=p, t=t, a=a, b=b, col=col, s=s: clip_tail(p, 2.5, overlay(*t, a, b, col, s)))
            for p, t, a, b, col, s in CLIPS]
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
