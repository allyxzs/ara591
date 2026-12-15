"""Gera assets/logo.svg, assets/print.png e assets/demo.gif com PIL.

Desenha a mesma cena da página: tabuleiro de madeira jogável sobre feltro
verde, relógio de xadrez ao lado e quadros da súmula. O GIF mostra lances
sendo jogados (e2–e4, e7–e5, Cf3) com o relógio alternando.
"""
import os

from PIL import Image, ImageDraw, ImageFont

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
ASSETS = os.path.join(RAIZ, "assets")
FONTE = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONTE_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
MONO_B = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"

GLIFOS = {"K": "♚", "Q": "♛", "R": "♜", "B": "♝", "N": "♞", "P": "♟"}
INICIAL = list("rnbqkbnr" + "pppppppp" + " " * 32 + "PPPPPPPP" + "RNBQKBNR")


def fonte(caminho, tamanho):
    return ImageFont.truetype(caminho, tamanho)


def desenhar_peca(d, peca, cx, cy, tamanho):
    glifo = GLIFOS[peca.upper()]
    f = fonte(FONTE, tamanho)
    branca = peca.isupper()
    cor = (253, 253, 248) if branca else (23, 19, 16)
    contorno = (30, 22, 14) if branca else (240, 226, 196)
    for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2), (0, 3)):
        d.text((cx + dx, cy + dy), glifo, font=f, fill=contorno, anchor="mm")
    d.text((cx, cy), glifo, font=f, fill=cor, anchor="mm")


def desenhar_tabuleiro(d, pecas, x0, y0, casa, destaque=()):
    moldura = 26
    d.rounded_rectangle([x0 - moldura, y0 - moldura,
                         x0 + casa * 8 + moldura, y0 + casa * 8 + moldura],
                        radius=10, fill=(94, 58, 30), outline=(44, 26, 10),
                        width=3)
    d.rounded_rectangle([x0 - moldura + 6, y0 - moldura + 6,
                         x0 + casa * 8 + moldura - 6,
                         y0 + casa * 8 + moldura - 6],
                        radius=8, outline=(150, 102, 56), width=2)
    for r in range(8):
        for f in range(8):
            x, y = x0 + f * casa, y0 + r * casa
            cor = (236, 220, 185) if (f + r) % 2 == 0 else (181, 136, 99)
            d.rectangle([x, y, x + casa, y + casa], fill=cor)
            if (r * 8 + f) in destaque:
                d.rectangle([x, y, x + casa, y + casa],
                            outline=(217, 169, 78), width=5)
            if f == 0:
                d.text((x + 4, y + 3), str(8 - r), font=fonte(MONO_B, 13),
                       fill=(181, 136, 99) if cor == (236, 220, 185)
                       else (236, 220, 185))
            if r == 7:
                d.text((x + casa - 13, y + casa - 17), "abcdefgh"[f],
                       font=fonte(MONO_B, 13),
                       fill=(181, 136, 99) if cor == (236, 220, 185)
                       else (236, 220, 185))
            peca = pecas[r * 8 + f]
            if peca.strip():
                desenhar_peca(d, peca, x + casa // 2, y + casa // 2 + 2,
                              int(casa * 0.78))


def desenhar_relogio(d, x, y, tempo_pretas, tempo_brancas, ativo):
    d.rounded_rectangle([x, y, x + 330, y + 168], radius=14,
                        fill=(109, 68, 35), outline=(44, 26, 10), width=3)
    for i, (quem, tempo) in enumerate((("PRETAS", tempo_pretas),
                                       ("BRANCAS", tempo_brancas))):
        bx = x + 18 + i * 158
        pressionado = ativo != quem.lower()
        d.rounded_rectangle([bx + 18, y + 10 + (5 if pressionado else 0),
                             bx + 118, y + 26 + (5 if pressionado else 0)],
                            radius=5, fill=(150, 143, 130) if pressionado
                            else (216, 210, 196), outline=(44, 26, 10), width=2)
        mx = bx
        d.rounded_rectangle([mx, y + 44, mx + 136, y + 148], radius=9,
                            fill=(246, 239, 219), outline=(59, 36, 18), width=3)
        if ativo == quem.lower():
            d.rounded_rectangle([mx - 4, y + 40, mx + 140, y + 152], radius=11,
                                outline=(217, 169, 78), width=4)
        d.text((mx + 68, y + 64), quem, font=fonte(FONTE_B, 13),
               fill=(107, 74, 38), anchor="mm")
        d.text((mx + 68, y + 108), tempo, font=fonte(MONO_B, 40),
               fill=(138, 47, 22) if ativo == quem.lower() else (44, 26, 10),
               anchor="mm")


def quadro(d, x, y, w, h, titulo, linhas):
    d.rounded_rectangle([x, y, x + w, y + h], radius=10, fill=(78, 46, 21),
                        outline=(44, 26, 10), width=2)
    d.text((x + 16, y + 14), titulo, font=fonte(FONTE_B, 15),
           fill=(232, 201, 138))
    d.line([x + 16, y + 42, x + w - 16, y + 42], fill=(200, 170, 120), width=1)
    for i, linha in enumerate(linhas):
        d.text((x + 16, y + 56 + i * 27), linha, font=fonte(SERIF, 18),
               fill=(243, 231, 205))


