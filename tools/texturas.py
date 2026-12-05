"""Desenha as texturas em pixel art e salva em packs/RP/textures.

Rode:  python3 tools/texturas.py
"""
import os
import random
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RP = os.path.join(ROOT, "packs", "RP")


def clamp(c, j):
    return tuple(max(0, min(255, v + j)) for v in c) + (255,)


def fragmento_estelar(path):
    """Estrela de 4 pontas dourada, 16x16."""
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = img.load()
    for y in range(16):
        for x in range(16):
            dx, dy = abs(x - 7.5), abs(y - 7.5)
            # estrela: losango "afinado" (|x|^0.5 + |y|^0.5)
            d = dx ** 0.5 + dy ** 0.5
            if d < 2.9:
                px[x, y] = (255, 245, 170, 255) if d < 1.6 else (255, 200, 60, 255)
            elif d < 3.3:
                px[x, y] = (170, 100, 20, 255)
    for x, y in [(6, 6), (7, 6), (6, 7)]:
        px[x, y] = (255, 255, 255, 255)
    img.save(path)


def meteorito(path):
    """Rocha escura com veios incandescentes, 16x16."""
    rnd = random.Random(11)
    img = Image.new("RGBA", (16, 16))
    px = img.load()
    for y in range(16):
        for x in range(16):
            px[x, y] = clamp((58, 46, 42), rnd.randint(-10, 10))
    veios = [(2, 3), (3, 3), (4, 4), (5, 4), (5, 5), (9, 2), (10, 3), (11, 3),
             (7, 9), (8, 9), (8, 10), (9, 11), (12, 8), (13, 8), (13, 9),
             (3, 12), (4, 12), (4, 13), (11, 13), (12, 14)]
    for x, y in veios:
        px[x, y] = (255, 140, 40, 255)
    for x, y in [(4, 4), (8, 10), (13, 8)]:
        px[x, y] = (255, 230, 120, 255)
    for x, y in [(6, 1), (14, 4), (1, 8), (10, 6), (6, 14), (14, 12)]:
        px[x, y] = (30, 24, 22, 255)
    img.save(path)


def alienzinho(path):
    """Textura 32x32 no formato UV de caixa do modelo do Alienzinho."""
    rnd = random.Random(5)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()
    verde, traje = (91, 209, 91), (40, 44, 70)

    def area(x0, y0, w, h, cor, var=10):
        for y in range(y0, y0 + h):
            for x in range(x0, x0 + w):
                px[x, y] = clamp(cor, rnd.randint(-var, var))

    area(0, 0, 32, 16, verde)        # cabeça (8x8x8)
    area(0, 16, 20, 10, traje, 6)    # corpo (6x6x4): traje espacial
    area(20, 16, 8, 6, traje, 6)     # pernas (2x4x2)
    area(20, 22, 8, 8, verde)        # braços (2x6x2)
    # olhos grandes na frente da cabeça (região 8..16, 8..16)
    for x, y in [(1, 2), (2, 2), (1, 3), (2, 3), (1, 4), (2, 4), (2, 5),
                 (5, 2), (6, 2), (5, 3), (6, 3), (5, 4), (6, 4), (5, 5)]:
        px[8 + x, 8 + y] = (12, 12, 20, 255)
    px[8 + 1, 8 + 2] = px[8 + 6, 8 + 2] = (255, 255, 255, 255)
    px[8 + 3, 8 + 7] = px[8 + 4, 8 + 7] = (40, 110, 40, 255)  # boca
    # antena-pinta no topo
    px[11, 3] = px[12, 3] = (255, 200, 60, 255)
    # estrela no peito (frente do corpo: x 4..10, y 20..26)
    for x, y in [(3, 1), (2, 2), (3, 2), (4, 2), (3, 3)]:
        px[4 + x - 1 + 1, 20 + y] = (255, 200, 60, 255)
    img.save(path)


def faces_caixa(u, v, w, h, d):
    """Retângulos (x, y, largura, altura) de cada face na UV de caixa."""
    return {
        "cima": (u + d, v, w, d), "baixo": (u + d + w, v, w, d),
        "direita": (u, v + d, d, h), "frente": (u + d, v + d, w, h),
        "esquerda": (u + d + w, v + d, d, h), "tras": (u + 2 * d + w, v + d, w, h),
    }


def pintar(px, rect, cor, rnd, var=8):
    x0, y0, w, h = rect
    for y in range(y0, y0 + h):
        for x in range(x0, x0 + w):
            px[x, y] = clamp(cor, rnd.randint(-var, var))


def capacete_modelo(path):
    """Capacete no corpo do jogador: 64x32, cabeça na UV de caixa (0,0) tamanho 8."""
    rnd = random.Random(21)
    img = Image.new("RGBA", (64, 32), (0, 0, 0, 0))
    px = img.load()
    branco, cinza = (232, 236, 240), (150, 156, 166)
    for nome, rect in faces_caixa(0, 0, 8, 8, 8).items():
        pintar(px, rect, branco, rnd, 6)
        x0, y0, w, h = rect
        for x in range(x0, x0 + w):           # borda inferior cinza
            px[x, y0 + h - 1] = cinza + (255,)
    # viseira escura na frente (região 8..16, 8..16)
    for y in range(2, 6):
        for x in range(1, 7):
            px[8 + x, 8 + y] = (25, 50, 110, 255) if y > 2 else (40, 80, 150, 255)
    px[8 + 2, 8 + 3] = px[8 + 3, 8 + 3] = (170, 210, 255, 255)   # reflexo
    # luzinha na lateral
    px[2, 11] = (255, 80, 60, 255)
    px[21, 11] = (255, 80, 60, 255)
    img.save(path)


