"""Vídeo narrado (tipografia cinética, padrão Mosima): tributação da venda de imóveis por PESSOA JURÍDICA, para corretores.

Reaproveita o motor de video_narrado_tributacao.py (sprites, cards, animação, render e mixagem).
Uso: python3 video_narrado_tributacao_pj.py previas | render | capa
"""
import os, sys
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import video_narrado_tributacao as B
from video_narrado_tributacao import (W, M, VERDE, COBRE, CINZA, CARVAO, F, Palavras, Sprite, kicker, card,
                                      rodape, P, spr_texto, sombra_card, multiply)

B.PROJ = os.path.join(B.RAIZ, "projetos", "tributacao-venda-imoveis-pj")
B.SAIDA = os.path.join(B.PROJ, "saida"); os.makedirs(B.SAIDA, exist_ok=True)
B.NOME = "tributacao-venda-imoveis-pj"
B.NARRA = [
    "Corretor, quando quem vende o imóvel é uma empresa, a conta muda. E muda muito.",
    "Tudo depende de onde o imóvel está no balanço. No estoque, de quem compra e vende imóveis, o imposto incide sobre o preço: cerca de seis por cento, no lucro presumido. Imóvel de uso ou de aluguel paga sobre o lucro: até trinta e quatro por cento.",
    "Exemplo: comprado por trezentos mil, vendido por quinhentos mil. Na pessoa física, trinta mil de imposto. Na empresa, com o imóvel no estoque, perto de trinta mil. Fora do estoque, até sessenta e oito mil.",
    "Atenção: no estoque, o imposto é sobre o preço. Vendeu sem lucro, paga do mesmo jeito. E mudar o imóvel de conta às vésperas da venda chama a atenção da Receita.",
    "Em dois mil e vinte e sete, PIS e Cofins dão lugar à C-B-S. A empresa que vende imóveis paga com redução de cinquenta por cento, e desconta o redutor de ajuste. O imposto de renda continua.",
    "Na captação, pergunte o regime tributário da empresa, e se o imóvel está no estoque ou no imobilizado. E envolva o contador antes da proposta, não depois da escritura.",
    "Antes de vender pela empresa, oriente seu cliente a falar com o advogado de sua confiança.",
]
B.AUD = [B.dur_audio(i) for i in range(7)]
q = B.quando


