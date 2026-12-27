"""Motor de pixel art: tela 320x180, sem anti-aliasing, dithering de Bayer, contorno automático de 1 px."""
import math, subprocess
import numpy as np, skia
L, A = 320, 180
B4 = np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]]) / 16 + 1/32
BAYER = np.tile(B4, (A // 4 + 1, L // 4 + 1))[:A, :L]
TINTA = (32, 14, 52)
def C(h): h = h.lstrip("#"); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))
def nova(w=L, h=A): return np.zeros((h, w, 4), np.uint8)

class Pincel:
    """Desenha numa camada RGBA; use como contexto: with Pincel() as p: ...; p.img"""
    def __init__(s, w=L, h=A): s.w, s.h = w, h; s.sf = skia.Surface(w, h); s.c = s.sf.getCanvas()
    def _p(s, cor, larg=0): return skia.Paint(Color=skia.Color(*cor), AntiAlias=False, **(dict(Style=skia.Paint.kStroke_Style, StrokeWidth=larg, StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join) if larg else {}))
    def elipse(s, x, y, rx, ry, cor, larg=0): s.c.drawOval(skia.Rect.MakeLTRB(x - rx, y - ry, x + rx, y + ry), s._p(cor, larg)); return s
    def ret(s, x, y, w, h, cor): s.c.drawRect(skia.Rect.MakeXYWH(round(x), round(y), w, h), s._p(cor)); return s
    def poli(s, pts, cor, larg=0): s.c.drawPath(skia.Path.Polygon([skia.Point(*p) for p in pts], not larg), s._p(cor, larg)); return s
    def curva(s, a, m, b, cor, larg=3): p = skia.Path(); p.moveTo(*a); p.quadTo(*m, *b); s.c.drawPath(p, s._p(cor, larg)); return s
    def arco(s, x, y, rx, ry, ini, ang, cor, larg=1): s.c.drawArc(skia.Rect.MakeLTRB(x - rx, y - ry, x + rx, y + ry), ini, ang, False, s._p(cor, larg)); return s
    @property
    def img(s): return s.sf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)

def contorno(im, cor=TINTA):
    a = im[..., 3] > 0; d = a.copy(); d[1:] |= a[:-1]; d[:-1] |= a[1:]; d[:, 1:] |= a[:, :-1]; d[:, :-1] |= a[:, 1:]
    o = im.copy(); o[d & ~a] = (*cor, 255); return o
def colar(tela, im, x=0, y=0):
    x, y = round(x), round(y); h, w = im.shape[:2]; X0, Y0, X1, Y1 = max(0, x), max(0, y), min(tela.shape[1], x + w), min(tela.shape[0], y + h)
    if X0 >= X1 or Y0 >= Y1: return tela
    r = im[Y0 - y:Y1 - y, X0 - x:X1 - x]; m = r[..., 3] > 127; tela[Y0:Y1, X0:X1][m] = r[m]; return tela
def repetir(tela, im, desl, y=0):
    w = im.shape[1]; x = -(round(desl) % w)
    while x < tela.shape[1]: colar(tela, im, x, y); x += w
def degrade(cores, h=A, w=L):
    """Faixas verticais com pontilhado: só cores da paleta, nada de meio-tom liso."""
    n = len(cores) - 1; t = np.linspace(0, n - 1e-6, h)[:, None]; i = np.floor(t).astype(int); by = np.tile(B4, (h // 4 + 1, w // 4 + 1))[:h, :w]
    k = np.clip(i + ((t - i) > by), 0, n); o = np.zeros((h, w, 4), np.uint8); o[..., :3] = np.array(cores)[k]; o[..., 3] = 255; return o
def brilho(tela, x, y, r, cor, f=.55):
    yy, xx = np.mgrid[:A, :L]; d = 1 - np.hypot(xx - x, yy - y) / r
    for lim, k in ((0, f * .45), (.45, f)): m = d > lim + BAYER * .45; tela[m, :3] = (tela[m, :3] * (1 - k) + np.array(cor) * k).astype(np.uint8)
def iris(tela, x, y, r, cor=TINTA):
    yy, xx = np.mgrid[:A, :L]; tela[np.hypot(xx - x, yy - y) > r] = (*cor, 255)

def texto(t, tam=12, cor=(255, 255, 255), borda=TINTA, escala=1, fonte="DejaVu Sans", cor2=None):
    f = skia.Font(skia.Typeface(fonte, skia.FontStyle.Bold()), tam); f.setEdging(skia.Font.Edging.kAlias); w = int(f.measureText(t)) + 4; h = int(tam * 1.4) + 4
    s = skia.Surface(w, h); s.getCanvas().drawString(t, 2, tam + 1, f, skia.Paint(Color=skia.Color(*cor), AntiAlias=False)); im = s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType); im[im[..., 3] < 128] = 0
    if cor2: a = im[..., 3] > 0; ys = np.where(a.any(1))[0]; mid = (ys[0] + ys[-1]) // 2; low = a.copy(); low[:mid] = False; im[low] = (*cor2, 255)
    im = im.repeat(escala, 0).repeat(escala, 1); im = np.pad(im, ((2, 3), (2, 2), (0, 0)))
    if borda: im = contorno(contorno(im, borda), borda)
    return im
def centrar(tela, im, y, x=None): colar(tela, im, (L if x is None else 2 * x) / 2 - im.shape[1] / 2, y)

class Video:
    """Grava quadros RGBA ampliados por vizinho mais próximo."""
    def __init__(s, arq, fps=12, escala=6):
        s.n = 0; s.p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{L}x{A}", "-r", str(fps), "-i", "-", "-vf", f"scale={L*escala}:{A*escala}:flags=neighbor", "-r", "24", "-c:v", "libx264", "-crf", "14", "-preset", "fast", "-pix_fmt", "yuv420p", str(arq)], stdin=subprocess.PIPE)
    def quadro(s, t): s.p.stdin.write(t.tobytes()); s.n += 1
    def fim(s): s.p.stdin.close(); assert s.p.wait() == 0