def cena(pecas, destaque, tempo_p, tempo_b, ativo, estado):
    img = Image.new("RGB", (1240, 780), (29, 61, 44))
    d = ImageDraw.Draw(img)
    for raio in range(520, 0, -40):  # feltro com luz no centro
        tom = 29 + (520 - raio) // 26
        d.ellipse([620 - raio * 1.5, 390 - raio, 620 + raio * 1.5, 390 + raio],
                  fill=(tom, 61 + (520 - raio) // 18, 44))
    d.text((620, 40), "ARA 591 · Xadrez & Tabuleiros",
           font=fonte(SERIF_B, 34), fill=(246, 234, 208), anchor="mm")
    d.text((620, 76), "aberturas, táticas, partidas e clubes de jogo",
           font=fonte(SERIF, 19), fill=(207, 224, 207), anchor="mm")
    desenhar_tabuleiro(d, pecas, 96, 140, 66, destaque)
    d.text((360, 726), estado, font=fonte(SERIF, 19),
           fill=(232, 220, 187), anchor="mm")
    desenhar_relogio(d, 700, 118, tempo_p, tempo_b, ativo)
    quadro(d, 700, 306, 330, 150, "SÚMULA DO CLUBE",
           ["Aproveitamento: 66,7%", "6 partidas · 3V 2E 1D",
            "Melhor abertura: Ruy Lopez"])
    quadro(d, 700, 472, 330, 150, "RATING INFORMADO",
           ["Atual: 1724  (+144)", "Tendência: subindo",
            "Próximo: Clube Central, 19/12"])
    desenhar_peca(d, "N", 1096, 200, 92)
    d.text((1096, 272), "♞".replace("♞", "est. 2026"), font=fonte(SERIF, 16),
           fill=(217, 169, 78), anchor="mm")
    return img


def mover(pecas, de, para):
    novas = list(pecas)
    novas[para] = novas[de]
    novas[de] = " "
    return novas


def main():
    os.makedirs(ASSETS, exist_ok=True)

    logo = """<svg xmlns="http://www.w3.org/2000/svg" width="240" height="240" viewBox="0 0 240 240">
<rect width="240" height="240" rx="36" fill="#1d3d2c"/>
<g>
<rect x="52" y="52" width="34" height="34" fill="#ecdcb9"/><rect x="86" y="52" width="34" height="34" fill="#b58863"/><rect x="120" y="52" width="34" height="34" fill="#ecdcb9"/><rect x="154" y="52" width="34" height="34" fill="#b58863"/>
<rect x="52" y="86" width="34" height="34" fill="#b58863"/><rect x="86" y="86" width="34" height="34" fill="#ecdcb9"/><rect x="120" y="86" width="34" height="34" fill="#b58863"/><rect x="154" y="86" width="34" height="34" fill="#ecdcb9"/>
<rect x="52" y="120" width="34" height="34" fill="#ecdcb9"/><rect x="86" y="120" width="34" height="34" fill="#b58863"/><rect x="120" y="120" width="34" height="34" fill="#ecdcb9"/><rect x="154" y="120" width="34" height="34" fill="#b58863"/>
<rect x="52" y="154" width="34" height="34" fill="#b58863"/><rect x="86" y="154" width="34" height="34" fill="#ecdcb9"/><rect x="120" y="154" width="34" height="34" fill="#b58863"/><rect x="154" y="154" width="34" height="34" fill="#ecdcb9"/>
</g>
<rect x="44" y="44" width="152" height="152" fill="none" stroke="#6d4423" stroke-width="10"/>
<text x="120" y="152" text-anchor="middle" font-size="104" fill="#171310" stroke="#f0e2c4" stroke-width="1.5">&#9822;</text>
</svg>
"""
    with open(os.path.join(ASSETS, "logo.svg"), "w", encoding="utf-8") as arq:
        arq.write(logo)

    # print: posição após 1.e4 e5 2.Cf3
    pecas = mover(INICIAL, 52, 36)      # e2-e4
    pecas = mover(pecas, 12, 28)        # e7-e5
    pecas = mover(pecas, 62, 45)        # g1-f3
    cena(pecas, (62, 45), "9:41", "9:52", "pretas",
         "2. Cf3 — pretas jogam, relógio correndo").save(
        os.path.join(ASSETS, "print.png"))

    # demo.gif: lances um a um, relógio alternando a cada lance
    quadros = [
        (INICIAL, (), "10:00", "10:00", None, "Brancas jogam — clique na peça"),
        (mover(INICIAL, 52, 36), (52, 36), "10:00", "9:58", "pretas",
         "1. e4 — aperta o relógio"),
        (mover(mover(INICIAL, 52, 36), 12, 28), (12, 28), "9:47", "9:58",
         "brancas", "1... e5"),
        (pecas, (62, 45), "9:47", "9:52", "pretas", "2. Cf3 — sua vez, pretas"),
        (mover(pecas, 1, 18), (1, 18), "9:39", "9:52", "brancas",
         "2... Cc6 — a Ruy Lopez vem aí"),
    ]
    imagens = [cena(p, dest, tp, tb, ativo, estado).resize((930, 585))
               for p, dest, tp, tb, ativo, estado in quadros]
    imagens[0].save(os.path.join(ASSETS, "demo.gif"), save_all=True,
                    append_images=imagens[1:], duration=1100, loop=0)
    print("assets gerados: logo.svg, print.png, demo.gif")


if __name__ == "__main__":
    main()
