"""Curta em pixel art, linguagem de desenho antigo. .venv/bin/python serie/pixel/curta.py [previa]"""
import math, pathlib, random, subprocess, sys
RZ = pathlib.Path(__file__).resolve().parents[2]; sys.path.insert(0, str(RZ / "lib"))
import numpy as np, som
from pixel import *
S, COS, PI = math.sin, math.cos, math.pi
BT = 6                                    # 1 tempo = 6 desenhos (120 bpm a 12 fps)
ROXO, ROXO_E, ROXO_C, OURO, PELE, RUBRO, CABELO, CAB_C, BOTA, BR = map(C, ("7b2ff7", "4c12b3", "a86bff", "ffc72e", "ffd0a6", "ff7f8a", "d8431f", "ff7a33", "6b2f1c", "ffffff"))
CIANO, CIANO_E, ROSA, ROSA_E, AMAR, VIOL = map(C, ("4df3ff", "12a5e8", "ff5fa8", "d42b86", "ffe45c", "c13bff"))
def quique(f, a=3): return a * abs(S(PI * f / BT))          # pulsa no tempo da música
def smooth(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)

def luma(tela, x, y, f, pes=((-5, 0), (5, 0)), maos=((-17, -28), (17, -28)), bob=0, olhar=(1, 0), pisca=False, boca="sorriso", chap=0, capa=0, vira=1, sq=0, tremor=0):
    p = Pincel(); X = x + (tremor and (-1) ** f); hy = y - 21 + bob; o = lambda dx, dy: (X + dx * vira, hy + dy)
    # capa
    p.poli([o(-4, -17), o(3, -17), o(-12 - capa * .4, 4), o(-20 - capa, 6 + S(f * 1.1) * 2), o(-15 - capa * .8, -4)], ROSA_E)
    # pernas de mangueira
    for i, (dx, dy) in enumerate(pes):
        q = o(-3 + 6 * i, -1); a = (X + dx * vira, y + dy - 4); dob = max(0, 20 - math.dist(q, a)) * .8 + 1
        p.curva(q, ((q[0] + a[0]) / 2 + dob * vira, (q[1] + a[1]) / 2), a, C("2b1650"), 3)
        p.elipse(a[0] + 2 * vira, a[1] + 1.5, 6, 3.5, BOTA).ret(a[0] + (3 if vira > 0 else -5), a[1] - 1, 3, 1, C("b5623a"))
    # braço de trás
    def braco(m, k):
        b = o(-6 if k == 0 else 6, -15); h = (X + m[0] * vira, y + m[1] + bob * .5); p.curva(b, ((b[0] + h[0]) / 2 - 4 * vira, (b[1] + h[1]) / 2 + 6), h, ROXO_E, 3)
        p.elipse(*h, 4.2, 4, BR); p.elipse(h[0] + 3 * vira, h[1] - 3, 1.6, 1.6, BR); p.ret(h[0] - 1, h[1], 1, 2, C("b9b4e8"))
    braco(maos[0], 0)
    # vestido
    p.poli([o(-6, -19), o(6, -19), o(13 + sq, 3), o(-13 - sq, 3)], ROXO); p.poli([o(-6, -19), o(-2, -19), o(-6, 3), o(-13 - sq, 3)], ROXO_E)
    p.poli([o(-13 - sq, 1), o(13 + sq, 1), o(13 + sq, 4), o(-13 - sq, 4)], OURO); p.elipse(*o(3, -11), 1.5, 1.5, OURO).elipse(*o(4, -5), 1.5, 1.5, OURO)
    braco(maos[1], 1)
    # cabeça
    cx, cy = o(1 + chap * .2, -31 - sq * .5); v = vira
    p.elipse(cx - 3 * v, cy + 1, 14, 12.5, CABELO).elipse(cx - 11 * v, cy + 9, 5, 6, CABELO).elipse(cx + 9 * v, cy + 8, 4, 5, CABELO)
    p.elipse(cx + 2 * v, cy + 1, 11.5, 11, PELE); p.elipse(cx - 6 * v, cy - 6, 6, 4, CABELO).elipse(cx + 7 * v, cy - 8, 6, 3, CABELO).ret(cx - 8, cy - 9, 7, 1, CAB_C)
    p.elipse(cx - 5 * v, cy + 6, 2.5, 1.6, RUBRO).elipse(cx + 11 * v, cy + 6, 2, 1.6, RUBRO)
    for k in (-3, 6):
        ex, ey = cx + k * v, cy - 1
        if pisca: p.arco(ex, ey, 3, 2, 0, 180, TINTA); continue
        g = 1.25 if boca in ("susto", "o") else 1
        p.elipse(ex, ey, 3.6 * g, 5.4 * g, TINTA).elipse(ex, ey, 2.7 * g, 4.6 * g, BR); px, py = ex + olhar[0] * 1.2, ey + olhar[1] * 2
        if boca == "susto": p.ret(px, py, 1, 2, TINTA)
        else: p.elipse(px, py, 1.9, 3.2, TINTA); p.poli([(px, py - .5), (px + 3, py - 4), (px + 3, py - 1)], BR)
    p.elipse(cx + 3 * v, cy + 4, 1.5, 1, C("ff9e7a"))
    if boca == "sorriso": p.arco(cx + 3 * v, cy + 5, 4, 3.5, 10, 160, TINTA)
    elif boca == "canta": p.elipse(cx + 3 * v, cy + 8, 3, 3, TINTA).ret(cx + 2 * v, cy + 9, 3, 1, RUBRO)
    elif boca == "o": p.elipse(cx + 3 * v, cy + 8, 2, 2.6, TINTA)
    elif boca == "susto": p.poli([(cx + (3 + i) * v, cy + 8 + (i % 2) * 2) for i in range(-4, 5, 1)], TINTA, 1)
    # chapéu que balança atrasado
    p.poli([(cx - 12 * v, cy - 9), (cx + 12 * v, cy - 9), (cx + (4 + chap * .5) * v, cy - 24), (cx + (-9 + chap * 1.6) * v, cy - 34 + abs(chap) * .5), (cx + (-5 + chap * .6) * v, cy - 23)], ROXO)
    p.poli([(cx - 12 * v, cy - 9), (cx - 5 * v, cy - 9), (cx + (-3 + chap * .5) * v, cy - 23), (cx + (-9 + chap * 1.6) * v, cy - 34 + abs(chap) * .5)], ROXO_C)
    p.poli([(cx - 12, cy - 9), (cx + 12, cy - 9), (cx + 10, cy - 13), (cx - 10, cy - 13)], OURO).elipse(cx, cy - 8.5, 18, 3, ROXO_E).ret(cx - 13, cy - 11, 20, 1, ROXO_C)
    colar(tela, contorno(p.img))

