"""15 distinct promo reels (1080x1920, 30 fps), each with its own visual style, palette, fonts and music.
python3 reels2.py OUTDIR MUSICDIR [--frames] [ids...]"""
import sys, os, math, subprocess, json, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
G = "/usr/share/fonts/truetype/google-fonts/"; O = G + "ofl/"
FONTS = {
 "pop_b": G + "Poppins-Bold.ttf", "pop_m": G + "Poppins-Medium.ttf", "pop_r": G + "Poppins-Regular.ttf",
 "anton": O + "anton/Anton-Regular.ttf", "archivo": O + "archivoblack/ArchivoBlack-Regular.ttf",
 "fira_b": O + "firasans/FiraSans-Bold.ttf", "fira_m": O + "firasans/FiraSans-Medium.ttf", "fira_r": O + "firasans/FiraSans-Regular.ttf",
 "fira_k": O + "firasans/FiraSans-Black.ttf", "fira_l": O + "firasans/FiraSans-Light.ttf",
 "crim_b": O + "crimsontext/CrimsonText-Bold.ttf", "crim_r": O + "crimsontext/CrimsonText-Regular.ttf", "crim_i": O + "crimsontext/CrimsonText-Italic.ttf",
 "mono": O + "anonymouspro/AnonymousPro-Regular.ttf", "mono_b": O + "anonymouspro/AnonymousPro-Bold.ttf",
 "inter_b": "/usr/share/fonts/opentype/inter/Inter-Bold.otf", "inter_m": "/usr/share/fonts/opentype/inter/Inter-Medium.otf",
 "lora": G + "Lora-Variable.ttf", "lora_i": G + "Lora-Italic-Variable.ttf", "mont": O + "montserrat/Montserrat[wght].ttf",
}
_fc = {}
def font(k, s, var=None):
    key = (k, s, var)
    if key not in _fc:
        f = ImageFont.truetype(FONTS[k], s)
        if var:
            try: f.set_variation_by_name(var)
            except Exception: pass
        _fc[key] = f
    return _fc[key]

def ease(t): t = max(0.0, min(1.0, t)); return 1 - (1 - t) ** 3
def eback(t):
    t = max(0.0, min(1.0, t)); c = 1.7; return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2
def clamp(t): return max(0.0, min(1.0, t))
def rgb(h): h = h.lstrip("#"); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))

_tc = {}
def T(txt, f, col):
    key = (txt, id(f), col)
    if key in _tc: return _tc[key]
    l, t, r, b = f.getbbox(txt)
    asc, desc = f.getmetrics()
    im = Image.new("RGBA", (max(1, r - l + 8), asc + desc + 8), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((4 - l, 4), txt, font=f, fill=col)
    if len(_tc) > 4000: _tc.clear()
    _tc[key] = im; return im

def paste(fr, im, x, y, a=1.0):
    if a <= 0.003: return
    if a < 0.997:
        im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * a)))
    fr.alpha_composite(im, (int(round(x)), int(round(y))))

def wrap(txt, f, maxw):
    out, cur = [], ""
    for w in txt.split():
        t = (cur + " " + w).strip()
        if f.getlength(t) <= maxw or not cur: cur = t
        else: out.append(cur); cur = w
    if cur: out.append(cur)
    return out

def fit(k, txts, maxw, start, var=None, minsize=40):
    s = start
    while s > minsize and max(font(k, s, var).getlength(t) for t in txts) > maxw: s -= 4
    return font(k, s, var)

def rr(size, rad, fill, outline=None, width=0):
    im = Image.new("RGBA", size, (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, size[0] - 1, size[1] - 1), rad, fill=fill, outline=outline, width=width)
    return im

def shadow(im, blur=24, off=14, alpha=70):
    w, h = im.size; pad = blur * 2
    sh = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    m = im.getchannel("A").point(lambda v: alpha if v > 0 else 0)
    blk = Image.new("RGBA", im.size, (0, 0, 0, 255)); blk.putalpha(m)
    sh.alpha_composite(blk, (pad, pad + off)); sh = sh.filter(ImageFilter.GaussianBlur(blur))
    sh.alpha_composite(im, (pad, pad)); return sh, pad

PHONE = "+91 99010 00416"

