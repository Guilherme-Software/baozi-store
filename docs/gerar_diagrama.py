"""Gera o Diagrama de Caso de Uso UML da API REST da Baozi Store."""

import os
from PIL import Image, ImageDraw, ImageFont

LARGURA, ALTURA = 1180, 1430
BRANCO = (255, 255, 255)
PRETO = (25, 25, 25)
CINZA = (120, 120, 120)
CINZA_CLARO = (170, 170, 170)
AZUL = (31, 78, 121)
FUNDO_ELIPSE = (233, 241, 249)

FONTES_WIN = r"C:\Windows\Fonts"


def fonte(nome, tamanho):
    caminho = os.path.join(FONTES_WIN, nome)
    if os.path.exists(caminho):
        return ImageFont.truetype(caminho, tamanho)
    return ImageFont.load_default()


f_titulo = fonte("arialbd.ttf", 30)
f_grupo = fonte("arialbd.ttf", 21)
f_caso = fonte("arial.ttf", 19)
f_ator = fonte("arialbd.ttf", 20)

img = Image.new("RGB", (LARGURA, ALTURA), BRANCO)
d = ImageDraw.Draw(img)


def centralizar(texto, fnt):
    caixa = d.textbbox((0, 0), texto, font=fnt)
    return caixa[2] - caixa[0], caixa[3] - caixa[1]


def texto_centro(x, y, texto, fnt, cor=PRETO):
    w, h = centralizar(texto, fnt)
    d.text((x - w / 2, y - h / 2 - 3), texto, font=fnt, fill=cor)


# ---------------------------------------------------------------- fronteira
BX0, BY0, BX1, BY1 = 400, 70, 1130, 1370
d.rectangle([BX0, BY0, BX1, BY1], outline=AZUL, width=3)
texto_centro((BX0 + BX1) / 2, BY0 + 34, "API REST - Baozi Store", f_titulo, AZUL)
d.line([BX0, BY0 + 62, BX1, BY0 + 62], fill=AZUL, width=2)

# ---------------------------------------------------------------- ator
AX, AY = 160, 760
d.ellipse([AX - 26, AY - 96, AX + 26, AY - 44], outline=PRETO, width=3)   # cabeca
d.line([AX, AY - 44, AX, AY + 26], fill=PRETO, width=3)                   # tronco
d.line([AX - 48, AY - 16, AX + 48, AY - 16], fill=PRETO, width=3)         # bracos
d.line([AX, AY + 26, AX - 38, AY + 94], fill=PRETO, width=3)              # perna esq
d.line([AX, AY + 26, AX + 38, AY + 94], fill=PRETO, width=3)              # perna dir
texto_centro(AX, AY + 126, "Usuário da API", f_ator)

# ---------------------------------------------------------------- casos de uso
grupos = [
    ("CLIENTE", [
        "Cadastrar cliente",
        "Consultar cliente por ID",
        "Listar todos os clientes",
        "Atualizar cliente",
        "Excluir cliente",
    ]),
    ("PRODUTO", [
        "Cadastrar produto",
        "Consultar produto por ID",
        "Listar todos os produtos",
        "Atualizar produto",
        "Excluir produto",
    ]),
    ("PEDIDO", [
        "Registrar pedido",
        "Consultar pedido por ID",
        "Listar todos os pedidos",
        "Atualizar pedido",
        "Excluir pedido",
    ]),
]

CX = (BX0 + BX1) / 2
ELIPSE_W, ELIPSE_H = 400, 58
PASSO = 66

y = BY0 + 110
pontos_conexao = []

for nome_grupo, casos in grupos:
    texto_centro(CX, y, nome_grupo, f_grupo, CINZA)
    y += 48
    for caso in casos:
        x0, x1 = CX - ELIPSE_W / 2, CX + ELIPSE_W / 2
        y0, y1 = y - ELIPSE_H / 2, y + ELIPSE_H / 2
        d.ellipse([x0, y0, x1, y1], fill=FUNDO_ELIPSE, outline=AZUL, width=2)
        texto_centro(CX, y, caso, f_caso)
        pontos_conexao.append((x0 + 6, y))
        y += PASSO
    y += 20

# ---------------------------------------------------------------- associacoes
for px, py in pontos_conexao:
    d.line([AX + 52, AY - 16, px, py], fill=CINZA_CLARO, width=1)

# redesenha ator por cima das linhas
d.ellipse([AX - 26, AY - 96, AX + 26, AY - 44], fill=BRANCO, outline=PRETO, width=3)
d.line([AX, AY - 44, AX, AY + 26], fill=PRETO, width=3)
d.line([AX - 48, AY - 16, AX + 48, AY - 16], fill=PRETO, width=3)
d.line([AX, AY + 26, AX - 38, AY + 94], fill=PRETO, width=3)
d.line([AX, AY + 26, AX + 38, AY + 94], fill=PRETO, width=3)

destino = os.path.join(os.path.dirname(os.path.abspath(__file__)), "diagrama-caso-de-uso.png")
img.save(destino, "PNG")
print("Diagrama gerado em:", destino)
