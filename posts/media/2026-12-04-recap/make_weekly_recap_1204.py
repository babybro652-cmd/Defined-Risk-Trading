"""Weekly recap reel, Mon 11/30 - Fri 12/4/2026 (0 Blotato credits). DRAFT for Tim's go.
Frame 0 = Tim's 12/3 eval short chart (end card of the approved 12/3 trade reel), no fade-in. Footage only from
the approved 12/3 trade reel and the 12/3 paper reel. Facts: posts/2026-12-03-trade.md, posts/2026-12-04-trailing-stop-fbig.md.
Music added after with drt/audio/add_audio.py. Usage: python3 make_weekly_recap_1204.py OUT.mp4"""
import subprocess, sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

FF = "/usr/bin/ffmpeg"
REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
M = os.path.join(REPO, "posts", "media")
W, H, FPS = 1080, 1920, 30
B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"; R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
NAVY = (16, 24, 40); CARD = (28, 40, 64); WHITE = (240, 242, 246); MUTED = (150, 165, 190)
GREEN = (72, 199, 116); RED = (232, 92, 92); TEAL = (88, 196, 214); AMBER = (240, 176, 72)
f = lambda p, s: ImageFont.truetype(p, s)
P = lambda *a: os.path.join(M, *a)


def dur(path):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                                capture_output=True, text=True, check=True).stdout)


def base():
    im = Image.new("RGB", (W, H), NAVY); d = ImageDraw.Draw(im)
    d.text((W / 2, 1780), "DEFINED RISK TRADING", font=f(B, 38), fill=MUTED, anchor="mm")
    d.line((360, 1740, 720, 1740), fill=TEAL, width=3)
    return im, d


def c(d, y, t, font, fill=WHITE):
    d.text((W / 2, y), t, font=font, fill=fill, anchor="mm")


def overlay(label, pts, col, sub, top=None):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if top:
        h, l1, l2, c1 = top
        d.rectangle((0, 0, W, h), fill=NAVY + (255,))
        c(d, h * 0.38, l1, f(B, 66), c1); c(d, h * 0.74, l2, f(B, 46), WHITE)
    d.rectangle((0, 1500, W, H), fill=(10, 16, 28, 255))
    d.text((70, 1570), label, font=f(B, 50), fill=TEAL, anchor="lm")
    d.text((70, 1665), pts, font=f(B, 72), fill=col, anchor="lm")
    d.text((70, 1760), sub, font=f(R, 40), fill=MUTED, anchor="lm")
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


def hold_last(path, secs, ov):
    """Final frame (flat, after the exit fill: no USD order/position labels) held still."""
    fr = read_clip(path, max(0.0, dur(path) - 0.3), 0.3)[-1]
    im = Image.fromarray(fr).convert("RGBA"); im.alpha_composite(ov); return still(im, secs)


def still(im, secs):
    a = np.array(im.convert("RGB")); return [a] * int(round(secs * FPS))


def still_png(path, ov, secs):
    im = Image.open(path).convert("RGBA").resize((W, H)); im.alpha_composite(ov); return still(im, secs)


HOOK = (400, "MY ES WEEK", "2 real trades, 2 wins", AMBER)
T = P("2026-12-03-trade", "trade-2026-12-03-music.mp4")
TPNL = P("2026-12-03-trade", "trade-2026-12-03-pnl.mp4")  # same cut, P&L unblurred (Tim 12/4)
PAPER = P("2026-12-03-paper", "trailing-stop-fbig.mp4")


def seg_short():  # end card of the approved 12/3 reel = the short's chart (no P&L pills)
    return clip_tail(T, 3.0, overlay("THU  SHORT 4 ES (eval)", "+13.62 pts", GREEN, "Avg 7,358.00, covered 7,344.38", top=HOOK))


def seg_long():  # long section, open P&L shown unblurred (Tim 12/4)
    fr = read_clip(TPNL, 44.0, 3.0); ov = overlay("THU  LONG 4 ES (eval)", "+7.25 pts", GREEN, "4 ES, before fees")
    out = []
    for a in fr:
        im = Image.fromarray(a).convert("RGBA"); im.alpha_composite(ov); out.append(np.array(im.convert("RGB")))
    return out


def seg_paper():  # paper trade chart, top table and bottom panel covered by the bands
    fr = read_clip(PAPER, 50.0, 3.0)
    ov = overlay("THU  PAPER  SHORT 2 ES", "+7.5 pts", GREEN, "Trailing stop, kept in its own log",
                 top=(480, "PAPER ACCOUNT", "Practice, not real money", AMBER))
    out = []
    for a in fr:
        im = Image.fromarray(a).convert("RGBA"); im.alpha_composite(ov); out.append(np.array(im.convert("RGB")))
    return out


def card_net():
    im, d = base()
    c(d, 470, "REAL TRADES (EVAL)", f(B, 58), AMBER)
    c(d, 610, "+$4,174", f(B, 130), GREEN)
    c(d, 740, "2 trades, 4 ES each, before fees", f(R, 42), MUTED)
    c(d, 840, "Long +7.25 pts  |  Short +13.62 pts", f(B, 46))
    d.line((360, 950, 720, 950), fill=TEAL, width=3)
    c(d, 1060, "PAPER", f(B, 58), AMBER)
    c(d, 1180, "+7.5 pts", f(B, 96), GREEN)
    c(d, 1290, "1 trade, kept separate", f(R, 42), MUTED)
    return im


def card_eval():
    im, d = base()
    c(d, 600, "EVALUATION", f(B, 64), AMBER)
    c(d, 720, "PASSED", f(B, 120), GREEN)
    d.line((360, 860, 720, 860), fill=TEAL, width=3)
    c(d, 980, "Same rules every trade:", f(B, 54), MUTED)
    c(d, 1080, "Define your risk.", f(B, 62))
    c(d, 1170, "Hard stop 3.5 to 4 pts.", f(B, 62))
    return im


def card_sign():
    im, d = base()
    c(d, 780, "Wait for your setup.", f(B, 84))
    c(d, 910, "Same rules next week.", f(B, 84))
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


SEGMENTS = [seg_short, seg_long, seg_paper,
            lambda: still(card_net(), 4.0), lambda: still(card_eval(), 3.5), lambda: still(card_sign(), 2.5)]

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