# ============================ base ============================
class Base:
    cta_variant = "pill"; follow_variant = "pills"; follow_q = "Found this useful?"
    def __init__(s, r):
        s.r = r; s.p = {k: (rgb(v) if isinstance(v, str) else v) for k, v in r["pal"].items()}
        s.setup()
    def setup(s): pass
    def timeline(s):
        n = len(s.r["pts"]); hook = s.r.get("hook_t", 4.2)
        pts = 1.2 + 1.5 * n + 1.3
        segs = [("hook", 0, hook), ("points", hook, hook + pts)]
        o = hook + pts; segs += [("offer", o, o + 4.2), ("cta", o + 4.2, o + 8.8), ("follow", o + 8.8, o + 13.3)]
        s.D = o + 13.3; return segs
    def frame(s, t):
        fr = s.bg(t)
        for name, a, b in s.segs:
            if a <= t < b or (name == "follow" and t >= a):
                lt = t - a
                fade = 1.0 if name == "follow" else clamp((b - t) / 0.3)
                getattr(s, name)(fr, lt, fade, b - a)
        s.overlay(fr, t)
        return fr.convert("RGB")
    def overlay(s, fr, t): pass
    # ---- shared CTA / follow, styled by palette+fonts ----
    def cta(s, fr, t, a, dur):
        p, r = s.p, s.r; hf, bf = s.f_head, s.f_body
        v = s.cta_variant; y = 560
        if v in ("pill", "card"):
            nm = fit(hf[0], [r["brand"]], 900, 92, hf[1] if len(hf) > 1 else None)
            items = []
            q = ease(t / 0.5)
            if v == "card":
                card = rr((900, 900), 44, p.get("card", (255, 255, 255)) + (255,))
                sh, pad = shadow(card)
                paste(fr, sh, 90 - pad, 470 + (1 - q) * 60 - pad, a * q)
            ink = p.get("card_ink", p["ink"]) if v == "card" else p["ink"]
            im = T(r["brand"], nm, ink); paste(fr, im, (W - im.width) / 2, y + (1 - q) * 30, a * q)
            im = T("CALL / WHATSAPP", font(bf, 34), ink); paste(fr, im, (W - im.width) / 2, y + 160, a * q * 0.8)
            q2 = eback((t - 0.3) / 0.5)
            num = T(PHONE, font(hf[0], 84, hf[1] if len(hf) > 1 else None), p["acc_ink"])
            pw, ph = num.width + 100, num.height + 50
            pill = rr((pw, ph), ph // 2 if v == "pill" else 24, p["acc"] + (255,)); pill.alpha_composite(num, (50, 25))
            if q2 > 0:
                sc = 0.6 + 0.4 * q2; pil = pill.resize((max(1, int(pw * sc)), max(1, int(ph * sc))))
                paste(fr, pil, (W - pil.width) / 2, y + 225 + (ph - pil.height) / 2, a * clamp(q2))
            im = T(r["area"], font(bf, 36), ink); paste(fr, im, (W - im.width) / 2, y + 260 + ph, a * ease((t - 0.6) / 0.5) * 0.85)
            q3 = ease((t - 1.0) / 0.5)
            cm = T(f"Comment {r['word']} below", font(hf[0], 56, hf[1] if len(hf) > 1 else None), ink)
            yy = y + 370 + ph; paste(fr, cm, (W - cm.width) / 2, yy, a * q3)
            im = T("and we'll call you back", font(bf, 38), ink); paste(fr, im, (W - im.width) / 2, yy + 85, a * q3 * 0.8)
        else:  # "left": big left-aligned number
            x = 100; q = ease(t / 0.5)
            im = T(r["brand"], fit(hf[0], [r["brand"]], 880, 84, hf[1] if len(hf) > 1 else None), p["ink"]); paste(fr, im, x + (1 - q) * -60, 520, a * q)
            d = ImageDraw.Draw(fr); ln = int(880 * ease((t - 0.2) / 0.6))
            if ln > 0: d.rectangle((x, 640, x + ln, 648), fill=p["acc"] + (int(255 * a),))
            q2 = ease((t - 0.4) / 0.5)
            paste(fr, T("Call / WhatsApp", font(bf, 40), p["ink"]), x, 690, a * q2 * 0.8)
            paste(fr, T(PHONE, fit(hf[0], [PHONE], 880, 110, hf[1] if len(hf) > 1 else None), p["acc"]), x, 750 + (1 - q2) * 30, a * q2)
            paste(fr, T(r["area"], font(bf, 36), p["ink"]), x, 900, a * q2 * 0.8)
            q3 = ease((t - 1.0) / 0.5)
            paste(fr, T(f"Comment {r['word']} below", font(hf[0], 60, hf[1] if len(hf) > 1 else None), p["ink"]), x, 1010, a * q3)
            paste(fr, T("and we'll call you back", font(bf, 38), p["ink"]), x, 1095, a * q3 * 0.8)

    def follow(s, fr, t, a, dur):
        p, r = s.p, s.r; hf, bf = s.f_head, s.f_body
        hv = hf[1] if len(hf) > 1 else None
        RED, WHITE = (230, 33, 23), (255, 255, 255)
        q = ease(t / 0.45)
        fq = r.get("follow_q", s.follow_q)
        qf = fit(hf[0], [fq], 900, 72, hv)
        im = T(fq, qf, p["ink"]); paste(fr, im, (W - im.width) / 2, 470 + (1 - q) * 30, a * q)
        v = s.follow_variant
        # --- big SUBSCRIBE button, always first and in YouTube red ---
        k0 = eback((t - 0.3) / 0.45); sw, sh_ = 820, 150
        btn = rr((sw, sh_), sh_ // 2, RED + (255,))
        bell = s.icon(0, WHITE); lab = T("SUBSCRIBE", font(hf[0], 64, hv), WHITE)
        gx = (sw - (100 + 24 + lab.width)) // 2
        btn.alpha_composite(bell, (gx, (sh_ - 100) // 2)); btn.alpha_composite(lab, (gx + 124, (sh_ - lab.height) // 2))
        pulse = 1 + 0.04 * math.sin(max(0, t - 1.0) * 6) if t > 1.0 else 1
        sc = (0.6 + 0.4 * clamp(k0)) * pulse; b2 = btn.resize((max(1, int(sw * sc)), max(1, int(sh_ * sc))))
        by = 600
        paste(fr, b2, (W - b2.width) / 2, by + (sh_ - b2.height) / 2, a * clamp(k0))
        if t > 1.2:  # tap ripple
            rt = ((t - 1.2) % 1.6) / 0.8
            if rt < 1:
                rp = Image.new("RGBA", (400, 400), (0, 0, 0, 0)); R = 30 + 150 * rt
                ImageDraw.Draw(rp).ellipse((200 - R, 200 - R, 200 + R, 200 + R), outline=WHITE + (int(220 * (1 - rt)),), width=8)
                paste(fr, rp, 700 - 200, by + 75 - 200, a)
        # --- LIKE, COMMENT, SHARE ---
        others = [("Like", 1), ("Comment", 2), ("Share", 3)]
        if v == "row":
            for j, (lb, ic) in enumerate(others):
                k = eback((t - 0.6 - j * 0.15) / 0.4); cx = 220 + j * 320; cy = 960
                c = Image.new("RGBA", (260, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
                d.ellipse((40, 0, 220, 180), fill=p["acc"] + (255,)); c.alpha_composite(s.icon(ic, p["acc_ink"]), (80, 40))
                tx = T(lb, font(hf[0], 48, hv), p["ink"]); c.alpha_composite(tx, ((260 - tx.width) // 2, 200))
                scc = max(0.01, clamp(k)); ci = c.resize((max(1, int(260 * scc)), max(1, int(300 * scc))))
                paste(fr, ci, cx - ci.width / 2, cy + (300 - ci.height) / 2, a * clamp(k))
        elif v == "grid":
            for j, (lb, ic) in enumerate(others):
                k = eback((t - 0.6 - j * 0.15) / 0.4); x = 130 + j * 280; y = 820
                c = rr((260, 260), 36, p["bg"] + (255,), p["ink"] + (255,), 5)
                c.alpha_composite(s.icon(ic, p["ink"]), (80, 45))
                tx = T(lb, font(hf[0], 44, hv), p["ink"]); c.alpha_composite(tx, ((260 - tx.width) // 2, 170))
                scc = max(0.01, clamp(k)); ci = c.resize((max(1, int(260 * (0.7 + 0.3 * scc))), max(1, int(260 * (0.7 + 0.3 * scc)))))
                paste(fr, ci, x + (260 - ci.width) / 2, y + (260 - ci.height) / 2, a * clamp(k))
        else:  # "pills": stacked outline buttons with icons
            for j, (lb, ic) in enumerate(others):
                k = eback((t - 0.6 - j * 0.15) / 0.4); pw, ph = 820, 120
                pill = rr((pw, ph), ph // 2, p["bg"] + (255,), p["ink"] + (255,), 5)
                icn = s.icon(ic, p["ink"]).resize((76, 76)); tx = T(lb, font(hf[0], 52, hv), p["ink"])
                gx = (pw - (76 + 20 + tx.width)) // 2
                pill.alpha_composite(icn, (gx, (ph - 76) // 2)); pill.alpha_composite(tx, (gx + 96, (ph - tx.height) // 2))
                paste(fr, pill, (W - pw) / 2 + (1 - clamp(k)) * 80, 790 + j * 145, a * clamp(k))
        q2 = ease((t - 1.3) / 0.5)
        im = T(f"{r['brand']}  ·  {PHONE}", font(bf, 36), p["ink"]); paste(fr, im, (W - im.width) / 2, 1260, a * q2 * 0.85)

    def icon(s, i, col):
        im = Image.new("RGBA", (100, 100), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = col + (255,)
        if i == 0:  # bell
            d.chord((22, 10, 78, 70), 180, 360, fill=c); d.rectangle((22, 40, 78, 66), fill=c)
            d.polygon([(14, 78), (86, 78), (78, 62), (22, 62)], fill=c); d.ellipse((40, 78, 60, 96), fill=c); d.ellipse((44, 2, 56, 14), fill=c)
        elif i == 1:  # thumbs up
            d.rounded_rectangle((8, 44, 28, 92), 4, fill=c); d.rounded_rectangle((34, 42, 90, 92), 12, fill=c)
            d.polygon([(36, 46), (50, 8), (62, 8), (66, 18), (60, 44)], fill=c)
        elif i == 2:  # comment bubble
            d.rounded_rectangle((6, 10, 94, 72), 18, fill=c); d.polygon([(24, 68), (24, 94), (48, 70)], fill=c)
            hole = (0, 0, 0, 0)
            for x in (30, 50, 70): d.ellipse((x - 6, 35, x + 6, 47), fill=hole)
        else:  # share arrow
            d.line([(14, 84), (14, 62), (28, 44), (70, 44)], fill=c, width=12, joint="curve"); d.polygon([(64, 20), (96, 44), (64, 68)], fill=c)
        return im

    # ---- offer, shared shape but styled ----
    def offer(s, fr, t, a, dur):
        p, r = s.p, s.r; hf, bf = s.f_head, s.f_body; hv = hf[1] if len(hf) > 1 else None
        lab, txt, sub = r["offer"]
        q = eback(t / 0.5)
        lf = fit(hf[0], [lab], 820, 84, hv)
        im = T(lab, lf, p["acc_ink"]); pw, ph = im.width + 100, im.height + 50
        pill = rr((pw, ph), 22, p["acc"] + (255,)); pill.alpha_composite(im, (50, 25))
        sc = 0.7 + 0.3 * clamp(q); pl = pill.resize((max(1, int(pw * sc)), max(1, int(ph * sc))))
        paste(fr, pl, (W - pl.width) / 2, 640 + (ph - pl.height) / 2, a * clamp(q))
        q2 = ease((t - 0.45) / 0.5); f2 = font(hf[0], 66, hv)
        for j, ln in enumerate(wrap(txt, f2, 880)):
            im = T(ln, f2, p["ink"]); paste(fr, im, (W - im.width) / 2, 680 + ph + 50 + j * 86 + (1 - q2) * 30, a * q2)
        q3 = ease((t - 1.1) / 0.5)
        im = T(sub, font(bf, 42), p["ink"]); paste(fr, im, (W - im.width) / 2, 1150, a * q3 * 0.8)

# ============================ styles ============================
class Ticker(Base):  # bold marquee bands
    cta_variant = "left"; follow_variant = "grid"; follow_q = "Know someone buying in Hoskote?"
    def setup(s):
        s.f_head = ("anton",); s.f_body = "fira_m"
        s.band = T(("  " + s.r["ticker"] + "  ·") * 6, font("anton", 92), s.p["acc_ink"])
        s.band2 = T(("  " + s.r["ticker2"] + "  ·") * 6, font("anton", 92), s.p["bg"])
    def bg(s, t):
        fr = Image.new("RGBA", (W, H), s.p["bg"] + (255,)); d = ImageDraw.Draw(fr)
        d.rectangle((0, 140, W, 270), fill=s.p["acc"]); d.rectangle((0, 1470, W, 1600), fill=s.p["ink"])
        off = (t * 160) % (s.band.width / 6)
        fr.alpha_composite(s.band, (int(-off), 150)); off2 = (t * 120) % (s.band2.width / 6)
        fr.alpha_composite(s.band2, (int(-s.band2.width / 2 + off2), 1480))
        return fr
    def hook(s, fr, t, a, dur):
        lines = [x.upper() for x in s.r["hook_lines"]]
        f = fit("anton", lines, 920, 190)
        y = 960 - len(lines) * f.size * 1.18 / 2
        for i, ln in enumerate(lines):
            q = eback((t - 0.2 - i * 0.28) / 0.45)
            col = s.p["acc"] if i == s.r.get("hl_line", len(lines) - 1) else s.p["ink"]
            im = T(ln, f, col); paste(fr, im, (W - im.width) / 2, y + i * f.size * 1.18 + (1 - clamp(q)) * -80, a * clamp(q))
    def points(s, fr, t, a, dur):
        paste(fr, T(s.r["title"].upper(), fit("anton", [s.r["title"].upper()], 900, 84), s.p["acc"]), 90, 420, a * ease(t / 0.4))
        for i, pt in enumerate(s.r["pts"]):
            q = ease((t - 0.6 - i * 1.0) / 0.45); y = 600 + i * 230
            d = ImageDraw.Draw(fr); wbar = int(900 * q)
            if wbar > 0: d.rectangle((90, y, 90 + wbar, y + 190), fill=s.p["ink"] + (int(255 * a),))
            paste(fr, T(f"0{i+1}", font("anton", 120), s.p["acc"]), 120, y + 20, a * q)
            f = fit("fira_b", [pt], 640, 60)
            paste(fr, T(pt, f, s.p["bg"]), 290, y + 95 - f.size * 0.65, a * clamp((t - 0.85 - i * 1.0) / 0.3))

class Cards(Base):  # stacked cards on gradient
    cta_variant = "card"; follow_variant = "pills"; follow_q = "Save this before you buy"
    def setup(s):
        s.f_head = ("fira_k",); s.f_body = "fira_m"
        g = Image.new("RGB", (1, 256)); c1, c2 = s.p["g1"], s.p["g2"]
        for y in range(256):
            k = y / 255; g.putpixel((0, y), tuple(int(c1[i] * (1 - k) + c2[i] * k) for i in range(3)))
        s.grad = g.resize((W, H)).convert("RGBA")
    def bg(s, t):
        fr = s.grad.copy(); d = ImageDraw.Draw(fr)
        x = 540 + 300 * math.sin(t * 0.5); y = 900 + 400 * math.cos(t * 0.4)
        blob = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(blob).ellipse((x - 380, y - 380, x + 380, y + 380), fill=(255, 255, 255, 40))
        fr.alpha_composite(blob); return fr
    def card(s, lines, f, w=880, pad=60, col=None):
        hh = len(lines) * int(f.size * 1.25) + pad * 2
        c = rr((w, hh), 40, (255, 255, 255, 255))
        for j, ln in enumerate(lines):
            c.alpha_composite(T(ln, f, col or s.p["ink"]), (pad, pad - 6 + j * int(f.size * 1.25)))
        return c
    def hook(s, fr, t, a, dur):
        f = font("fira_k", 92); lines = wrap(" ".join(s.r["hook_lines"]), f, 740)
        c = s.card(lines, f); sh, pad = shadow(c, 30, 20, 60)
        q = eback((t - 0.2) / 0.6); ang = (1 - clamp(q)) * 12
        rot = sh.rotate(ang, resample=Image.BICUBIC, expand=True)
        paste(fr, rot, (W - rot.width) / 2, 900 - rot.height / 2 + (1 - clamp(q)) * 500, a * clamp(q * 1.5))
        tg = T(s.r["kicker"], font("fira_b", 40), (255, 255, 255)); paste(fr, tg, (W - tg.width) / 2, 560, a * ease((t - 0.8) / 0.4))
    def points(s, fr, t, a, dur):
        tt = T(s.r["title"], font("fira_k", 70), (255, 255, 255)); paste(fr, tt, (W - tt.width) / 2, 330, a * ease(t / 0.4))
        n = len(s.r["pts"])
        for i, pt in enumerate(s.r["pts"]):
            q = eback((t - 0.5 - i * 0.9) / 0.5)
            c = rr((880, 190), 34, (255, 255, 255, 255)); d = ImageDraw.Draw(c)
            d.ellipse((40, 45, 140, 145), fill=s.p["acc"]); num = T(str(i + 1), font("fira_k", 64), s.p["acc_ink"])
            c.alpha_composite(num, (90 - num.width // 2, 95 - num.height // 2))
            f = fit("fira_b", [pt], 660, 56); c.alpha_composite(T(pt, f, s.p["ink"]), (180, 95 - int(f.size * 0.72)))
            sh, pad = shadow(c, 20, 12, 50)
            paste(fr, sh, 100 - pad, 470 + i * 225 - pad + (1 - clamp(q)) * 700, a * clamp(q))

class Split(Base):  # color block top, numbered list below
    cta_variant = "pill"; follow_variant = "row"
    def setup(s): s.f_head = ("archivo",); s.f_body = "inter_m"
    def bg(s, t):
        fr = Image.new("RGBA", (W, H), s.p["bg"] + (255,)); return fr
    def hook(s, fr, t, a, dur):
        d = ImageDraw.Draw(fr); hgt = int(1100 * ease(t / 0.6))
        d.rectangle((0, 0, W, hgt), fill=s.p["acc"] + (int(255 * a),))
        f = fit("archivo", s.r["hook_lines"], 900, 120)
        for i, ln in enumerate(s.r["hook_lines"]):
            q = ease((t - 0.45 - i * 0.22) / 0.45)
            paste(fr, T(ln, f, s.p["acc_ink"]), 90 + (1 - q) * -120, 560 + i * f.size * 1.2, a * q)
        q = ease((t - 1.4) / 0.5)
        paste(fr, T(s.r["kicker"], font("inter_b", 44), s.p["ink"]), 90, 1160 + (1 - q) * 30, a * q)
    def points(s, fr, t, a, dur):
        d = ImageDraw.Draw(fr); d.rectangle((0, 0, W, 470), fill=s.p["acc"] + (int(255 * a),))
        f = fit("archivo", [s.r["title"]], 900, 80); paste(fr, T(s.r["title"], f, s.p["acc_ink"]), 90, 330, a)
        for i, pt in enumerate(s.r["pts"]):
            q = ease((t - 0.5 - i * 0.9) / 0.45); y = 600 + i * 210
            paste(fr, T(f"{i+1:02d}", font("archivo", 110), s.p["acc"]), 90, y + (1 - q) * 40, a * q)
            for j, ln in enumerate(wrap(pt, font("inter_b", 54), 680)):
                paste(fr, T(ln, font("inter_b", 54), s.p["ink"]), 300 + (1 - q) * 60, y + 22 + j * 66, a * q)
            if q > 0: d.line((300, y + 175, 300 + 680 * q, y + 175), fill=s.p["ink"] + (int(60 * a),), width=3)
    def offer(s, fr, t, a, dur):
        d = ImageDraw.Draw(fr); hgt = int(H * ease(t / 0.5)); d.rectangle((0, H - hgt, W, H), fill=s.p["acc"] + (int(255 * a),))
        lab, txt, sub = s.r["offer"]; q = ease((t - 0.4) / 0.5)
        f = fit("archivo", [lab], 900, 110); paste(fr, T(lab, f, s.p["acc_ink"]), 90, 600 + (1 - q) * 40, a * q)
        for j, ln in enumerate(wrap(txt, font("inter_b", 60), 900)):
            paste(fr, T(ln, font("inter_b", 60), s.p["acc_ink"]), 90, 780 + j * 76, a * ease((t - 0.7) / 0.5))
        paste(fr, T(sub, font("inter_m", 44), s.p["acc_ink"]), 90, 1060, a * ease((t - 1.1) / 0.5) * 0.85)

class Chat(Base):  # messaging conversation
    cta_variant = "card"; follow_variant = "pills"; follow_q = "Share this with someone abroad"
    def setup(s):
        s.f_head = ("fira_b",); s.f_body = "fira_r"
        s.dots = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(s.dots)
        for y in range(0, H, 60):
            for x in range(30 if (y // 60) % 2 else 0, W, 60): d.ellipse((x, y, x + 6, y + 6), fill=s.p["ink"] + (22,))
    def bg(s, t):
        fr = Image.new("RGBA", (W, H), s.p["bg"] + (255,)); fr.alpha_composite(s.dots)
        d = ImageDraw.Draw(fr); d.rectangle((0, 0, W, 300), fill=s.p["acc"])
        d.ellipse((60, 170, 160, 270), fill=s.p["acc_ink"])
        ini = "".join(w[0] for w in s.r["brand"].split()[:2]); im = T(ini, font("fira_b", 44), s.p["acc"])
        fr.alpha_composite(im, (110 - im.width // 2, 220 - im.height // 2))
        fr.alpha_composite(T(s.r["brand"], font("fira_b", 46), s.p["acc_ink"]), (190, 172))
        fr.alpha_composite(T("online · replies fast", font("fira_r", 32), s.p["acc_ink"]), (190, 230))
        return fr
    def bubble(s, txt, mine, f):
        lines = wrap(txt, f, 640); lh = int(f.size * 1.3)
        w = int(max(f.getlength(l) for l in lines)) + 80; h = lh * len(lines) + 56
        col = s.p["acc"] if mine else (255, 255, 255); ink = s.p["acc_ink"] if mine else s.p["ink"]
        b = rr((w, h), 36, col + (255,))
        for j, l in enumerate(lines): b.alpha_composite(T(l, f, ink), (40, 24 + j * lh))
        return b
    def convo(s, fr, t, a, msgs):
        y = 380; f = font("fira_m", 50)
        for k, (txt, mine, at) in enumerate(msgs):
            if t < at:
                if k > 0 and mine and t > at - 0.9:  # typing dots
                    d = ImageDraw.Draw(fr)
                    for j in range(3):
                        o = 8 * math.sin(t * 10 - j)
                        d.ellipse((W - 230 + j * 50, y + 30 + o, W - 200 + j * 50, y + 60 + o), fill=s.p["acc"] + (int(200 * a),))
                break
            b = s.bubble(txt, mine, f); q = eback((t - at) / 0.35)
            sc = 0.6 + 0.4 * clamp(q); bb = b.resize((max(1, int(b.width * sc)), max(1, int(b.height * sc))))
            x = (W - 70 - bb.width) if mine else 70
            paste(fr, bb, x, y, a * clamp(q)); y += b.height + 30
    def hook(s, fr, t, a, dur):
        s.convo(fr, t, a, [(s.r["ask"], False, 0.3)] + [(s.r["reply"], True, 2.2)])
    def points(s, fr, t, a, dur):
        msgs = [(s.r["ask"], False, -9), (s.r["reply"], True, -9)] + [(p, True, 0.6 + i * 1.3) for i, p in enumerate(s.r["pts"])]
        s.convo(fr, t, a, msgs)

class Timeline(Base):  # vertical step line
    cta_variant = "left"; follow_variant = "pills"
    def setup(s):
        s.f_head = ("mont", "Bold") if s.r.get("tl_font") == "mont" else ("pop_b",); s.f_body = "inter_m"
    def hf(s, size): return font(s.f_head[0], size, s.f_head[1] if len(s.f_head) > 1 else None)
    def bg(s, t):
        fr = Image.new("RGBA", (W, H), s.p["bg"] + (255,)); d = ImageDraw.Draw(fr)
        for i in range(6):
            y = (i * 380 + t * 40) % (H + 200) - 100
            d.line((0, y, W, y - 300), fill=s.p["mut"] + (255,), width=2)
        return fr
    def hook(s, fr, t, a, dur):
        lines = s.r["hook_lines"]; f = fit(s.f_head[0], lines, 900, 120, s.f_head[1] if len(s.f_head) > 1 else None)
        for i, ln in enumerate(lines):
            q = ease((t - 0.2 - i * 0.35) / 0.5)
            col = s.p["acc"] if i == len(lines) - 1 else s.p["ink"]
            im = T(ln, f, col); paste(fr, im, (W - im.width) / 2, 760 + i * f.size * 1.25 + (1 - q) * 50, a * q)
    def points(s, fr, t, a, dur):
        paste(fr, T(s.r["title"], fit(s.f_head[0], [s.r["title"]], 900, 72, s.f_head[1] if len(s.f_head) > 1 else None), s.p["ink"]), 90, 380, a * ease(t / 0.4))
        n = len(s.r["pts"]); x = 160; y0 = 560; gap = 250
        d = ImageDraw.Draw(fr); total = (n - 1) * gap
        prog = clamp((t - 0.4) / (1.4 * n)); d.line((x, y0, x, y0 + total), fill=s.p["mut"] + (int(255 * a),), width=10)
        d.line((x, y0, x, y0 + total * prog), fill=s.p["acc"] + (int(255 * a),), width=10)
        for i, pt in enumerate(s.r["pts"]):
            y = y0 + i * gap; on = prog * (n - 1) >= i - 0.02 if n > 1 else prog > 0
            r_ = 34; d.ellipse((x - r_, y - r_, x + r_, y + r_), fill=(s.p["acc"] if on else s.p["bg"]) + (int(255 * a),), outline=s.p["acc"] + (int(255 * a),), width=6)
            q = ease((t - 0.4 - i * 1.4 * (n - 1) / max(1, n - 1) * (n / n)) / 0.5) if on else 0
            paste(fr, T(f"Step {i+1}", font("inter_b", 36), s.p["acc"]), x + 80, y - 60, a * q)
            for j, ln in enumerate(wrap(pt, s.hf(54), 760)):
                paste(fr, T(ln, s.hf(54), s.p["ink"]), x + 80, y - 14 + j * 64, a * q)

class Words(Base):  # kinetic words + full-screen numbers
    cta_variant = "pill"; follow_variant = "grid"
    def setup(s):
        s.f_head = (s.r.get("wfont", "archivo"),); s.f_body = "inter_m"; s.cols = [rgb(c) for c in s.r["flash"]]
    def bg(s, t):
        return Image.new("RGBA", (W, H), s.p["bg"] + (255,))
    def hook(s, fr, t, a, dur):
        words = " ".join(s.r["hook_lines"]).split(); per = 2.8 / len(words)
        k = min(len(words), int(t / per) + 1)
        d = ImageDraw.Draw(fr); d.rectangle((0, 0, W, H), fill=s.cols[(k - 1) % len(s.cols)] + (int(255 * a),))
        f = font(s.f_head[0], 150)
        shown = words[:k]; lines = wrap(" ".join(shown), f, 900)
        f = fit(s.f_head[0], lines, 900, 150); lines = wrap(" ".join(shown), f, 900)
        y = 900 - len(lines) * f.size * 1.15 / 2
        for i, ln in enumerate(lines):
            im = T(ln, f, s.p["flash_ink"])
            last = i == len(lines) - 1; q = eback((t - (k - 1) * per) / 0.25) if last else 1
            sc = 1.25 - 0.25 * clamp(q) if last else 1
            if sc != 1: im = im.resize((int(im.width * sc), int(im.height * sc)))
            paste(fr, im, (W - im.width) / 2, y + i * f.size * 1.15, a)
    def points(s, fr, t, a, dur):
        n = len(s.r["pts"]); seg = (dur - 0.4) / n; i = min(n - 1, int(t / seg)); lt = t - i * seg
        d = ImageDraw.Draw(fr); d.rectangle((0, 0, W, H), fill=s.cols[i % len(s.cols)] + (int(255 * a),))
        q = eback(lt / 0.4); fa = a * clamp(min(lt / 0.2, (seg - lt) / 0.2))
        num = T(str(i + 1), font(s.f_head[0], 520), s.p["flash_ink"]); sc = 0.5 + 0.5 * clamp(q)
        nm = num.resize((max(1, int(num.width * sc)), max(1, int(num.height * sc))))
        paste(fr, nm, (W - nm.width) / 2, 360 + (num.height - nm.height) / 2, fa * 0.9)
        f = fit(s.f_head[0], wrap(s.r["pts"][i], font(s.f_head[0], 84), 900), 900, 84)
        for j, ln in enumerate(wrap(s.r["pts"][i], f, 900)):
            im = T(ln, f, s.p["flash_ink"]); paste(fr, im, (W - im.width) / 2, 1020 + j * f.size * 1.2 + (1 - ease(lt / 0.4)) * 40, fa)
        im = T(s.r["title"], font("inter_b", 40), s.p["flash_ink"]); paste(fr, im, (W - im.width) / 2, 300, fa * 0.8)

class Ledger(Base):  # ruled paper, serif, rubber stamp
    cta_variant = "left"; follow_variant = "row"; follow_q = "Useful? Pass it on."
    def setup(s):
        s.f_head = ("crim_b",); s.f_body = "crim_r"
        s.paper = Image.new("RGBA", (W, H), s.p["bg"] + (255,)); d = ImageDraw.Draw(s.paper)
        for y in range(240, H, 76): d.line((0, y, W, y), fill=(150, 180, 220, 140), width=2)
        d.line((140, 0, 140, H), fill=(214, 90, 90, 160), width=3)
    def bg(s, t): return s.paper.copy()
    def hook(s, fr, t, a, dur):
        txt = " ".join(s.r["hook_lines"]); f = font("crim_b", 110); lines = wrap(txt, f, 820)
        chars = int(t * 22); y = 620
        for ln in lines:
            vis = ln[:max(0, chars)]; chars -= len(ln) + 1
            if vis: paste(fr, T(vis, f, s.p["ink"]), 180, y, a)
            y += 152
        if int(t * 2) % 2 == 0: ImageDraw.Draw(fr).rectangle((180, y - 152 + 20, 186, y - 40), fill=s.p["ink"] + (int(200 * a),))
        q = ease((t - 2.6) / 0.5)
        paste(fr, T(s.r["kicker"], font("crim_i", 56), s.p["acc"]), 180, y + 20, a * q)
    def points(s, fr, t, a, dur):
        paste(fr, T(s.r["title"], font("crim_b", 84), s.p["ink"]), 180, 470, a * ease(t / 0.4))
        d = ImageDraw.Draw(fr)
        for i, pt in enumerate(s.r["pts"]):
            y = 680 + i * 228; q = clamp((t - 0.5 - i * 1.0) / 0.4)
            paste(fr, T(pt, fit("crim_r", [pt], 720, 72), s.p["ink"]), 290, y, a * ease(q * 2))
            p1, p2, p3 = (190, y + 50), (215, y + 80), (262, y + 18)
            if q > 0: d.line([p1, (p1[0] + (p2[0] - p1[0]) * min(1, q * 2), p1[1] + (p2[1] - p1[1]) * min(1, q * 2))], fill=s.p["acc"] + (int(255 * a),), width=9)
            if q > 0.5: d.line([p2, (p2[0] + (p3[0] - p2[0]) * (q * 2 - 1), p2[1] + (p3[1] - p2[1]) * (q * 2 - 1))], fill=s.p["acc"] + (int(255 * a),), width=9)
    def offer(s, fr, t, a, dur):
        lab, txt, sub = s.r["offer"]
        for j, ln in enumerate(wrap(txt, font("crim_b", 84), 820)):
            paste(fr, T(ln, font("crim_b", 84), s.p["ink"]), 180, 560 + j * 106, a * ease(t / 0.4))
        q = clamp((t - 0.6) / 0.25); st = Image.new("RGBA", (720, 220), (0, 0, 0, 0)); d = ImageDraw.Draw(st)
        d.rounded_rectangle((6, 6, 714, 214), 20, outline=s.p["acc"] + (230,), width=12)
        im = T(lab, fit("crim_b", [lab], 640, 110), s.p["acc"] + (230,)); st.alpha_composite(im, ((720 - im.width) // 2, (220 - im.height) // 2))
        if q > 0:
            sc = 1.8 - 0.8 * q; im2 = st.resize((int(720 * sc), int(220 * sc))).rotate(-8, expand=True, resample=Image.BICUBIC)
            paste(fr, im2, 540 - im2.width / 2, 1070 - im2.height / 2, a * q)
        paste(fr, T(sub, font("crim_i", 56), s.p["ink"]), 180, 1270, a * ease((t - 1.2) / 0.5))

class Editorial(Base):  # magazine layout
    cta_variant = "left"; follow_variant = "pills"; follow_q = "Worth sharing with a business owner?"
    def setup(s): s.f_head = ("lora", "Bold"); s.f_body = "inter_m"
    def bg(s, t):
        fr = Image.new("RGBA", (W, H), s.p["bg"] + (255,)); d = ImageDraw.Draw(fr)
        d.line((90, 300, 990, 300), fill=s.p["ink"], width=3); d.line((90, 1500, 990, 1500), fill=s.p["ink"], width=3)
        fr.alpha_composite(T(s.r["kicker"].upper(), font("inter_b", 30), s.p["ink"]), (90, 240))
        fr.alpha_composite(T(s.r["brand"].upper(), font("inter_b", 30), s.p["acc"]), (90, 1520))
        return fr
    def hook(s, fr, t, a, dur):
        f = font("lora_i", 130, "Bold"); lines = s.r["hook_lines"]
        f = fit("lora_i", lines, 900, 140, "Bold")
        for i, ln in enumerate(lines):
            q = ease((t - 0.3 - i * 0.35) / 0.6)
            paste(fr, T(ln, f, s.p["acc"] if i == len(lines) - 1 else s.p["ink"]), 90, 560 + i * f.size * 1.2 + (1 - q) * 30, a * q)
        d = ImageDraw.Draw(fr); ln = int(900 * ease((t - 1.6) / 0.8))
        if ln > 0: d.line((90, 1200, 90 + ln, 1200), fill=s.p["acc"] + (int(255 * a),), width=6)
    def points(s, fr, t, a, dur):
        paste(fr, T(s.r["title"], font("lora", 76, "Bold"), s.p["ink"]), 90, 400, a * ease(t / 0.4))
        d = ImageDraw.Draw(fr)
        for i, pt in enumerate(s.r["pts"]):
            y = 600 + i * 250; q = ease((t - 0.5 - i * 1.0) / 0.5)
            paste(fr, T(f"{i+1}.", font("lora_i", 110, "Bold"), s.p["acc"]), 90, y - 20, a * q)
            paste(fr, T(pt, fit("lora", [pt], 720, 68, "SemiBold"), s.p["ink"]), 240, y + 20 + (1 - q) * 20, a * q)
            if q > 0: d.line((90, y + 190, 90 + 900 * q, y + 190), fill=s.p["ink"] + (int(70 * a),), width=2)

class Viewfinder(Base):  # CCTV camera HUD
    cta_variant = "pill"; follow_variant = "grid"; follow_q = "Know a shop that needs this?"
    def setup(s):
        s.f_head = ("fira_b",); s.f_body = "mono"
        random.seed(3); s.noise = []
        for k in range(4):
            im = Image.effect_noise((W // 4, H // 4), 40).convert("L").resize((W, H))
            n = Image.new("RGBA", (W, H), (255, 255, 255, 0)); n.putalpha(im.point(lambda v: int(v * 0.10))); s.noise.append(n)
        s.scan = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(s.scan)
        for y in range(0, H, 6): d.line((0, y, W, y), fill=(0, 0, 0, 50))
    def bg(s, t):
        fr = Image.new("RGBA", (W, H), s.p["bg"] + (255,)); fr.alpha_composite(s.noise[int(t * 12) % 4]); return fr
    def overlay(s, fr, t):
        fr.alpha_composite(s.scan); d = ImageDraw.Draw(fr); c = s.p["ink"] + (230,); L = 110
        for (x, y, dx, dy) in [(60, 120, 1, 1), (W - 60, 120, -1, 1), (60, H - 120, 1, -1), (W - 60, H - 120, -1, -1)]:
            d.line((x, y, x + dx * L, y), fill=c, width=8); d.line((x, y, x, y + dy * L), fill=c, width=8)
        if int(t * 2) % 2 == 0: d.ellipse((100, 170, 140, 210), fill=(230, 40, 40, 255))
        fr.alpha_composite(T("REC", font("mono_b", 44), s.p["ink"]), (155, 165))
        sec = int(t); fr.alpha_composite(T(f"CAM 01  10:15:{sec:02d}", font("mono_b", 40), s.p["ink"]), (W - 520, 168))
    def hook(s, fr, t, a, dur):
        f = fit("fira_b", s.r["hook_lines"], 860, 130)
        for i, ln in enumerate(s.r["hook_lines"]):
            q = clamp((t - 0.3 - i * 0.4) / 0.15); jit = (1 - q) * random.uniform(-20, 20)
            im = T(ln, f, s.p["acc"] if i == len(s.r["hook_lines"]) - 1 else s.p["ink"]); paste(fr, im, (W - im.width) / 2 + jit, 780 + i * f.size * 1.25, a * q)
    def points(s, fr, t, a, dur):
        paste(fr, T("// " + s.r["title"].upper(), font("mono_b", 46), s.p["acc"]), 110, 420, a * ease(t / 0.4))
        d = ImageDraw.Draw(fr)
        for i, pt in enumerate(s.r["pts"]):
            y = 580 + i * 220; q = ease((t - 0.5 - i * 1.0) / 0.4)
            if q > 0:
                d.rectangle((110, y, 110 + int(860 * q), y + 160), outline=s.p["acc"] + (int(255 * a),), width=4)
                paste(fr, T(f"[{i+1}] DETECTED", font("mono_b", 34), s.p["acc"]), 140, y + 16, a * q)
                paste(fr, T(pt, fit("fira_b", [pt], 800, 58), s.p["ink"]), 140, y + 64, a * q)

class Blueprint(Base):  # floor plan line drawing
    cta_variant = "card"; follow_variant = "row"; follow_q = "Moving office soon? Share this."
    def setup(s):
        s.f_head = ("fira_b",); s.f_body = "mono"
        s.grid = Image.new("RGBA", (W, H), s.p["bg"] + (255,)); d = ImageDraw.Draw(s.grid)
        for x in range(0, W, 40): d.line((x, 0, x, H), fill=s.p["mut"] + (255 if x % 200 == 0 else 120,), width=2 if x % 200 == 0 else 1)
        for y in range(0, H, 40): d.line((0, y, W, y), fill=s.p["mut"] + (255 if y % 200 == 0 else 120,), width=2 if y % 200 == 0 else 1)
        s.walls = [((140, 1180), (940, 1180)), ((940, 1180), (940, 1700)), ((940, 1700), (140, 1700)), ((140, 1700), (140, 1180)),
                  ((520, 1180), (520, 1460)), ((520, 1560), (520, 1700)), ((140, 1440), (380, 1440)), ((700, 1440), (940, 1440))]
    def bg(s, t): return s.grid.copy()
    def plan(s, fr, k, a):
        d = ImageDraw.Draw(fr); tot = len(s.walls) * k
        for i, (p1, p2) in enumerate(s.walls):
            f = clamp(tot - i)
            if f > 0: d.line((p1, (p1[0] + (p2[0] - p1[0]) * f, p1[1] + (p2[1] - p1[1]) * f)), fill=s.p["ink"] + (int(255 * a),), width=8)
    def hook(s, fr, t, a, dur):
        f = fit("fira_b", s.r["hook_lines"], 880, 120)
        for i, ln in enumerate(s.r["hook_lines"]):
            q = ease((t - 0.2 - i * 0.3) / 0.5)
            paste(fr, T(ln, f, s.p["acc"] if i == 1 else s.p["ink"]), 100, 440 + i * f.size * 1.2 + (1 - q) * 30, a * q)
        s.plan(fr, ease((t - 0.5) / 3.0), a)
        paste(fr, T("FLOOR PLAN · REV A", font("mono_b", 34), s.p["ink"]), 140, 1120, a * ease((t - 1) / 0.5))
    def points(s, fr, t, a, dur):
        s.plan(fr, 1, a * 0.5)
        paste(fr, T(s.r["title"], font("fira_b", 72), s.p["ink"]), 100, 380, a * ease(t / 0.4))
        for i, pt in enumerate(s.r["pts"]):
            y = 540 + i * 170; q = ease((t - 0.5 - i * 0.9) / 0.4)
            d = ImageDraw.Draw(fr); d.rectangle((100, y + 20, 140, y + 60), fill=s.p["acc"] + (int(255 * a * q),))
            paste(fr, T(pt, fit("fira_b", [pt], 800, 58), s.p["ink"]), 170, y + 6 + (1 - q) * 20, a * q)

class Terminal(Base):  # command line typing
    cta_variant = "left"; follow_variant = "row"; follow_q = "Protect a friend's business. Share."
    def setup(s): s.f_head = ("mono_b",); s.f_body = "mono"
    def bg(s, t):
        fr = Image.new("RGBA", (W, H), s.p["bg"] + (255,)); d = ImageDraw.Draw(fr)
        d.rounded_rectangle((50, 140, W - 50, 240), 20, fill=s.p["mut"])
        for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]): d.ellipse((90 + i * 60, 172, 126 + i * 60, 208), fill=c)
        fr.alpha_composite(T("jamp@security:~", font("mono_b", 36), s.p["ink"]), (330, 168)); return fr
    def typed(s, fr, lines, t, a, y0=360, cps=30, f=None):
        f = f or font("mono_b", 62); chars = int(t * cps); y = y0; cur = None
        for txt, col in lines:
            for ln in (wrap(txt, f, 940) if txt else [""]):
                vis = ln[:max(0, chars)]; chars -= len(ln) + 1
                if vis: paste(fr, T(vis, f, col), 70, y, a)
                if chars < 0 and cur is None: cur = (70 + f.getlength(vis), y)
                y += int(f.size * 1.35)
        if cur and int(t * 3) % 2 == 0: ImageDraw.Draw(fr).rectangle((cur[0] + 6, cur[1] + 8, cur[0] + 36, cur[1] + f.size + 6), fill=s.p["acc"] + (int(255 * a),))
    def hook(s, fr, t, a, dur):
        L = [("$ ./scan --security", s.p["mut2"]), ("", s.p["ink"])] + [(x, s.p["acc"] if i == len(s.r["hook_lines"]) - 1 else s.p["ink"]) for i, x in enumerate(s.r["hook_lines"])]
        s.typed(fr, L, t, a, cps=26, f=font("mono_b", 76))
    def points(s, fr, t, a, dur):
        L = [("$ ./protect --all", s.p["mut2"]), ("", s.p["ink"])]
        for p_ in s.r["pts"]: L += [("[ OK ] " + p_, s.p["acc"]), ("", s.p["ink"])]
        s.typed(fr, L, t, a, cps=22)

STYLES = dict(ticker=Ticker, cards=Cards, split=Split, chat=Chat, timeline=Timeline, words=Words, ledger=Ledger,
              editorial=Editorial, viewfinder=Viewfinder, blueprint=Blueprint, terminal=Terminal)

RE = dict(word="PLOT", area="Plots, villas and land in Hoskote")
AS = dict(word="GST", area="Mahadevapura + 10 km · Whitefield · KR Puram · Hoodi")
IT = dict(word="IT", area="Mahadevapura + 10 km · Whitefield · KR Puram · Hoodi")
REELS = [
 dict(RE, id="RE01_Next_Whitefield", style="ticker", brand="JAMP Real Estate",
      pal=dict(bg="#FFF6E5", ink="#1B3A2A", acc="#F08A24", acc_ink="#FFFFFF"),
      ticker="HOSKOTE", ticker2="EAST BANGALORE IS GROWING", hook_lines=["Hoskote is", "the next", "Whitefield"],
      title="Why buyers look east", pts=["Close to Whitefield", "Fast-growing area", "Plots, villas, land"],
      offer=("BOOK A SITE VISIT", "See Hoskote plots and villas with us", "Clear fees, quoted upfront."),
      cap="Hoskote is the next Whitefield. Are you in?"),
 dict(RE, id="RE02_Four_Papers", style="cards", brand="JAMP Real Estate",
      pal=dict(g1="#0F5E4A", g2="#7BC4A4", ink="#123A30", acc="#0F5E4A", acc_ink="#FFFFFF", bg="#E8F4EE", card="#FFFFFF"),
      kicker="BEFORE YOU PAY A RUPEE", hook_lines=["Don't buy a plot without checking these 4 papers"],
      title="Check these first", pts=["Khata", "Title deed", "Encumbrance certificate", "Land conversion order"],
      offer=("DOCUMENT VERIFICATION", "Every paper checked before you pay", "Fixed fee, quoted upfront."),
      cap="Don't buy a plot without checking these 4 papers."),
 dict(RE, id="RE03_Selling_Land", style="split", brand="JAMP Real Estate",
      pal=dict(bg="#F4F1EA", ink="#2B2118", acc="#7A3E1D", acc_ink="#FFF4E8"),
      kicker="Landowners in Hoskote, this is for you.", hook_lines=["Selling", "land in", "Hoskote?"],
      title="We make it simple", pts=["The right price", "Genuine, verified buyers", "Paperwork handled end to end"],
      offer=("GET A VALUATION", "Know the right price for your land", "Professional service at a fair fee."),
      cap="Selling land in Hoskote? We make it simple."),
 dict(RE, id="RE04_Whitefield_Buyers", style="chat", brand="JAMP Real Estate",
      pal=dict(bg="#EAF2F8", ink="#14263A", acc="#1F7A5C", acc_ink="#FFFFFF", card="#FFFFFF", card_ink="#14263A"),
      ask="I work in Whitefield. Is a plot in Hoskote a good idea?", reply="It's closer than you think. Here's how we help:",
      follow_q="Know someone looking for a plot?",
      pts=["Plots near Old Madras Road", "Every document verified", "Help with home loan paperwork", "Weekend site visits"],
      title="", offer=("BOOK A SITE VISIT", "Weekend site visits from Whitefield and KR Puram", "Clear fees, quoted upfront."),
      cap="Working in Whitefield? Your plot in Hoskote is closer than you think."),
 dict(RE, id="RE05_Three_Options", style="timeline", brand="JAMP Real Estate", tl_font="mont",
      pal=dict(bg="#13261F", ink="#F2F7F4", acc="#F5B83D", acc_ink="#13261F", mut="#24453A"),
      hook_lines=["Your budget.", "3 options.", "Today."],
      title="How it works", pts=["Send your budget on WhatsApp", "Get 3 options with photos & location", "Visit the ones you like"],
      offer=("SEND YOUR BUDGET", "Get 3 matched options today", "Professional service. Clear fees."),
      cap="Your budget. 3 options. Today."),
 dict(AS, id="AS01_GST_Notice", style="chat", brand="JAMP Associates",
      pal=dict(bg="#FFF4F0", ink="#3A1A14", acc="#C2410C", acc_ink="#FFFFFF", card="#FFFFFF", card_ink="#3A1A14"),
      ask="I just got a GST notice. What do I do now?", reply="Don't panic. We handle it:", follow_q="Know a business owner who needs this?",
      pts=["Read and explain the notice", "Check your records", "Draft the reply", "File it on time"],
      title="", offer=("TALK TO AN EXPERT", "GST notice replies handled by professionals", "Clear fees, quoted upfront."),
      cap="Got a GST notice? Don't panic."),
 dict(AS, id="AS02_Input_Credit", style="words", brand="JAMP Associates", wfont="archivo",
      pal=dict(bg="#101828", ink="#FFFFFF", acc="#FACC15", acc_ink="#101828", flash_ink="#FFFFFF"),
      flash=["#1D4ED8", "#0F766E", "#7C3AED"],
      hook_lines=["Missed input tax credit is money lost"],
      title="ARE YOU CLAIMING IT ALL?", pts=["Purchases matched with returns", "Mismatches found early", "Credit claimed on time"],
      offer=("BOOK A GST REVIEW", "We check your last 3 returns for lost credit", "Fixed fee, quoted upfront."),
      cap="Missed input tax credit is money lost."),
 dict(AS, id="AS03_Books_Ready", style="ledger", brand="JAMP Associates",
      pal=dict(bg="#FBF8EF", ink="#1E2A44", acc="#B42318", acc_ink="#FFFFFF"),
      hook_lines=["Your books, ready every month."], kicker="No year-end panic.",
      title="Every month, we do", pts=["Bookkeeping", "GST and TDS filings", "Payroll and statutory dues"],
      offer=("MONTHLY PLAN", "Bookkeeping, GST and payroll on one monthly plan", "One clear monthly fee."),
      cap="Your books, ready every month."),
 dict(AS, id="AS04_Audit_Season", style="editorial", brand="JAMP Associates",
      pal=dict(bg="#F7F3EE", ink="#2A1E1A", acc="#7F1D1D", acc_ink="#FFFFFF"),
      kicker="For business owners", hook_lines=["Audit season,", "without", "the stress."],
      title="What we take off your desk", pts=["Statutory audit", "Tax audit", "ROC and annual filings"],
      offer=("BOOK YOUR AUDIT", "Statutory, tax audit and ROC filings", "Fees agreed before we start."),
      cap="Audit season, without the stress."),
 dict(AS, id="AS05_New_Business", style="split", brand="JAMP Associates",
      pal=dict(bg="#EEF4FF", ink="#0B1F44", acc="#1E40AF", acc_ink="#FFFFFF"),
      kicker="Starting a shop or firm near Mahadevapura?", hook_lines=["New business?", "Get GST-ready", "from day one."],
      follow_q="Know someone starting a business?",
      title="We set you up", pts=["GST registration", "Udyam (MSME) registration", "Books and filings from day one"],
      offer=("START RIGHT", "Registrations and monthly compliance in one place", "Clear fees, quoted upfront."),
      cap="New business near Mahadevapura? Get GST-ready from day one."),
 dict(IT, id="IT01_Slow_Laptop", style="words", brand="JAMP Technologies", wfont="anton",
      pal=dict(bg="#111111", ink="#FFFFFF", acc="#22D3EE", acc_ink="#0A0A0A", flash_ink="#FFFFFF"),
      flash=["#E11D48", "#111111", "#0891B2"],
      hook_lines=["Laptop slow? Don't buy a new one yet"],
      title="WE FIX IT FOR YOU", pts=["Doorstep service", "Pickup and drop", "Upgrades that cost far less"],
      offer=("BOOK A SERVICE", "Doorstep laptop repair and upgrades", "Honest quote before any work."),
      cap="Laptop slow? Don't buy a new one yet."),
 dict(IT, id="IT02_Backup", style="timeline", brand="JAMP Technologies",
      pal=dict(bg="#F5F3FF", ink="#1E1B4B", acc="#6D28D9", acc_ink="#FFFFFF", mut="#DDD6FE"),
      hook_lines=["When did you", "last test", "your backup?"],
      title="Backup, done right", pts=["Automatic daily backups", "One copy kept off-site", "Restores tested every month"],
      offer=("BACKUP SETUP", "Automatic backups, set up and tested", "Clear quote, no surprises."),
      cap="When did you last test your backup?"),
 dict(IT, id="IT03_CCTV", style="viewfinder", brand="JAMP Technologies",
      pal=dict(bg="#0B1410", ink="#E6FFF2", acc="#34D399", acc_ink="#052E1C"),
      hook_lines=["Keep an eye on", "what matters."],
      title="CCTV set up right", pts=["Shops, clinics and offices", "Watch live on your phone", "Installation and service"],
      offer=("GET A CCTV QUOTE", "Site visit, plan and installation", "Quote before installation."),
      cap="Keep an eye on what matters. CCTV for shops, clinics and offices."),
 dict(IT, id="IT04_New_Office", style="blueprint", brand="JAMP Technologies",
      pal=dict(bg="#0E3A6B", ink="#FFFFFF", acc="#FDE047", acc_ink="#0E3A6B", mut="#1D5491", card="#FFFFFF", card_ink="#0E3A6B"),
      hook_lines=["New office?", "One call", "for all your IT."],
      title="Ready on day one", pts=["Cabling and networking", "Wi-Fi and CCTV", "Printers and laptops", "IT security"],
      offer=("OFFICE IT PACKAGE", "Cabling, Wi-Fi, CCTV, printers and security", "One quote. One team."),
      cap="New office? One call for all your IT."),
 dict(IT, id="IT05_Weak_Password", style="terminal", brand="JAMP Technologies",
      pal=dict(bg="#0A0F0A", ink="#D1FAE5", acc="#4ADE80", acc_ink="#052E16", mut="#1F2A1F", mut2="#86EFAC"),
      hook_lines=["One weak password", "can stop your", "whole business."],
      title="", pts=["Strong passwords + 2-step login", "Antivirus and updates", "Firewall and safe Wi-Fi"],
      offer=("SECURITY AUDIT", "Find the weak spots before attackers do", "Fixed fee, quoted upfront."),
      cap="One weak password can stop your whole business."),
]
for r in REELS:
    for k, v in (("card", "#FFFFFF"),):
        r["pal"].setdefault(k, v)

def build(r):
    st = STYLES[r["style"]](r); st.segs = st.timeline(); return st

def render(r, out, music):
    st = build(r); D = st.D; tmp = out[:-4] + ".part.mp4"
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", music, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "160k", "-t", f"{D:.2f}", "-movflags", "+faststart", tmp]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(int(D * FPS)): p.stdin.write(st.frame(i / FPS).tobytes())
    p.stdin.close()
    if p.wait() == 0: os.replace(tmp, out)
    else: raise SystemExit("ffmpeg failed " + r["id"])

if __name__ == "__main__":
    outdir, musicdir = sys.argv[1], sys.argv[2]; args = sys.argv[3:]
    os.makedirs(outdir, exist_ok=True)
    if args and args[0] == "--durations":
        print(" ".join(f"{r['id'][:4]}={build(r).D:.1f}" for r in REELS)); sys.exit()
    if args and args[0] == "--frames":
        ids = args[1:]
        for r in REELS:
            if ids and r["id"] not in ids: continue
            st = build(r); ts = [3.5] + [b - 1.2 for _, a, b in st.segs[1:-1]] + [st.D - 0.8]
            ims = [st.frame(t).resize((270, 480)) for t in ts]
            o = Image.new("RGB", (270 * len(ims), 480))
            for i, im in enumerate(ims): o.paste(im, (i * 270, 0))
            o.save(f"{outdir}/{r['id']}.jpg", quality=85)
        sys.exit()
    for r in REELS:
        if args and r["id"] not in args: continue
        render(r, os.path.join(outdir, f"JAMP_{r['id']}.mp4"), os.path.join(musicdir, r["id"][:4] + ".wav"))
        print("done", r["id"], flush=True)
    json.dump([dict(id=r["id"], business=r["brand"], first_line=r["cap"], offer=r["offer"]) for r in REELS], open(os.path.join(outdir, "reels.json"), "w"), indent=1)
