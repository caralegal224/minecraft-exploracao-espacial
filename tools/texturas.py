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


ALIEN_VERDE = {"pele": (91, 209, 91), "traje": (40, 44, 70), "olho": (12, 12, 20),
               "brilho": (255, 255, 255), "boca": (40, 110, 40), "detalhe": (255, 200, 60), "seed": 5}
ALIEN_GUARDIAO = {"pele": (118, 52, 160), "traje": (30, 22, 30), "olho": (230, 30, 40),
                  "brilho": (255, 190, 190), "boca": (60, 20, 80), "detalhe": (230, 40, 40), "seed": 9}


def alien(path, cores):
    """Textura 32x32 no formato UV de caixa do modelo de alien (com antenas)."""
    rnd = random.Random(cores["seed"])
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()
    pele, traje = cores["pele"], cores["traje"]

    def area(x0, y0, w, h, cor, var=10):
        for y in range(y0, y0 + h):
            for x in range(x0, x0 + w):
                px[x, y] = clamp(cor, rnd.randint(-var, var))

    area(0, 0, 32, 16, pele)         # cabeça (8x8x8)
    area(0, 16, 20, 10, traje, 6)    # corpo (6x6x4): traje espacial
    area(20, 16, 8, 6, traje, 6)     # pernas (2x4x2)
    area(20, 22, 8, 8, pele)         # braços (2x6x2)
    area(28, 16, 4, 4, pele)         # haste das antenas (1x3x1)
    area(0, 26, 8, 4, cores["detalhe"], 12)  # bolinha das antenas (2x2x2)
    # olhos grandes na frente da cabeça (região 8..16, 8..16)
    for x, y in [(1, 2), (2, 2), (1, 3), (2, 3), (1, 4), (2, 4), (2, 5),
                 (5, 2), (6, 2), (5, 3), (6, 3), (5, 4), (6, 4), (5, 5)]:
        px[8 + x, 8 + y] = cores["olho"] + (255,)
    px[8 + 1, 8 + 2] = px[8 + 6, 8 + 2] = cores["brilho"] + (255,)
    px[8 + 3, 8 + 7] = px[8 + 4, 8 + 7] = cores["boca"] + (255,)
    # estrela no peito (frente do corpo: x 4..10, y 20..26)
    for x, y in [(3, 1), (2, 2), (3, 2), (4, 2), (3, 3)]:
        px[4 + x, 20 + y] = cores["detalhe"] + (255,)
    img.save(path)


def bancada(pasta):
    rnd = random.Random(41)
    metal, escuro = (150, 158, 174), (70, 76, 90)
    # topo: placa de metal com grade e uma estrela no centro
    img = Image.new("RGBA", (16, 16)); px = img.load()
    for y in range(16):
        for x in range(16):
            c = escuro if x in (0, 15) or y in (0, 15) else metal
            if (x in (5, 10) or y in (5, 10)) and 0 < x < 15 and 0 < y < 15:
                c = (120, 128, 144)
            px[x, y] = clamp(c, rnd.randint(-6, 6))
    for x, y in [(7, 6), (8, 6), (6, 7), (7, 7), (8, 7), (9, 7), (7, 8), (8, 8), (6, 8), (9, 8), (7, 9), (8, 9)]:
        px[x, y] = (255, 200, 60, 255)
    for x, y in [(2, 2), (13, 2), (2, 13), (13, 13)]:
        px[x, y] = (40, 44, 50, 255)  # parafusos
    img.save(os.path.join(pasta, "bancada_topo.png"))
    # lado: painel com luzes e tela
    img = Image.new("RGBA", (16, 16)); px = img.load()
    for y in range(16):
        for x in range(16):
            c = escuro if x in (0, 15) or y in (0, 3, 15) else metal
            px[x, y] = clamp(c, rnd.randint(-6, 6))
    for y in range(5, 10):
        for x in range(2, 10):
            px[x, y] = (30, 60, 90, 255) if (x + y) % 5 else (60, 200, 230, 255)
    for i, cor in enumerate([(230, 50, 50), (60, 220, 90), (255, 200, 60)]):
        px[12, 5 + i * 2] = cor + (255,)
    for x in range(2, 14):
        px[x, 12] = (110, 116, 130, 255)
    img.save(os.path.join(pasta, "bancada_lado.png"))
    # base
    img = Image.new("RGBA", (16, 16)); px = img.load()
    for y in range(16):
        for x in range(16):
            px[x, y] = clamp(escuro, rnd.randint(-6, 6))
    img.save(os.path.join(pasta, "bancada_base.png"))