def cristal(tela, x, y, f, canta=True, braco=True, e=1.):
    p = Pincel(); k = S(PI * f / BT) * 2; w, h = 15 * e + k, 27 * e - k
    if braco:
        for s in (-1, 1): m = (x + s * (w + 9), y - 6 * S(PI * f / BT + (s > 0) * PI)); p.curva((x + s * w * .8, y), (x + s * (w + 7), y + 7), m, CIANO_E, 2).elipse(*m, 3, 3, BR)
    v = [(x, y - h), (x + w, y - h * .4), (x + w, y + h * .35), (x, y + h * .9), (x - w, y + h * .35), (x - w, y - h * .4)]; p.poli(v, CIANO)
    p.poli([v[0], v[1], (x + w * .35, y - h * .3)], C("b8fdff")).poli([v[0], v[5], (x - w * .35, y - h * .3)], C("8af6ff")).poli([v[1], v[2], (x + w * .35, y + h * .3), (x + w * .35, y - h * .3)], C("26ccff")).poli([v[2], v[3], (x + w * .35, y + h * .3)], CIANO_E).poli([v[3], v[4], (x - w * .35, y + h * .3)], C("1f8fe0"))
    p.poli([(x - w * .6, y - h * .35), (x - w * .4, y - h * .5), (x - w * .4, y - h * .1), (x - w * .6, y)], BR)
    for s in (-1, 1): p.arco(x + s * 5, y - 2, 3, 3, 180, 180, TINTA, 1); p.elipse(x + s * 9, y + 3, 2, 1.3, ROSA)
    a = 1.5 + 3.5 * abs(S(f * .9)) if canta else 1; p.elipse(x, y + 6, 3.2, a, TINTA)
    if a > 2.5: p.ret(x - 1, y + 6 + a - 2, 3, 1, ROSA)
    colar(tela, contorno(p.img))