def capacete_icone(path):
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = img.load()
    for y in range(16):
        for x in range(16):
            d = ((x - 7.5) ** 2 + (y - 8) ** 2) ** 0.5
            if d < 6.5:
                px[x, y] = (232, 236, 240, 255)
            elif d < 7.4:
                px[x, y] = (120, 126, 136, 255)
    for y in range(6, 11):
        for x in range(4, 12):
            px[x, y] = (25, 50, 110, 255)
    px[5, 7] = px[6, 7] = (170, 210, 255, 255)
    for x in range(3, 13):
        px[x, 13] = (150, 156, 166, 255)
    img.save(path)


def foguete_modelo(path):
    """Foguete: textura 64x64 seguindo os cubos de geometry.foguete."""
    rnd = random.Random(33)
    img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    px = img.load()
    branco, vermelho, cinza = (235, 235, 240), (210, 45, 45), (70, 72, 80)
    corpo = faces_caixa(0, 0, 10, 24, 10)
    for nome, rect in corpo.items():
        pintar(px, rect, branco, rnd, 5)
        if nome not in ("cima", "baixo"):
            x0, y0, w, h = rect
            for y in range(y0 + h - 4, y0 + h):          # faixa vermelha embaixo
                for x in range(x0, x0 + w):
                    px[x, y] = clamp(vermelho, rnd.randint(-6, 6))
            for x in range(x0, x0 + w):                   # risco no topo
                px[x, y0] = clamp(vermelho, 0)
    # janela redonda na frente
    fx, fy, fw, fh = corpo["frente"]
    cx, cy = fx + 4.5, fy + 6.5
    for y in range(fy, fy + fh):
        for x in range(fx, fx + fw):
            d = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
            if d < 2.2:
                px[x, y] = (90, 170, 235, 255)
            elif d < 3.2:
                px[x, y] = (120, 124, 134, 255)
    px[int(cx) - 1, int(cy) - 1] = (220, 240, 255, 255)
    for u, v, w, h, d in [(0, 34, 8, 6, 8), (32, 34, 4, 4, 4), (48, 34, 2, 3, 2)]:   # nariz
        for rect in faces_caixa(u, v, w, h, d).values():
            pintar(px, rect, vermelho, rnd, 8)
    for u, v, w, h, d in [(40, 0, 4, 12, 2), (40, 14, 2, 12, 4)]:                  # aletas
        for rect in faces_caixa(u, v, w, h, d).values():
            pintar(px, rect, vermelho, rnd, 8)
    for rect in faces_caixa(0, 48, 6, 3, 6).values():                               # motor
        pintar(px, rect, cinza, rnd, 6)
    img.save(path)


def foguete_icone(path):
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = img.load()
    # foguete na diagonal: corpo de (4,11) até (11,4)
    for i in range(8):
        x, y = 4 + i, 11 - i
        for dx, dy in [(0, 0), (1, 0), (0, -1), (-1, 0), (0, 1)]:
            px[x + dx, y + dy] = (235, 235, 240, 255)
    for x, y in [(12, 3), (11, 3), (12, 4), (13, 2)]:
        px[x, y] = (210, 45, 45, 255)
    for x, y in [(2, 11), (3, 12), (4, 13), (2, 12), (3, 13)]:
        px[x, y] = (210, 45, 45, 255)
    px[8, 7] = (90, 170, 235, 255)
    for x, y in [(2, 14), (1, 15), (3, 14)]:
        px[x, y] = (255, 170, 40, 255)
    px[1, 14] = (255, 230, 120, 255)
    img.save(path)


def icone(path):
    base = Image.open(os.path.join(RP, "textures/blocks/meteorito.png")).convert("RGBA")
    estrela = Image.open(os.path.join(RP, "textures/items/fragmento_estelar.png"))
    base.alpha_composite(estrela)
    base.resize((64, 64), Image.NEAREST).save(path)


def main():
    for d in ("items", "blocks", "entity", "models/armor"):
        os.makedirs(os.path.join(RP, "textures", d), exist_ok=True)
    capacete_modelo(os.path.join(RP, "textures/models/armor/capacete_espacial.png"))
    capacete_icone(os.path.join(RP, "textures/items/capacete_espacial.png"))
    foguete_modelo(os.path.join(RP, "textures/entity/foguete.png"))
    foguete_icone(os.path.join(RP, "textures/items/foguete.png"))
    fragmento_estelar(os.path.join(RP, "textures/items/fragmento_estelar.png"))
    meteorito(os.path.join(RP, "textures/blocks/meteorito.png"))
    alienzinho(os.path.join(RP, "textures/entity/alienzinho.png"))
    icone(os.path.join(RP, "pack_icon.png"))
    icone(os.path.join(ROOT, "packs", "BP", "pack_icon.png"))
    print("texturas OK")


if __name__ == "__main__":
    main()