def regolito(path):
    rnd = random.Random(55)
    img = Image.new("RGBA", (16, 16)); px = img.load()
    for y in range(16):
        for x in range(16):
            px[x, y] = clamp((158, 158, 162), rnd.randint(-14, 14))
    for x, y in [(3, 4), (11, 2), (7, 9), (13, 12), (2, 13), (9, 14)]:
        for dx, dy in [(0, 0), (1, 0), (0, 1), (1, 1)]:
            px[(x + dx) % 16, (y + dy) % 16] = clamp((120, 120, 126), rnd.randint(-6, 6))
        px[x, y] = (95, 95, 100, 255)
    for x, y in [(5, 1), (14, 6), (1, 8), (10, 11)]:
        px[x, y] = (200, 200, 205, 255)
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


def traje(pasta_modelo, pasta_itens):
    """Traje espacial: traje_1 (peitoral + botas) e traje_2 (calças), layout de armadura 64x32."""
    rnd = random.Random(77)
    branco, cinza, escuro = (232, 236, 240), (150, 156, 166), (90, 96, 108)
    laranja = (240, 140, 40)

    # ---------- traje_1: peitoral (corpo + braços) e botas (pernas, parte de baixo)
    img = Image.new("RGBA", (64, 32), (0, 0, 0, 0)); px = img.load()
    corpo = faces_caixa(16, 16, 8, 12, 4)
    for nome, rect in corpo.items():
        pintar(px, rect, branco, rnd, 6)
    fx, fy, fw, fh = corpo["frente"]
    for y in range(fy + 3, fy + 8):                 # painel de controle no peito
        for x in range(fx + 2, fx + 6):
            px[x, y] = clamp(escuro, rnd.randint(-4, 4))
    px[fx + 3, fy + 4] = (230, 50, 50, 255)
    px[fx + 4, fy + 4] = (60, 220, 90, 255)
    px[fx + 3, fy + 6] = px[fx + 4, fy + 6] = (60, 200, 230, 255)
    for x in range(fx, fx + fw):                    # cinto
        px[x, fy + fh - 2] = cinza + (255,)
    tx, ty, tw, th = corpo["tras"]
    for y in range(ty + 1, ty + 10):                # mochila de oxigênio
        for x in range(tx + 1, tx + 7):
            px[x, y] = clamp(cinza, rnd.randint(-5, 5))
    px[tx + 2, ty + 2] = px[tx + 5, ty + 2] = laranja + (255,)
    for nome, rect in faces_caixa(40, 16, 4, 12, 4).items():   # braços
        pintar(px, rect, branco, rnd, 6)
        x0, y0, w, h = rect
        if nome not in ("cima", "baixo"):
            for x in range(x0, x0 + w):
                px[x, y0 + 3] = laranja + (255,)    # faixa no ombro
                px[x, y0 + h - 1] = cinza + (255,)  # luva
                px[x, y0 + h - 2] = cinza + (255,)
    for nome, rect in faces_caixa(0, 16, 4, 12, 4).items():    # botas
        x0, y0, w, h = rect
        if nome == "cima":
            continue
        y_ini = y0 if nome == "baixo" else y0 + h - 5
        for y in range(y_ini, y0 + h):
            for x in range(x0, x0 + w):
                c = escuro if (nome != "baixo" and y >= y0 + h - 1) else cinza
                px[x, y] = clamp(c, rnd.randint(-5, 5))
    img.save(os.path.join(pasta_modelo, "traje_1.png"))

    # ---------- traje_2: calças (cintura + pernas)
    img = Image.new("RGBA", (64, 32), (0, 0, 0, 0)); px = img.load()
    for nome, rect in faces_caixa(16, 16, 8, 12, 4).items():
        x0, y0, w, h = rect
        if nome in ("cima", "baixo"):
            continue
        for y in range(y0 + h - 3, y0 + h):
            for x in range(x0, x0 + w):
                px[x, y] = clamp(cinza if y == y0 + h - 3 else branco, rnd.randint(-5, 5))
    for nome, rect in faces_caixa(0, 16, 4, 12, 4).items():
        x0, y0, w, h = rect
        if nome == "baixo":
            continue
        y_fim = y0 + h if nome == "cima" else y0 + h - 3
        for y in range(y0, y_fim):
            for x in range(x0, x0 + w):
                px[x, y] = clamp(branco, rnd.randint(-6, 6))
        if nome not in ("cima",):
            for x in range(x0, x0 + w):             # joelheira
                px[x, y0 + 5] = px[x, y0 + 6] = clamp(cinza, rnd.randint(-4, 4))
            px[x0, y0 + 2] = laranja + (255,)
    img.save(os.path.join(pasta_modelo, "traje_2.png"))

    # ---------- ícones 16x16
    def icone_de(forma, nome):
        img = Image.new("RGBA", (16, 16), (0, 0, 0, 0)); px = img.load()
        for y, linha in enumerate(forma):
            for x, ch in enumerate(linha):
                cor = {"W": branco, "G": cinza, "D": escuro, "O": laranja, "B": (60, 200, 230),
                       "R": (230, 50, 50)}.get(ch)
                if cor:
                    px[x, y] = cor + (255,)
        img.save(os.path.join(pasta_itens, nome))

    icone_de([
        "                ",
        "  GGGG    GGGG  ",
        " GWWWWG  GWWWWG ",
        " GWWWWWGGWWWWWG ",
        " GOWWWWWWWWWWOG ",
        " GWWWDDDDDWWWWG ",
        "  GWWDRDBDWWWG  ",
        "   GWDDDDDWWG   ",
        "   GWWWWWWWWG   ",
        "   GWWWWWWWWG   ",
        "   GGGGGGGGGG   ",
        "   GWWWWWWWWG   ",
        "   GWWWWWWWWG   ",
        "    GGGGGGGG    ",
        "                ",
        "                "], "peitoral_espacial.png")
    icone_de([
        "                ",
        "   GGGGGGGGGG   ",
        "   GWWWWWWWWG   ",
        "   GGGGGGGGGG   ",
        "   GWWWWGWWWG   ",
        "   GWWWG GWWWG  ",
        "   GOWWG GWWOG  ",
        "   GWWWG GWWWG  ",
        "   GGGGG GGGGG  ",
        "   GGGGG GGGGG  ",
        "   GWWWG GWWWG  ",
        "   GWWWG GWWWG  ",
        "   GWWWG GWWWG  ",
        "   GGGGG GGGGG  ",
        "                ",
        "                "], "calcas_espaciais.png")
    icone_de([
        "                ",
        "                ",
        "                ",
        "                ",
        "  GGGG    GGGG  ",
        "  GWWG    GWWG  ",
        "  GWWG    GWWG  ",
        "  GOOG    GOOG  ",
        "  GWWG    GWWG  ",
        "  GWWGG   GWWGG ",
        " GGGGGGG GGGGGGG",
        " GGGGGGG GGGGGGG",
        " DDDDDDD DDDDDDD",
        "                ",
        "                ",
        "                "], "botas_espaciais.png")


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
    alien(os.path.join(RP, "textures/entity/alienzinho.png"), ALIEN_VERDE)
    alien(os.path.join(RP, "textures/entity/guardiao_alien.png"), ALIEN_GUARDIAO)
    bancada(os.path.join(RP, "textures/blocks"))
    regolito(os.path.join(RP, "textures/blocks/regolito.png"))
    traje(os.path.join(RP, "textures/models/armor"), os.path.join(RP, "textures/items"))
    icone(os.path.join(RP, "pack_icon.png"))
    icone(os.path.join(ROOT, "packs", "BP", "pack_icon.png"))
    print("texturas OK")


if __name__ == "__main__":
    main()
