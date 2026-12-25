"""Weekly recap reel, Mon 12/21 - Fri 12/25/2026 (0 Blotato credits). DRAFT for Tim's go.
Footage only from the week's approved trade media, already posted:
 - 12/23 PAPER reel (posts/media/2026-12-23-trade/trades1223_music.mp4): 12/21 NY long, 12/21 and 12/22 Asia shorts.
 - 12/24 EVAL screenshots (posts/media/2026-12-24-trade/src), same privacy crop/blur as make.py there, no burned text.
Facts: posts/2026-12-23-trade.md, posts/2026-12-24-trade.md. Paper and eval totals stay separate (different accounts,
paper before fees, eval after fees per Tim). Top band covers the 12/23 burned text and the blurred top panel; bottom band
covers the order buttons. Frame 0 = 12/21 chart + hook, no fade-in. Music added after with drt/audio/add_audio.py.
Usage: python3 make_weekly_recap_1225.py OUT.mp4"""
import subprocess, sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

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


def comp(fr, ov):
    im = Image.fromarray(fr).convert("RGBA"); im.alpha_composite(ov); return np.array(im.convert("RGB"))


def clip_at(path, start, secs, ov):
    return [comp(fr, ov) for fr in read_clip(path, start, secs)]


def still(im, secs):
    a = np.array(im.convert("RGB")); return [a] * int(round(secs * FPS))


# 12/24 eval screenshots, same privacy handling as posts/media/2026-12-24-trade/make.py (no text drawn)
S24 = P("2026-12-24-trade", "src"); TOP, BOT = 96, 1812


def blur(im, box): im.paste(im.crop(box).filter(ImageFilter.GaussianBlur(28)), box[:2])


def prep(name, boxes):
    im = Image.open(os.path.join(S24, name)).convert("RGB")
    for bx in boxes: blur(im, bx)
    im = im.crop((0, TOP, 1080, BOT))
    out = Image.new("RGB", (W, H), (15, 15, 15)); out.paste(im, (0, (H - im.height) // 2)); return out


panel = (440, 110, 895, 490); filt = (610, 1598, 895, 1800)


def eval_seg(name, boxes, secs, ov):
    base = np.array(prep(name, boxes)); return [comp(base, ov)] * int(round(secs * FPS))


def base():
    im = Image.new("RGB", (W, H), NAVY); d = ImageDraw.Draw(im)
    d.text((W / 2, 1780), "DEFINED RISK TRADING", font=f(B, 38), fill=MUTED, anchor="mm")
    d.line((360, 1740, 720, 1740), fill=TEAL, width=3)
    return im, d


SRC23 = P("2026-12-23-trade", "trades1223_music.mp4")
HOOK = ("MY ES WEEK", "8 trades: 7 green, 1 red", AMBER)
PAP = ("PAPER ACCOUNT", "2 ES on each trade", AMBER)
EV = ("EVAL ACCOUNT", "Christmas Eve, 2 ES each", AMBER)


def card_net():
    im, d = base()
    c(d, 380, "THE WEEK", f(B, 58), AMBER)
    c(d, 520, "PAPER", f(B, 50), TEAL)
    c(d, 620, "+$2,575", f(B, 110), GREEN)
    c(d, 730, "3 trades, 3 green, before fees", f(R, 40), MUTED)
    d.line((360, 830, 720, 830), fill=TEAL, width=3)
    c(d, 930, "EVAL", f(B, 50), TEAL)
    c(d, 1030, "+$1,265", f(B, 110), GREEN)
    c(d, 1140, "5 trades, 4 green, 1 red, after fees", f(R, 40), MUTED)
    return im


def card_note():
    im, d = base()
    c(d, 600, "THE NOTE", f(B, 64), AMBER)
    c(d, 740, "1 red trade in 8.", f(B, 56))
    d.line((360, 850, 720, 850), fill=TEAL, width=3)
    c(d, 960, "Biggest loss: -$200.", f(B, 56), RED)
    c(d, 1060, "Daily max stays $1,000.", f(B, 56), MUTED)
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


SEGMENTS = [
    lambda: clip_at(SRC23, 0.0, 3.0, overlay(*HOOK, "PAPER  LONG 2 ES", "+$200", GREEN, "7,402.75, trailed stop out 7,404.75")),
    lambda: clip_at(SRC23, 24.0, 3.0, overlay(*PAP, "PAPER  SHORT 2 ES", "+$825", GREEN, "7,423.50, covered 7,415.25")),
    lambda: clip_at(SRC23, 29.0, 3.0, overlay(*PAP, "PAPER  SHORT 2 ES", "+$1,550", GREEN, "7,389.00, covered 7,373.50")),
    lambda: eval_seg("s1_0939.jpg", [panel, filt], 2.5, overlay(*EV, "EVAL  TRADES 1-3", "+$100  -$200  +$525", WHITE, "Long 7,467.25 > 7,472.50 for the +$525")),
    lambda: eval_seg("s2_0943.jpg", [(0, 215, 905, 282), (0, 282, 560, 570)], 2.0, overlay(*EV, "EVAL  TRADE 4  LONG", "+$550", GREEN, "7,477.00 > 7,482.50")),
    lambda: eval_seg("s3_0946.jpg", [panel, filt], 2.0, overlay(*EV, "EVAL  TRADE 5", "+$325", GREEN, "7,477.50 and 7,474.25")),
    lambda: still(card_net(), 4.0), lambda: still(card_note(), 3.5), lambda: still(card_sign(), 3.0),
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
