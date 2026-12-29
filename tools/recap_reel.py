"""ONC show recap: one vertical video that runs through every hit (Christmas break style).
Usage: python3 tools/recap_reel.py SPEC.json OUT.mp4      (spec example: hits/2026-12-29/specs/recap.json)
Each hit: photo, name, detail, shots = [[seconds, cx, cy, width], ...] in photo fractions; first shot null = full display shot.
The LAST hit is the finale: music stops for ONE / LAST / HIT, then drops on it. No boxes around text (Carl)."""
import json, math, os, random, subprocess, sys, tempfile, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
W, H, FPS, SR = 1080, 1920, 30, 44100
ANTON = os.path.join(ROOT, "brand/fonts/Anton-Regular.ttf")
POP = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
if not os.path.exists(POP): POP = ANTON
WHITE, GOLD, ICE, BLUE = (255,)*3, (255, 214, 50), (150, 190, 255), (30, 70, 255)

def text(txt, path, size, col, maxw=990):
    while True:
        f = ImageFont.truetype(path, size); l, t, r, b = f.getbbox(txt)
        if r - l <= maxw or size < 24: break
        size -= 3
    p = 50; im = Image.new("RGBA", (r - l + 2 * p, b - t + 2 * p)); g = im.copy()
    ImageDraw.Draw(g).text((p - l, p - t), txt, font=f, fill=BLUE + (255,), stroke_width=9, stroke_fill=BLUE + (255,))
    ImageDraw.Draw(im).text((p - l, p - t), txt, font=f, fill=col + (255,), stroke_width=max(3, size // 26), stroke_fill=(4, 6, 20, 255))
    return Image.alpha_composite(g.filter(ImageFilter.GaussianBlur(13)), im)

def put(c, l, cy, s=1.0, cx=W / 2):
    if abs(s - 1) > .004: l = l.resize((int(l.width * s), int(l.height * s)), Image.BICUBIC)
    c.alpha_composite(l, (max(0, int(cx - l.width / 2)), max(0, int(cy - l.height / 2)))) if l.width <= W and l.height <= H else c.paste(l, (int(cx - l.width / 2), int(cy - l.height / 2)), l)

def grad():
    y = np.arange(H); a = np.zeros(H)
    a = np.maximum(a, np.clip((190 - y) / 70, 0, 1) * 215)
    a = np.maximum(a, np.clip((y - 1370) / 130, 0, 1) * 248)
    im = np.zeros((H, W, 4), np.uint8); im[..., :3] = (4, 8, 28); im[..., 3] = a[:, None].astype(np.uint8)
    return Image.fromarray(im)

def view(ph, shot, p):
    """crop of the photo that fills the frame; the full shot sits up top over a dark base"""
    pw, h = ph.size
    if shot is None:
        z = 1 - .05 * p; w = pw * z
        out = Image.new("RGB", (W, H), (4, 8, 28))
        x = (pw - w) / 2; hh = h * z
        out.paste(ph.resize((W, int(W * h / pw)), Image.BICUBIC, box=(x, (h - hh) * .35, x + w, (h - hh) * .35 + hh)), (0, 130))
        return out
    cx, cy, wf = shot; w = pw * wf * (1 - .07 * p); vh = w * H / W
    # subject is centred in the clear area above the name, so aim a bit lower than the frame centre
    x = min(max(0, cx * pw - w / 2), pw - w); y = cy * h - vh * .42; top = min(130, int(max(0, -y) * W / w)); y = max(0, y)
    b = min(h, y + vh); hh = int((b - y) * W / w)
    out = Image.new("RGB", (W, H), (4, 8, 28)); out.paste(ph.resize((W, hh), Image.BICUBIC, box=(x, y, x + w, b)), (0, top))
    return out

def main(sp, outp):
    S = json.load(open(sp)); random.seed(S.get("seed", 1)); hits = S["hits"]; n = len(hits)
    logo = Image.open(os.path.join(ROOT, "brand/logo.png")).convert("RGBA"); logo = logo.resize((760, int(760 * logo.height / logo.width)))
    ph = [Image.open(os.path.join(ROOT, x["photo"])).convert("RGB") for x in hits]
    G = grad(); segs = []; t = S.get("title_len", 2.0)          # (start, end, kind, hit, shot)
    cuts = [0]; teaser = [(i, s) for i, x in enumerate(hits) for s in x["shots"][1:] if s[1] is not None][:6]; teaser = teaser[2:] + teaser[:2]; k = t / len(teaser)
    for j, (i, s) in enumerate(teaser): segs.append((j * k, (j + 1) * k, "title", i, s))
    first = t
    for i, x in enumerate(hits):
        if i == n - 1:
            stop = t
            for w in ("ONE", "LAST", "HIT"): segs.append((t, t + .55, "count", w, None)); t += .55
            drop = t
        x["t"] = t
        for s in x["shots"]: segs.append((t, t + s[0], "hit", i, s)); t += s[0]
    end = t; t += S.get("outro_len", 3.6); segs.append((end, t, "outro", None, None)); D = t
    title = [text(a, ANTON, z, c) for a, z, c in zip(S["title"], (170, 170, 330), (WHITE, ICE, GOLD))]
    lab = [text(f"HIT {i+1} OF {n}", ANTON, 58, WHITE) for i in range(n)]
    info = [(text(x["name"], ANTON, 140, WHITE), text(x["detail"], POP, 58, GOLD), text(S["product"], POP, 38, ICE)) for x in hits]
    cw = {w: text(w, ANTON, z, c) for w, z, c in (("ONE", 330, WHITE), ("LAST", 330, WHITE), ("HIT", 480, GOLD))}
    outro = [text(a, f, z, c) for a, f, z, c in ((S["outro"], ANTON, 104, GOLD), ("PULLED LIVE ON WHATNOT", ANTON, 84, WHITE), ("@outta_nowhere_cards", POP, 62, ICE), ("ON-CARDS.COM", ANTON, 84, GOLD), ("FOLLOW FOR THE NEXT BREAK", POP, 48, WHITE))]
    rare = [[text(l, ANTON, 92, GOLD if j else WHITE) for j, l in enumerate(x.get("callout", []))] for x in hits]
    dark = Image.blend(ph[-1].resize((W, int(W * ph[-1].height / ph[-1].width))).resize((W, H)).filter(ImageFilter.GaussianBlur(45)), Image.new("RGB", (W, H), (2, 4, 14)), .82)
    sparks = [(random.uniform(0, W), random.uniform(0, H), random.uniform(90, 380), random.uniform(2, 6)) for _ in range(70)]
    def embers(c, T):
        l = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(l)
        for x, y, v, r in sparks:
            yy = (y - v * T) % H; xx = x + 25 * math.sin(T * 2 + y); d.ellipse((xx - r, yy - r, xx + r, yy + r), fill=(120, 170, 255, 210))
        c.alpha_composite(l.filter(ImageFilter.GaussianBlur(1.5)))
    def frame(T):
        a, b, kind, i, s = next(q for q in segs if q[0] - 1e-6 <= T < q[1] + 1e-6 and not (T >= q[1] - 1e-6 and q is not segs[-1])); u = T - a; p = u / (b - a)
        pop = lambda st, m=.5: 1 + m * max(0, 1 - (T - st) / .18) ** 2
        if kind == "title":
            c = view(ph[i], s[1:], p).convert("RGBA"); c = Image.blend(c, Image.new("RGBA", (W, H), (3, 6, 24, 255)), .28); embers(c, T)
            for l, y in zip(title, (1010, 1225, 1500)): put(c, l, y, pop(0))
        elif kind == "count":
            c = dark.convert("RGBA"); embers(c, T); put(c, cw[i], 900, pop(a, .8))
        elif kind == "outro":
            c = dark.convert("RGBA"); embers(c, T); put(c, logo, 500, .7 + .3 * min(1, u / .25))
            for j, (l, y) in enumerate(zip(outro, (960, 1110, 1215, 1320, 1530))):
                if u > .15 + .12 * j: put(c, l, y, pop(a + .15 + .12 * j, .3))
        else:
            c = view(ph[i], None if s[1] is None else s[1:], p).convert("RGBA")
            if u < .1: c = c.resize((int(W * 1.06), int(H * 1.06))).crop((32, 57, 32 + W, 57 + H))
            c.alpha_composite(G); st = hits[i]["t"]; put(c, lab[i], 90)
            if i == n - 1: embers(c, T)
            for l, y in zip(info[i], (1570, 1700, 1777)): put(c, l, y, pop(st, .35))
            if rare[i] and hits[i]["callout_at"] < T - st < hits[i]["callout_end"]:
                for j, l in enumerate(rare[i]): put(c, l, 1010 + 125 * j, pop(st + hits[i]["callout_at"], .5))
        fl = 0 if kind == "count" else 130 if kind == "outro" else (0 if a else 170) if kind == "title" else 200 if abs(a - hits[i]["t"]) < .01 else 70
        if u < .13 and fl: c.alpha_composite(Image.new("RGBA", (W, H), (215, 228, 255, int(fl * (1 - u / .13)))))
        return c.convert("RGB")
    # ---- audio: song in, hard stop for the countdown, song drops back on the finale
    m = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(ROOT, S["audio_file"]), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
    hop = SR // 20; e = np.array([np.sqrt(np.mean(m[q:q + hop] ** 2)) for q in range(0, len(m) - hop, hop)])
    best = sorted(((e[q:q + 30].mean() / (e[q - 30:q].mean() + .02 * e.max()) * (e[q:q + 30].mean() > .75 * np.percentile(e, 95)), q) for q in range(50, len(e) - int(20 * (D - drop)) - 5)), reverse=True)
    d1 = S.get("drop1", best[0][1] / 20); d2 = S.get("drop2", next((q / 20 for _, q in best if abs(q / 20 - d1) > 12), d1)); print("drops", d1, d2)
    A = np.zeros(int(D * SR) + SR)
    def add(x, at, g=1.0): q = int(at * SR); x = x[:len(A) - q]; A[q:q + len(x)] += x * g
    nm = m / np.percentile(np.abs(m), 99.8) * .72
    s0 = int(max(0, (d1 - first)) * SR); x = nm[s0:s0 + int(stop * SR)].copy(); x[-1500:] *= np.linspace(1, 0, 1500); add(x, 0)
    x = nm[int(d2 * SR):int((d2 + D - drop) * SR)].copy(); x[:200] *= np.linspace(0, 1, 200); f = int(1.4 * SR); x[-f:] *= np.linspace(1, 0, f); add(x, drop)
    rng = np.random.default_rng(3)
    def boom(L=.9, f0=95): q = np.arange(int(L * SR)) / SR; return np.sin(2 * np.pi * (38 * q + (f0 - 38) * (1 - np.exp(-14 * q)) / 14)) * np.exp(-5 * q) + .25 * rng.normal(size=len(q)) * np.exp(-45 * q)
    for j in range(3): add(boom(), stop + .55 * j, .55 + .12 * j)
    q = np.arange(int(1.0 * SR)) / SR; add(np.convolve(rng.normal(size=len(q)), np.ones(6) / 6, "same") * (q ** 2.5), drop - 1.0, .4)
    add(boom(1.4, 130), drop, .8)
    for i in range(n - 1): add(boom(.5), hits[i]["t"], .4)
    A = np.tanh(A[:int(D * SR)] * 1.05) * .93
    wav = tempfile.mktemp(".wav"); w = wave.open(wav, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((A * 32767).astype(np.int16).tobytes()); w.close()
    P = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav, "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", outp], stdin=subprocess.PIPE)
    for q in range(int(D * FPS)): P.stdin.write(frame(q / FPS).tobytes())
    P.stdin.close(); P.wait(); os.unlink(wav); print("wrote", outp, round(D, 2), "s; finale at", round(drop, 2))
if __name__ == "__main__": main(sys.argv[1], sys.argv[2])