def nota(tela, x, y, cor, dupla=False):
    p = Pincel(); p.elipse(x, y, 3, 2.4, cor).ret(x + 2, y - 10, 1, 10, cor)
    if dupla: p.elipse(x + 8, y - 1, 3, 2.4, cor).ret(x + 10, y - 11, 1, 10, cor).ret(x + 2, y - 12, 9, 3, cor)
    else: p.poli([(x + 3, y - 10), (x + 7, y - 6), (x + 3, y - 7)], cor)
    colar(tela, contorno(p.img))
def estrela(p, x, y, r, cor, g=0): p.poli([(x + (r if i % 2 == 0 else r * .42) * S(i * PI / 5 + g), y - (r if i % 2 == 0 else r * .42) * COS(i * PI / 5 + g)) for i in range(10)], cor)
def flor(tela, x, y, f, cor, fase=0, cara=True):
    p = Pincel(); d = 4 * S(PI * f / BT + fase); q = quique(f + fase * 2, 2); hx, hy = x + d, y - 20 + q
    p.curva((x, y), (x - d, y - 10), (hx, hy), C("1f9d4d"), 2); p.elipse(x - 5, y - 5, 5, 2, C("2ecc5e")).elipse(x + 5, y - 7, 5, 2, C("2ecc5e"))
    for i in range(6): p.elipse(hx + 6 * COS(i * PI / 3 + d * .06), hy + 6 * S(i * PI / 3 + d * .06), 3.5, 3.5, cor)
    p.elipse(hx, hy, 4.8, 4.8, AMAR)
    if cara: p.ret(hx - 2, hy - 2, 1, 3, TINTA).ret(hx + 2, hy - 2, 1, 3, TINTA).arco(hx, hy + 1, 2, 2, 0, 180, TINTA)
    colar(tela, contorno(p.img))