def tabela(els, y0, linhas, alturas, t_painel):
    wpan = W - 2 * M; hpan = sum(alturas) + 40
    pan, pad = sombra_card(wpan, hpan); els.append(Sprite(pan, M - pad, y0 - pad, t_painel, sobe=12))
    yy = y0 + 20
    for (rot, val, est, t0), hh in zip(linhas, alturas):
        im = Image.new("RGBA", (wpan - 70, hh), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        fr = F("Bold", 38); fv = F("Black", 56 if est == "x" else 48)
        if est == "x": d.rounded_rectangle([-10, 6, wpan - 60, hh - 6], 18, fill="#F6EDE7")
        elif est != "primeira": d.line([(0, 2), (wpan - 70, 2)], fill="#E6E3DC", width=2)
        tit, sub = rot.split("\n")
        d.text((10, hh // 2 - 4), tit, font=fr, fill=VERDE, anchor="ls")
        d.text((10, hh // 2 + 8), sub, font=F("Regular", 31), fill=CARVAO, anchor="lt")
        d.text((wpan - 90, hh // 2), val, font=fv, fill=COBRE if est == "x" else VERDE, anchor="rm")
        els.append(Sprite(im, M + 35, yy, t0, sobe=14)); yy += hh
    return yy


def cena(i):
    els = []; Y_K, Y_T = 250, 318
    if i == 0:
        els.append(Sprite(kicker("Para corretores de imóveis"), M, Y_K, 0.0, sobe=0))
        tit = Palavras([P("Quando quem"), P("vende o imóvel"), P("é uma"), P("empresa?", COBRE, "sub")], 470, 0.15, tam=104)
        els.append(tit)
        f = F("Regular", 40)
        for k, l in enumerate(["Holdings, construtoras e", "empresas com imóveis."]):
            els.append(Sprite(spr_texto(l, f, CARVAO), M, tit.y_fim + 60 + k * 54, q(0, "a conta muda")))
    elif i == 1:
        els.append(Sprite(kicker("Onde o imóvel está no balanço"), M, Y_K, 0.0, sobe=0))
        tit = Palavras([P("Estoque ou"), P("imobilizado?")], Y_T, 0.1); els.append(tit)
        c1, p1 = card("E", "Imposto sobre\no preço de venda", "empresa que compra e vende\nimóveis, no lucro presumido", rotulo="ESTOQUE", grande="~6%")
        c2, p2 = card("I", "Imposto sobre\no lucro da venda", "imóvel de uso ou de aluguel", rotulo="IMOBILIZADO · ATÉ", grande="34%")
        y1 = tit.y_fim + 50
        els.append(Sprite(c1, M - p1, y1 - p1, q(1, "no estoque")))
        els.append(Sprite(c2, M - p2, y1 + c1.height - 2 * p1 + 36 - p2, q(1, "imóvel de uso")))
        els.append(rodape("Estoque (presumido): IRPJ 1,2% + CSLL 1,08% + PIS/Cofins 3,65% = 5,93%;\naté 6,73% com o adicional. Imobilizado: IRPJ 15% + 10% + CSLL 9%.", 1462, q(1, "imóvel de uso") + 0.6))
    elif i == 2:
        els.append(Sprite(kicker("Compra R$ 300 mil · venda R$ 500 mil"), M, Y_K, 0.0, sobe=0))
        tit = Palavras([P("Mesmo imóvel,"), P("três contas", COBRE, "sub")], Y_T, 0.1); els.append(tit)
        linhas = [("Pessoa física\n15% do lucro", "R$ 30.000", "primeira", q(2, "na pessoa física")),
                  ("Empresa · estoque\ncerca de 5,9% do preço", "R$ 29.650", "", q(2, "na empresa")),
                  ("Empresa · imobilizado\naté 34% do lucro", "até R$ 68.000", "x", q(2, "fora do estoque"))]
        yy = tabela(els, tit.y_fim + 40, linhas, [150, 150, 160], q(2, "exemplo"))
        t_s = q(2, "fora do estoque") + 1.6
        lin = Palavras([P("O mesmo negócio pode"), P("custar") + P("mais que o dobro.", COBRE, "sub")], yy + 60, t_s, tam=56, peso="Bold")
        els.append(lin)
        els.append(rodape("Lucro de R$ 200 mil, sem corretagem; estoque sem adicional do IRPJ.\nImobilizado: custo contábil menos depreciação; adicional só\nsobre o que passar de R$ 60 mil no trimestre.", 1426, t_s + 0.5))
    elif i == 3:
        els.append(Sprite(kicker("Atenção"), M, Y_K, 0.0, sobe=0))
        tit = Palavras([P("Dois riscos"), P("que pouca gente vê", COBRE, "sub")], Y_T, 0.1); els.append(tit)
        dados = [("alerta", "Venda sem lucro também paga", "no estoque, o imposto incide\nsobre o preço, não sobre o lucro", "vendeu sem lucro"),
                 ("alerta", "Mudar de conta às vésperas", "reclassificar o imóvel perto da\nvenda costuma ser questionado", "e mudar o imóvel")]
        y = tit.y_fim + 40
        for tp, t1, s1, tr in dados:
            c, p = card(tp, t1, s1, tit_tam=44); els.append(Sprite(c, M - p, y - p, q(3, tr))); y += c.height - 2 * p + 40
        els.append(rodape("Lucro presumido: Lei 9.249/1995, arts. 15 e 20. Desde 2026, a LC 224/2025\nsoma 10% à presunção sobre a receita acima de R$ 5 milhões por ano.", 1462, q(3, "e mudar o imóvel") + 0.8))
    elif i == 4:
        els.append(Sprite(kicker("Reforma tributária · 2027"), M, Y_K, 0.0, sobe=0))
        tit = Palavras([P("PIS e Cofins saem."), P("Entra a"), ], Y_T, 0.1)
        tit2 = Palavras([[("CBS.", COBRE, "sub")]], Y_T + 100, tit.fim, x=M + tit.f.getlength("Entra a "))
        els += [tit, tit2]
        fl = F("Bold", 28); y = tit.y_fim + 60
        els.append(Sprite(spr_texto("SAI", fl, CINZA, esp=5), M, y, q(4, "pis e cofins"), sobe=0))
        sai = Palavras([[("PIS/Cofins", CINZA, "risco"), ("3,65%", CINZA, "risco")]], y + 44, q(4, "pis e cofins") + 0.2, tam=64, peso="Bold")
        els.append(sai)
        y2 = sai.y_fim + 40
        els.append(Sprite(spr_texto("ENTRA", fl, COBRE, esp=5), M, y2, q(4, "a empresa que vende"), sobe=0))
        ent = Palavras([P("CBS com 50% de redução")], y2 + 44, q(4, "a empresa que vende") + 0.1, tam=64, peso="Bold")
        els.append(ent)
        els.append(Sprite(spr_texto("sobre o preço menos o redutor de ajuste", F("Regular", 38), CARVAO), M, ent.y_fim + 6, q(4, "e desconta")))
        c, p = card("check", "IRPJ e CSLL continuam", "a reforma do consumo não muda\no imposto de renda da empresa", tit_tam=44)
        els.append(Sprite(c, M - p, ent.y_fim + 90 - p, q(4, "o imposto de renda continua")))
        els.append(rodape("LC 214/2025, regime específico de bens imóveis. Alíquota da CBS depende\nde resolução do Senado; o IBS entra de forma gradual até 2033.", 1462, q(4, "o imposto de renda continua") + 0.6))
    elif i == 5:
        els.append(Sprite(kicker("Na captação"), M, Y_K, 0.0, sobe=0))
        tit = Palavras([P("O que você"), P("pergunta", COBRE, "sub") + P("à empresa")], Y_T, 0.1); els.append(tit)
        dados = [("1", "Qual o regime tributário?", "lucro presumido, lucro real ou RET", "pergunte o regime"),
                 ("2", "Estoque ou imobilizado?", "a resposta pode dobrar o imposto", "e se o imóvel"),
                 ("3", "Contador antes da proposta", "não depois da escritura", "e envolva")]
        y = tit.y_fim + 40
        for tp, t1, s1, tr in dados:
            c, p = card(tp, t1, s1, tit_tam=44); els.append(Sprite(c, M - p, y - p, q(5, tr))); y += c.height - 2 * p + 40
        els.append(rodape("Imóvel integralizado em holding costuma entrar pelo valor da declaração\n(Lei 9.249/1995, art. 23): custo baixo, ganho maior se estiver no imobilizado.", 1462, q(5, "e envolva") + 0.6))
    elif i == 6:
        tit = Palavras([P("Antes de vender"), P("pela empresa, oriente"), P("seu cliente a falar"), P("com o") + P("advogado", COBRE, "sub"), P("de sua confiança.", COBRE, "sub")],
                       400, 0.1, tam=84, centro=True)
        els.append(tit)
        els.append(("logo", tit.y_fim + 90, q(6, "advogado") + 0.4))
    return els


def capa():
    im = Image.new("RGBA", (W, B.H), B.FUNDO); d = ImageDraw.Draw(im)
    im.alpha_composite(kicker("Para corretores de imóveis"), (M, 420))
    tit = Palavras([P("Venda pela"), P("empresa:"), P("6% ou 34%?", COBRE, "sub")], 490, -10, tam=110)
    tit.desenhar(im, d, 99)
    y = tit.y_fim + 50; c, p = card("E", "Estoque ou\nimobilizado?", "a resposta pode dobrar o imposto", rotulo="O QUE DEFINE A CONTA")
    im.alpha_composite(c, (M - p, y - p))
    f = F("Regular", 40)
    for k, l in enumerate(["O que perguntar à empresa", "antes da proposta"]):
        d.text((M, y + c.height - 2 * p + 50 + k * 54), l, font=f, fill=CARVAO)
    im = im.convert("RGB"); multiply(im, B.MONO, W - M - 104, 80)
    multiply(im, B.LOGO, (W - B.LOGO.width) // 2, 1530)
    im.save(os.path.join(B.SAIDA, "capa.png"))


B.cena = cena
B.capa = capa
if __name__ == "__main__":
    {"previas": B.previas, "render": B.render, "capa": capa}[sys.argv[1]]()
