#!/usr/bin/env python3
"""Gera assets/print.png e assets/demo.gif (960x540) com PIL.

Cena: dashboard escuro teal/lima com as três colunas da demo (mercado,
mutirão, desejos), responsáveis e barras de progresso. No GIF, a barra
geral enche e um item ganha o check.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from PIL import Image, ImageDraw, ImageFont  # noqa: E402
from listas_coletivas import core  # noqa: E402

RAIZ = os.path.join(os.path.dirname(__file__), "..")
L, A = 960, 540
BG, VIDRO, BORDA = (3, 32, 28), (13, 66, 60), (45, 120, 110)
TEXTO, MUTED, LIMA, TEAL = (236, 253, 245), (153, 246, 228), (163, 230, 53), (45, 212, 191)


def fonte(tamanho, negrito=False):
    nome = "DejaVuSans-Bold.ttf" if negrito else "DejaVuSans.ttf"
    for pasta in ("/usr/share/fonts/truetype/dejavu/", "/usr/share/fonts/"):
        if os.path.exists(pasta + nome):
            return ImageFont.truetype(pasta + nome, tamanho)
    return ImageFont.load_default()


def cena(fracao):
    """fracao 0..1 anima a barra geral e o check do item em destaque."""
    rel = core.demo()
    img = Image.new("RGB", (L, A), BG)
    dr = ImageDraw.Draw(img)
    dr.ellipse([640, -220, 1120, 260], fill=(17, 94, 89))
    dr.ellipse([-220, 360, 260, 760], fill=(39, 66, 12))
    dr.text((36, 28), "ARA 253 · Listas Coletivas", font=fonte(30, True), fill=TEXTO)
    dr.text((36, 68), "compras, tarefas e desejos em conjunto", font=fonte(16), fill=MUTED)
    for i, rotulo in enumerate(("Todas", "Compras", "Tarefas", "Desejos")):
        x = 560 + i * 98
        cor = LIMA if i == 0 else VIDRO
        dr.rounded_rectangle([x, 34, x + 88, 66], 16, fill=cor, outline=BORDA)
        dr.text((x + 12, 42), rotulo, font=fonte(14, i == 0),
                fill=(26, 46, 5) if i == 0 else TEXTO)
    # números grandes
    numeros = [(f"{rel['progresso_pct']:.0f}%", "progresso geral"),
               (str(rel["abertos"]), "itens abertos"),
               (rel["custo_aberto"], "custo aberto"),
               (str(len(rel["duplicados"])), "duplicado")]
    for i, (valor, rotulo) in enumerate(numeros):
        x = 36 + i * 228
        dr.rounded_rectangle([x, 104, x + 212, 188], 18, fill=VIDRO, outline=BORDA)
        dr.text((x + 18, 118), valor, font=fonte(34, True), fill=LIMA if i == 0 else TEXTO)
        dr.text((x + 18, 160), rotulo, font=fonte(14), fill=MUTED)
    dr.rounded_rectangle([36, 198, 924, 212], 7, fill=(19, 78, 74))
    largura = int(888 * (rel["progresso_pct"] / 100) * fracao)
    if largura > 14:
        dr.rounded_rectangle([36, 198, 36 + largura, 212], 7, fill=LIMA)
    # colunas
    for ci, lista in enumerate(rel["listas"]):
        x = 36 + ci * 304
        dr.rounded_rectangle([x, 232, x + 288, 504], 18, fill=VIDRO, outline=BORDA)
        dr.text((x + 16, 246), lista["lista"], font=fonte(17, True), fill=TEXTO)
        dr.text((x + 16, 272), f"{lista['feitos']}/{lista['total']} feitos",
                font=fonte(13), fill=MUTED)
        dr.rounded_rectangle([x + 16, 294, x + 272, 304], 5, fill=(19, 78, 74))
        cheia = int(256 * lista["progresso_pct"] / 100)
        if cheia > 10:
            dr.rounded_rectangle([x + 16, 294, x + 16 + cheia, 304], 5, fill=TEAL)
        for ii, item in enumerate(lista["itens"][:3]):
            y = 318 + ii * 60
            feito = item["feito"] or (ci == 0 and ii == 0 and fracao > 0.75)
            dr.rounded_rectangle([x + 14, y, x + 274, y + 50], 12,
                                 fill=(4, 40, 36), outline=BORDA)
            dr.rounded_rectangle([x + 24, y + 15, x + 44, y + 35], 5,
                                 fill=LIMA if feito else None, outline=TEAL, width=2)
            if feito:
                dr.line([(x + 28, y + 25), (x + 33, y + 31), (x + 41, y + 19)],
                        fill=(26, 46, 5), width=3)
            titulo = item["titulo"][:30]
            dr.text((x + 54, y + 8), titulo, font=fonte(14, True),
                    fill=MUTED if feito else TEXTO)
            dr.text((x + 54, y + 29), f"{item['responsavel']} · {item['prioridade']}",
                    font=fonte(12), fill=TEAL)
    return img


def main():
    os.makedirs(os.path.join(RAIZ, "assets"), exist_ok=True)
    cena(1.0).save(os.path.join(RAIZ, "assets", "print.png"))
    quadros = [cena(f / 11) for f in range(12)]
    quadros[0].save(os.path.join(RAIZ, "assets", "demo.gif"), save_all=True,
                    append_images=quadros[1:], duration=140, loop=0)
    print("assets/print.png e assets/demo.gif gerados")


if __name__ == "__main__":
    main()