# ---------- cenários (faixas que se repetem) ----------
rnd = random.Random(5)
def faixa_colinas(cor, claro, base, amp, per, sem, mancha=None, H=A):
    r = random.Random(sem); y = lambda x: base - amp * (.6 * S(2 * PI * x / 640 * per) + .4 * S(2 * PI * x / 640 * (per + 1) + sem)); im = nova(640); yy = np.arange(H)[:, None]; topo = np.array([round(y(x)) for x in range(640)])
    im[yy >= topo] = (*cor, 255); im[(yy >= topo) & (yy < topo + 3)] = (*claro, 255); by = np.tile(B4, (H // 4 + 1, 161))[:H, :640]; im[(yy >= topo + 3) & (yy < topo + 14) & ((yy - topo - 3) / 11 < by)] = (*claro, 255)
    return im, y
def arvore(im, x, y, cor, claro, esc, r):
    p = Pincel(im.shape[1], A); p.poli([(x - 3 * r, y + 2), (x + 3 * r, y + 2), (x + 1.5 * r, y - 22 * r), (x - 1.5 * r, y - 22 * r)], C("5a2a2e"))
    for dx, dy, q in ((-9, -24, 9), (9, -24, 9), (0, -34, 12), (0, -23, 9)): p.elipse(x + dx * r, y + dy * r, q * r, q * r * .9, cor)
    p.elipse(x + 7 * r, y - 19 * r, 7 * r, 4 * r, esc)
    for dx, dy, q in ((-3, -38, 6), (-11, -27, 4)): p.elipse(x + dx * r, y + dy * r, q * r, q * r * .7, claro)
    colar(im, contorno(p.img))
def casa(im, x, y, r, cor, tel, noite=False):
    p = Pincel(im.shape[1], A); w, h = 24 * r, 18 * r; p.poli([(x, y), (x + w, y), (x + w * 1.06, y - h), (x - w * .06, y - h)], cor); p.poli([(x + w * .7, y), (x + w, y), (x + w * 1.06, y - h), (x + w * .74, y - h)], tuple(int(c * .78) for c in cor))
    p.poli([(x - 5 * r, y - h), (x + w + 5 * r, y - h), (x + w * .55, y - h - 17 * r)], tel).poli([(x - 5 * r, y - h), (x + w * .3, y - h), (x + w * .55, y - h - 17 * r)], tuple(min(255, int(c * 1.3)) for c in tel))
    p.ret(x + 3 * r, y - 12 * r, 6 * r, 6 * r, AMAR).ret(x + 14 * r, y - 10 * r, 6 * r, 10 * r, C("6b2f1c")).ret(x + 5.6 * r, y - 12 * r, 1, 6 * r, TINTA); p.elipse(x + 18.5 * r, y - 5 * r, 1, 1, OURO); colar(im, contorno(p.img))
ceu_dia = degrade([C(k) for k in ("3a1fb8", "7a2be0", "d13bd0", "ff5fa0", "ff9a5c", "ffd257")], 150); ceu_dia = np.vstack([ceu_dia, np.full((30, L, 4), (*C("ffd257"), 255), np.uint8)])
ceu_noite = degrade([C(k) for k in ("12063f", "1d0f6b", "3520a0", "5a35d6", "a04be8")])
col1, y1 = faixa_colinas(C("8a3bd6"), C("b45cf0"), 112, 14, 2, 1); col2, y2 = faixa_colinas(C("1f9e8f"), C("37d6a8"), 128, 9, 3, 2); chao, _ = faixa_colinas(C("2fb84f"), C("8df05a"), 150, 0, 1, 3)
chao[160:] = (*C("e8944a"), 255); chao[160:162] = (*C("ffcb7d"), 255)
for _ in range(70): x, y = rnd.randrange(636), rnd.randrange(164, 178); chao[y, x:x + rnd.randint(2, 4)] = (*C("b9622f"), 255)
for x in range(0, 640, 5): h = rnd.randint(2, 5); chao[150 - h:151, x:x + 1] = (*C("8df05a"), 255); chao[151 - h // 2:151, x + 1] = (*C("8df05a"), 255)
for x in (40, 95, 250, 300, 470, 590): arvore(col1, x, y1(x) + 3, C("d43b9e"), C("ff78c4"), C("9a2490"), .55)
for x, c in ((130, "ffe0a3"), (165, "ff9f8a"), (205, "a8f0e0"), (370, "ffd0e6"), (402, "ffe0a3")): casa(col2, x, y2(x + 10) + 4, 1, C(c), C(("5b2be0", "e0364f", "1f7ad6")[x % 3]))
for x in (20, 75, 290, 480, 540, 610): arvore(col2, x, y2(x) + 4, C("ff5fa8"), C("ffa8d2"), C("d42b86"), 1)
nuv = nova(640); p = Pincel(640, A)
for x, y in ((60, 34), (210, 20), (350, 44), (520, 28)):
    for dx, dy, q in ((-16, 3, 8), (0, -2, 12), (15, 2, 9), (28, 5, 5), (-28, 5, 5)): p.elipse(x + dx, y + dy, q * 1.3, q * .75, C("ffd9f0"))
    p.ret(x - 34, y + 6, 70, 4, C("ff9fd6"))
colar(nuv, p.img)
def sol(t, x, y, f):
    p = Pincel()
    for i in range(12): a = i * PI / 6 + f * .035; r = 200; p.poli([(x, y), (x + r * COS(a), y + r * S(a)), (x + r * COS(a + .26), y + r * S(a + .26))], C("ffb04d"))
    m = (p.img[..., 3] > 0) & (np.mgrid[:A, :L][0] < 150) & (BAYER > .62); t[m] = p.img[m]
    p = Pincel(); q = quique(f, 2); p.elipse(x, y, 24 + q, 24 - q, AMAR).elipse(x - 3, y - 4, 17, 16, C("fff3a0")); 
    for s in (-1, 1): p.elipse(x + s * 7, y - 3, 2.5, 5, TINTA); p.elipse(x + s * 13, y + 5, 3.5, 2, C("ff8a5c"))
    p.arco(x, y + 3, 8, 7, 10, 160, TINTA, 2); colar(t, contorno(p.img))

EV = []          # sons (em quadros de 12 fps)
def cartela(t, f, linhas, fundo=("3a1fb8", "d13bd0")):
    yy, xx = np.mgrid[:A, :L]; a = (np.arctan2(yy - 90, xx - 160) / (2 * PI) * 16 + f * .05) % 1; t[...] = (*C(fundo[0]), 255); t[a < .5] = (*C(fundo[1]), 255)
    p = Pincel(); p.elipse(160, 90, 132, 70, C("ffe45c")).elipse(160, 90, 127, 66, TINTA); colar(t, p.img)
    for x, y, r, g in ((52, 40, 9, 0), (268, 40, 9, 1), (60, 142, 7, 2), (262, 142, 7, 3)): p = Pincel(); estrela(p, x, y, r + quique(f + g, 2), AMAR, S(f * .3 + g) * .3); colar(t, contorno(p.img))
    for k, (tx, tam, esc, cor, cor2, y) in enumerate(linhas):
        q = f - k * 3
        if q >= 0: centrar(t, texto(tx, tam, C(cor), TINTA, esc, cor2=cor2 and C(cor2)), y + (0 if q > 3 else (-6, 3, -1, 0)[q]) + (quique(f + k * 2, 2) if esc > 1 else 0))

def c_titulo(t, f):
    cartela(t, f, [("MAGICK", 14, 3, "ffe45c", "ff8a3c", 28), ("UNIVERSE", 13, 2, "4df3ff", "2f8cff", 76), ("em: O Cristal Cantor", 11, 1, "ffffff", None, 116)]); iris(t, 160, 90, smooth(f / 10) * 200 if f < 38 else 200 * (1 - smooth((f - 38) / 9)))
def fundo_dia(t, d, f):
    t[...] = ceu_dia; sol(t, 232, 66, f); repetir(t, nuv, d * .12 + f * .15); repetir(t, col1, d * .25); repetir(t, col2, d * .5); repetir(t, chao, d)
def c_anda(t, f):
    V = 3; d = f * V; fundo_dia(t, d, f)     # 3 px por desenho: o pé apoiado recua exatamente 3 px = zero deslize
    for i in range(9):
        x = i * 57 - d + 60
        if -20 < x < 340: flor(t, x, 156, f, (ROSA, C("ff4d4d"), VIOL, C("ffffff"))[i % 4], i)
    para = f >= 78; pes = []
    for i in (0, 1):
        q = (f + i * BT) % (2 * BT)
        pes.append((9 - q * V, 0) if q < BT else (-9 + 18 * smooth((q - BT) / BT), -9 * S(PI * (q - BT) / BT)))
    b = quique(f, 4); s = S(PI * f / BT); x = -20 + min(1, f / 26) * 120
    if f < 26: pes = [(px + 0, py) for px, py in pes]
    luma(t, x, 170, f, pes, ((-14 - 6 * s, -26 - 5 * abs(s)), (14 - 6 * s, -26 - 5 * abs(s))), bob=-b, olhar=(1, -.3 * (f > 60)), pisca=f in (30, 31, 66, 67), boca="canta" if (f // 3) % 2 else "sorriso", chap=4 * COS(PI * f / BT), capa=4 + 2 * s)
    for i in range(3):
        q = (f * 1.2 + i * 14) % 42; nota(t, x + 18 + q * .6 + 4 * S(q * .3), 108 - q * 1.4, (AMAR, CIANO, BR)[i], i == 1)
def clareira(t, f, noite=0):
    t[...] = ceu_noite; p = Pincel(); r = random.Random(3)
    for i in range(60):
        x, y = r.randrange(320), r.randrange(100)
        if (f // 3 + i) % 7: p.ret(x, y, 1, 1, BR if i % 3 else AMAR)
        if i % 12 == 0: estrela(p, x, y, 3 + ((f // 4 + i) % 3 == 0), AMAR)
    colar(t, p.img); repetir(t, col1, 90, 6); g = nova(); p = Pincel(); p.elipse(160, 196, 230, 56, C("1d6e8f")).elipse(160, 200, 200, 54, C("2596a3")).elipse(160, 166, 92, 13, C("5348b8")).elipse(160, 166, 82, 10, C("6f63e0")); colar(t, p.img)
    for i, (x, h) in enumerate(((36, 58), (72, 44), (250, 46), (288, 62))):
        p = Pincel(); q = quique(f + i * 3, 2); y = 162; p.poli([(x - 11, y), (x + 11, y), (x + 9, y - h + q), (x + 2, y - h - 5 + q), (x - 8, y - h + 2 + q)], C("7f7ac9")).poli([(x + 3, y), (x + 11, y), (x + 9, y - h + q), (x + 4, y - h - 3 + q)], C("56509e")); p.ret(x - 9, y - 12, 9, 4, C("3ecf8e"))
        co = CIANO if (f // BT + i) % 2 else ROSA; p.poli([(x - 4, y - h + 14 + q), (x, y - h + 10 + q), (x + 3, y - h + 15 + q), (x - 3, y - h + 21 + q), (x + 2, y - h + 26 + q)], co, 1); colar(t, contorno(p.img))
def c_cristal(t, f):
    clareira(t, f); cy = 88 + 5 * S(PI * f / (2 * BT)); brilho(t, 190, cy, 74 + quique(f, 8), CIANO, .5); cristal(t, 190, cy, f)
    for i in range(6): q = (f * 1.5 + i * 11) % 66; a = i * 1.05; nota(t, 190 + (24 + q) * COS(a + q * .02), cy - 6 + (20 + q * .7) * S(a + q * .02), (AMAR, ROSA, BR)[i % 3], i % 2 == 0)
    u = smooth(f / 18); x = -20 + 105 * u; d = x; and_ = f < 18
    if and_:
        pes = [(8 * S(d / 9 * PI / 2 + i * PI), -6 * max(0, COS(d / 9 * PI / 2 + i * PI))) for i in (0, 1)]
        luma(t, x, 172, f, pes, bob=-quique(f, 3), chap=3 * S(f))
    elif f < 62: luma(t, x, 172, f, maos=((-16, -20), (14, -34)), bob=-quique(f, 1.5), olhar=(1.2, -.8), boca="canta" if 26 <= f < 52 and (f // 2) % 3 else "o", chap=2 * S(PI * f / BT), pisca=f in (22, 23, 44, 45))
    else: k = smooth((f - 62) / 10); luma(t, x + 30 * k, 172 - 12 * S(PI * k) , f, maos=((-16, -26), (14 + 34 * k, -34 - 34 * k)), olhar=(1.2, -1), boca="sorriso", chap=-4 * k, capa=4, pes=((-6, 0), (6, 0)))
    if 24 <= f < 60: centrar(t, texto("Ele está... cantando?", 11), 8)
    if f >= 74:
        r = (f - 74) * 9; p = Pincel()
        for k, c in enumerate((BR, CIANO, ROSA, AMAR)): 
            if r - k * 14 > 0: p.elipse(170, 92, r - k * 14, (r - k * 14) * .9, c, 7)
        for i in range(14): a = i * PI / 7 + f * .1; estrela(p, 170 + r * 1.1 * COS(a), 92 + r * S(a), 7, (AMAR, ROSA, CIANO)[i % 3], f * .4)
        colar(t, contorno(p.img))
        if f >= 86: m = BAYER < (f - 86) / 8; t[m] = (255, 255, 255, 255)
vila = nova(640)
for i, (x, r) in enumerate(((20, 1), (70, 1.2), (130, .9), (180, 1.1), (330, 1), (380, 1.3), (450, 1), (500, .9), (560, 1.1))): casa(vila, x, 172, r, C(("5e4bd0", "7a3fc4", "3f6bd0")[i % 3]), C(("ff5fa8", "26b8c9", "ff8a3c")[i % 3]))
for x in (5, 110, 230, 270, 300, 425, 610): arvore(vila, x, 174, C("b52f9a"), C("f05fc0"), C("7a1f86"), .9)
def c_voo(t, f):
    t[...] = ceu_noite; r = random.Random(9); p = Pincel()
    for i in range(80): x = (r.randrange(640) - f * (1 + i % 3)) % 330 - 5; y = r.randrange(140); p.ret(x, y, 1 + (i % 3) * 2, 1, BR if i % 4 else AMAR)
    colar(t, p.img); mx, my = 252, 48; brilho(t, mx, my, 62, C("fff3a0"), .4); p = Pincel(); q = quique(f, 1.5); p.elipse(mx, my, 27 + q, 27 - q, C("fff3a0")).elipse(mx + 6, my + 3, 20, 20, AMAR).elipse(mx - 12, my - 12, 4, 3, AMAR)
    pis = 40 < f < 52; p.elipse(mx - 9, my - 3, 2.5, 5, TINTA)
    if pis: p.arco(mx + 7, my - 2, 4, 3, 180, 180, TINTA, 2)
    else: p.elipse(mx + 7, my - 3, 2.5, 5, TINTA)
    p.arco(mx - 1, my + 4, 9, 7, 10, 160, TINTA, 2).elipse(mx - 15, my + 6, 3, 2, C("ff9a5c")).elipse(mx + 14, my + 6, 3, 2, C("ff9a5c")); colar(t, contorno(p.img))
    repetir(t, nuv, f * 1.2, 20); repetir(t, vila, f * 2.5, 8); u = smooth(f / 16); x = -40 + 170 * u + 6 * S(f * .13); onda = lambda X: 98 + 9 * S((X - f * 5) * .045) - 16 * S(PI * min(1, f / 60)) + 8
    for k, c in enumerate(map(C, ("ff3b5c", "ff8a3c", "ffe45c", "3ee06b", "3bb8ff", "b04bff"))):
        p = Pincel(); p.poli([(X, onda(X) + k * 4 - 6) for X in range(-10, int(x) + 24, 5)] + [(X, onda(X) + k * 4 - 1) for X in range(int(x) + 20, -12, -5)], c); colar(t, p.img)
    p = Pincel()
    for i in range(8): X = (i * 41 + f * 2) % max(30, int(x)); estrela(p, X, onda(X) - 14 - 8 * abs(S(f * .3 + i)), 3 + i % 3, (AMAR, BR, CIANO)[i % 3], f * .3 + i)
    colar(t, contorno(p.img)); y = onda(x) + 1; b = 60 < f < 84
    luma(t, x, y, f, ((3, 1), (13, -2)), ((-19, -34 - 7 * S(f * .8)), (18, -44 - 7 * COS(f * .8))) if b else ((-17, -22), (19, -28)), bob=6 - quique(f, 2), olhar=(1, -.4), boca="canta" if (f // 3) % 2 else "sorriso", chap=-7 + 2 * S(f * .7), capa=11 + 3 * S(f * .9), pisca=f in (24, 25, 70, 71)); cristal(t, x + 46, y - 34 + 5 * S(f * .4), f, True, False, .6)
def c_portal(t, f):
    clareira(t, f); m = BAYER < .55; t[m, :3] = (t[m, :3] * .45).astype(np.uint8); u = smooth((f - 4) / 10); cx, cy = 208, 92
    yy, xx = np.mgrid[:A, :L]; dx, dy = (xx - cx) / (34 * u + .1), (yy - cy) / (58 * u + .1); d = np.hypot(dx, dy); a = np.arctan2(dy, dx); w = (np.sin(a * 3 + d * 9 - f * .55) * .5 + .5) * .75 + BAYER * .35; cor = np.array([C(k) for k in ("1a0540", "4c12b3", "8f22f0", "e05bff")])
    if u > 0: brilho(t, cx, cy, 95 * u, VIOL, .5); i = np.clip((w * 4).astype(int), 0, 3); k = d < 1; t[k, :3] = cor[i[k]]; k = (d >= 1) & (d < 1.12); t[k, :3] = C("ff9bff")
    if f > 20:
        ab = smooth((f - 20) / 8) * (0 if f in (38, 39) else 1); p = Pincel(); p.elipse(cx, cy + 34, 24, 46, C("0c0220")).elipse(cx, cy - 4, 16, 17, C("0c0220"))
        for s in (-1, 1):
            if ab > .1: p.elipse(cx + s * 7, cy - 5, 4.5, 6.5 * ab, C("d65bff")).elipse(cx + s * 7 - 1.5, cy - 4, 1.8, 4.5 * ab, BR)
        k = (p.img[..., 3] > 0) & (d < 1); t[k] = p.img[k]
    su = f > 26; luma(t, 92, 172 - (14 * S(PI * (f - 26) / 6) if 26 <= f < 32 else 0), f, maos=((-15, -42), (15, -44)) if su else ((-16, -20), (16, -22)), olhar=(1, -.4), boca="susto" if su else "o", chap=0 if not su else -3, tremor=su, sq=0, pes=((-5, 0), (5, 0)))
    if f > 48: r = max(0, 230 * (1 - smooth((f - 48) / 13))); r = max(r, 15 if f < 68 else 0); iris(t, cx if f > 54 else 160 + (cx - 160) * (f - 48) / 6, 90 if f < 50 else cy - 5, r)
def c_fim(t, f):
    cartela(t, f, [("CONTINUA...", 14, 2, "ffe45c", "ff5fa8", 62), ("Magick Universe", 11, 1, "4df3ff", None, 100)], ("5a35d6", "ff5fa8")); iris(t, 160, 90, smooth(f / 8) * 200 if f < 28 else 200 * (1 - smooth((f - 28) / 7)))
CENAS = [(c_titulo, 48), (c_anda, 96), (c_cristal, 96), (c_voo, 96), (c_portal, 72), (c_fim, 36)]
if __name__ == "__main__":
    out = RZ / "renders/pixel"; out.mkdir(parents=True, exist_ok=True)
    if sys.argv[1:] == ["previa"]:
        fr = []
        for c, q in ((0, 28), (1, 34), (1, 40), (2, 34), (2, 80), (3, 46), (3, 72), (4, 36), (5, 18)): t = nova(); CENAS[c][0](t, q); fr.append(t)
        g = np.vstack([np.hstack(fr[i:i + 3]) for i in (0, 3, 6)]).repeat(2, 0).repeat(2, 1); skia.Image.fromarray(g, skia.kRGBA_8888_ColorType).save(str(out / "previa.png")); sys.exit()
    v = Video(out / "mudo.mp4"); t = nova()
    for fn, n in CENAS:
        for f in range(n): t[...] = 0; fn(t, f); v.quadro(t)
    v.fim(); T = sum(n for _, n in CENAS); a = [sum(n for _, n in CENAS[:i]) for i in range(len(CENAS))]
    ev = [(1, "brilho", .8), (38, "iris", .5)] + [(a[1] + k * 6, "passo", .5) for k in range(16)] + [(a[2] + k, "passo", .4) for k in (4, 9, 14)] + [(a[2] + 2, "sino", .5), (a[2] + 62, "pulo", .8), (a[2] + 74, "explosao", .8), (a[2] + 76, "brilho", .9), (a[3], "pulo", .7), (a[3] + 41, "poc", .7), (a[3] + 60, "brilho", .6), (a[4] + 3, "portal", 1), (a[4] + 26, "susto", 1), (a[4] + 50, "iris", .7), (a[5] + 2, "brilho", .8)]
    ev = [dict(q=q, som=s, vol=v) for q, s, v in ev] + [dict(q=a[2] + 25, voz="serie/teaser/vozes/luma_01.mp3", vol=1.1)]
    mus = som.trilha_chip(T / 12); i0, i1 = int(a[4] / 12 * som.SR), int(a[5] / 12 * som.SR); mus[i0:i1] = som.trilha_encanto((i1 - i0) / som.SR, 65.4, clima="tensao")[:i1 - i0] * .8
    som.mixar(out / "som.wav", T / 12, mus, ev, RZ, 12, vol_musica=.6)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out / "mudo.mp4", "-i", out / "som.wav", "-c:v", "copy", "-af", "loudnorm=I=-15:TP=-1.5", "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", RZ / "renders/pixel_o-cristal-cantor.mp4"], check=True)
