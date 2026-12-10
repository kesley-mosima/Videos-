"""Vídeo narrado (tipografia cinética, padrão Mosima): empresa vendendo imóvel — hoje (6,73%) x 2027 (CBS) x 2033 (IBS+CBS).

Premissas: lucro presumido, imóvel no estoque, venda R$ 500 mil, custo (redutor de ajuste) R$ 300 mil,
adicional do IRPJ integral, CBS de referência 10,5% (Senado, dez/2026), 10,4% em 2027, IBS+CBS ~26,5% em 2033 (projeção), redução de 50%.
Reusa o motor de video_narrado_tributacao.py.  Uso: python3 video_narrado_pj_hoje_2027.py previas | render | capa
"""
import os, sys
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import video_narrado_tributacao as B
from video_narrado_tributacao import (W, M, VERDE, COBRE, CINZA, CARVAO, F, Palavras, Sprite, kicker, card,
                                      rodape, P, spr_texto, sombra_card, multiply)

B.PROJ = os.path.join(B.RAIZ, "projetos", "pj-hoje-2027")
B.SAIDA = os.path.join(B.PROJ, "saida"); os.makedirs(B.SAIDA, exist_ok=True)
B.NOME = "empresa-venda-imovel-hoje-2027"
B.AUDIO = "audio-sintetico"   # a pasta audio/ guarda a narração gravada pelo advogado
B.NARRA = [
    "Corretor, empresa vendendo imóvel: quanto paga hoje? E quanto vai pagar em dois mil e vinte e sete?",
    "Hoje, no lucro presumido, com o imóvel no estoque, são cinco tributos sobre o preço. Imposto de renda, um vírgula dois por cento. Adicional, até zero vírgula oito. C-S-L-L, um vírgula zero oito. PIS e Cofins, três vírgula sessenta e cinco. Total: até seis vírgula setenta e três por cento.",
    "Numa venda de quinhentos mil, são até trinta e três mil, seiscentos e cinquenta reais. Com lucro, ou sem lucro.",
    "Em dois mil e vinte e sete, PIS e Cofins saem. Entra a C-B-S, com redução de cinquenta por cento, sobre o preço menos o redutor de ajuste, que em geral é o custo do imóvel. O I-B-S fica quase zerado até dois mil e vinte e oito. Imposto de renda e C-S-L-L continuam.",
    "No mesmo exemplo, com o imóvel comprado por trezentos mil, a C-B-S incide sobre duzentos mil. Cerca de dez mil e quatrocentos. O total cai para perto de vinte e cinco mil e oitocentos.",
    "Mas o salto vem depois. Em dois mil e trinta e três, com o I-B-S completo, o total passa de quarenta mil. E, se o custo for baixo, o redutor é pequeno, e o imposto sobe mais. Por isso, documente o custo de cada imóvel ainda em dois mil e vinte e seis.",
    "Antes de vender pela empresa, oriente seu cliente a falar com o advogado de sua confiança.",
]
B.AUD = [B.dur_audio(i) for i in range(7)]
q = B.quando
WP = W - 2 * M


def linha_tab(cols, hh, est="", fontes=None):
    """cols: [(texto, x, ancora, cor, fonte)] ; desenha uma linha de tabela."""
    im = Image.new("RGBA", (WP - 70, hh), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if est == "x": d.rounded_rectangle([-10, 6, WP - 60, hh - 6], 18, fill="#F6EDE7")
    elif est == "sep": d.line([(0, 2), (WP - 70, 2)], fill="#E6E3DC", width=2)
    for txt, x, anc, cor, f in cols:
        d.text((x, hh // 2), txt, font=f, fill=cor, anchor=anc)
    return im


def cena(i):
    els = []; Y_K, Y_T = 250, 318
    fb, fr, fv, fvx = F("Bold", 40), F("Regular", 32), F("Black", 50), F("Black", 60)
    if i == 0:
        els.append(Sprite(kicker("Para corretores de imóveis"), M, Y_K, 0.0, sobe=0))
        tit = Palavras([P("Empresa vendendo"), P("imóvel: quanto"), P("paga hoje e em"), P("2027?", COBRE, "sub")], 470, 0.15, tam=104)
        els.append(tit)
        f = F("Regular", 40)
        for k, l in enumerate(["Lucro presumido,", "imóvel no estoque."]):
            els.append(Sprite(spr_texto(l, f, CARVAO), M, tit.y_fim + 60 + k * 54, q(0, "e quanto")))
    elif i == 1:
        els.append(Sprite(kicker("Hoje · lucro presumido · estoque"), M, Y_K, 0.0, sobe=0))
        tit = Palavras([P("Cinco tributos"), P("sobre o preço")], Y_T, 0.1); els.append(tit)
        y0 = tit.y_fim + 40
        linhas = [("IRPJ", "15% × 8%", "1,20%", "", "imposto de renda,"),
                  ("Adicional IRPJ", "10% × 8%", "0,80%", "sep", "adicional"),
                  ("CSLL", "9% × 12%", "1,08%", "sep", "c-s-l-l"),
                  ("PIS + Cofins", "0,65% + 3,00%", "3,65%", "sep", "pis e cofins"),
                  ("Total", "sobre o preço", "6,73%", "x", "total:")]
        alt = [118, 118, 118, 118, 140]; hpan = sum(alt) + 40
        pan, pad = sombra_card(WP, hpan); els.append(Sprite(pan, M - pad, y0 - pad, q(1, "são cinco"), sobe=12))
        yy = y0 + 20
        for (a, b, c, est, tr), hh in zip(linhas, alt):
            cols = [(a, 10, "lm", VERDE, fb), (b, 360, "lm", CARVAO, fr), (c, WP - 90, "rm", COBRE if est == "x" else VERDE, fvx if est == "x" else fv)]
            els.append(Sprite(linha_tab(cols, hh, est), M + 35, yy, q(1, tr), sobe=14)); yy += hh
        els.append(rodape("Lei 9.249/1995, arts. 15 e 20. Adicional só sobre a base que passa de\nR$ 60 mil no trimestre: sem ele, 5,93%. LC 224/2025: presunção\nmaior sobre a receita acima de R$ 5 milhões por ano.", 1426, q(1, "total:") + 0.5))
    elif i == 2:
        els.append(Sprite(kicker("Hoje, em reais"), M, Y_K, 0.0, sobe=0))
        tit = Palavras([P("Venda de"), P("R$ 500 mil")], Y_T, 0.1); els.append(tit)
        conta = Palavras([[("×", CARVAO, None), ("6,73%", CARVAO, None)]], tit.y_fim + 60, q(2, "são até") - 0.3, tam=72, peso="Bold")
        res = Palavras([[("R$", COBRE, "sub"), ("33.650", COBRE, "sub")]], conta.y_fim + 20, q(2, "são até") + 0.3, tam=150, peso="Black")
        sint = Palavras([P("Com lucro"), P("ou sem lucro.", COBRE)], res.y_fim + 120, q(2, "com lucro"), tam=72, peso="Black")
        els += [conta, res, sint]
        els.append(rodape("O imposto incide sobre o preço: venda com prejuízo também paga.", 1490, q(2, "com lucro") + 0.6))
    elif i == 3:
        els.append(Sprite(kicker("2027 · reforma tributária"), M, Y_K, 0.0, sobe=0))
        tit = Palavras([P("PIS e Cofins saem."), P("Entra a")], Y_T, 0.1)
        tit2 = Palavras([[("CBS.", COBRE, "sub")]], Y_T + 100, tit.fim, x=M + tit.f.getlength("Entra a "))
        els += [tit, tit2]
        fl = F("Bold", 28); y = tit.y_fim + 50
        els.append(Sprite(spr_texto("SAI", fl, CINZA, esp=5), M, y, q(3, "pis e cofins saem"), sobe=0))
        sai = Palavras([[("PIS", CINZA, "risco"), ("+", CINZA, "risco"), ("Cofins:", CINZA, "risco"), ("3,65%", CINZA, "risco")]], y + 42, q(3, "pis e cofins saem") + 0.2, tam=62, peso="Bold")
        y2 = sai.y_fim + 30
        ent_l = Sprite(spr_texto("ENTRA", fl, COBRE, esp=5), M, y2, q(3, "entra a"), sobe=0)
        ent = Palavras([P("CBS: 10,4% × 50% = 5,2%")], y2 + 42, q(3, "entra a") + 0.1, tam=62, peso="Bold")
        sub = Sprite(spr_texto("sobre o preço menos o redutor de ajuste", F("Regular", 38), CARVAO), M, ent.y_fim + 4, q(3, "sobre o preço"))
        ibs = Sprite(spr_texto("IBS: quase zero até 2028", F("Bold", 40), VERDE), M, ent.y_fim + 74, q(3, "o i-b-s"))
        els += [sai, ent_l, ent, sub, ibs]
        c, p = card("check", "IRPJ + CSLL continuam", "até 3,08% sobre o preço", tit_tam=44)
        els.append(Sprite(c, M - p, ent.y_fim + 160 - p, q(3, "imposto de renda e")))
        els.append(rodape("CBS: 10,5% fixada pelo Senado (dez/2026), menos 0,1 ponto em 2027\n(TCU havia calculado 11,3%). LC 214/2025: redução de 50%.", 1462, q(3, "imposto de renda e") + 0.5))
    elif i == 4:
        els.append(Sprite(kicker("Venda R$ 500 mil · custo R$ 300 mil"), M, Y_K, 0.0, sobe=0))
        tit = Palavras([P("Hoje x"), P("2027", COBRE, "sub")], Y_T, 0.1); els.append(tit)
        y0 = tit.y_fim + 40; fh = F("Bold", 30)
        X1, X2 = WP - 370, WP - 90
        rot = [("IRPJ + adicional", "R$ 10.000", "R$ 10.000"), ("CSLL", "R$ 5.400", "R$ 5.400"),
               ("PIS/Cofins", "R$ 18.250", "—"), ("CBS · 5,2% × R$ 200 mil", "—", "R$ 10.400"), ("IBS", "—", "~0")]
        alt = [70] + [106] * 5 + [130]; hpan = sum(alt) + 40
        pan, pad = sombra_card(WP, hpan); els.append(Sprite(pan, M - pad, y0 - pad, 0.3, sobe=12))
        t_hoje = 0.5; t_27 = q(4, "a c-b-s incide"); t_tot = q(4, "o total cai")
        yy = y0 + 20
        # base: cabeçalho + rótulos + coluna "Hoje"
        base = Image.new("RGBA", (WP - 70, sum(alt[:-1])), (0, 0, 0, 0)); yb = 0
        hd = linha_tab([("HOJE", X1, "rm", CINZA, fh)], alt[0]); base.alpha_composite(hd, (0, yb)); yb += alt[0]
        for (a, h, _), hh in zip(rot, alt[1:-1]):
            base.alpha_composite(linha_tab([(a, 10, "lm", VERDE, F("Bold", 36)), (h, X1, "rm", CARVAO, F("Bold", 40))], hh, "sep"), (0, yb)); yb += hh
        els.append(Sprite(base, M + 35, yy, t_hoje, sobe=10))
        col = Image.new("RGBA", (WP - 70, sum(alt[:-1])), (0, 0, 0, 0)); yb = 0
        col.alpha_composite(linha_tab([("2027", X2, "rm", COBRE, fh)], alt[0]), (0, yb)); yb += alt[0]
        for (_, _, v), hh in zip(rot, alt[1:-1]):
            col.alpha_composite(linha_tab([(v, X2, "rm", VERDE, F("Black", 40))], hh), (0, yb)); yb += hh
        els.append(Sprite(col, M + 35, yy, t_27, sobe=10))
        tot = linha_tab([("Total", 10, "lm", VERDE, F("Black", 40)), ("R$ 33.650", X1, "rm", CARVAO, F("Black", 40)),
                         ("~R$ 25.800", X2, "rm", COBRE, F("Black", 42))], alt[-1], "x")
        els.append(Sprite(tot, M + 35, yy + sum(alt[:-1]), t_tot, sobe=14))
        els.append(rodape("Redutor de ajuste = custo de aquisição atualizado (compra de pessoa física).\nRedutor social não considerado. Projeção, sujeita à regulamentação.", 1462, t_tot + 0.6))
    elif i == 5:
        els.append(Sprite(kicker("E depois de 2027"), M, Y_K, 0.0, sobe=0))
        tit = Palavras([P("O salto"), P("vem depois", COBRE, "sub")], Y_T, 0.1); els.append(tit)
        barras = [("Hoje", 33650, "R$ 33.650", CINZA, 0.4), ("2027", 25800, "~R$ 25.800", VERDE, 0.8),
                  ("2033", 41900, "mais de R$ 40 mil", COBRE, q(5, "em dois mil e trinta"))]
        y = tit.y_fim + 40; wmax = WP - 400
        for rot, v, txt, cor, t0 in barras:
            im = Image.new("RGBA", (WP, 100), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
            d.text((0, 22), rot, font=F("Bold", 36), fill=VERDE, anchor="lm")
            wb = int(wmax * v / 41900); d.rounded_rectangle([0, 46, wb, 92], 14, fill=cor)
            d.text((wb + 20, 69), txt, font=F("Black", 40), fill=COBRE if rot == "2033" else VERDE, anchor="lm")
            els.append(Sprite(im, M, y, t0, sobe=12)); y += 112
        dados = [("alerta", "Custo baixo, imposto maior", "redutor pequeno = base maior", "e, se o custo"),
                 ("1", "Documente o custo em 2026", "estoque em 31/12/2026: custo\natualizado ou valor de referência", "por isso")]
        y += 20
        for tp, t1, s1, tr in dados:
            c, p = card(tp, t1, s1, tit_tam=42); els.append(Sprite(c, M - p, y - p, q(5, tr))); y += c.height - 2 * p + 30
        els.append(rodape("2033: IBS + CBS com redução de 50% sobre R$ 200 mil, mais IRPJ e CSLL.\nProjeção: alíquota combinada ainda indefinida (26,5% ou mais).", 1475, q(5, "por isso") + 0.6))
    elif i == 6:
        tit = Palavras([P("Antes de vender"), P("pela empresa, oriente"), P("seu cliente a falar"), P("com o") + P("advogado", COBRE, "sub"), P("de sua confiança.", COBRE, "sub")],
                       400, 0.1, tam=84, centro=True)
        els.append(tit)
        els.append(("logo", tit.y_fim + 90, q(6, "advogado") + 0.4))
    return els


def capa():
    im = Image.new("RGBA", (W, B.H), B.FUNDO); d = ImageDraw.Draw(im)
    im.alpha_composite(kicker("Para corretores de imóveis"), (M, 420))
    tit = Palavras([P("Empresa vende"), P("imóvel: hoje"), P("e em"), ], 490, -10, tam=110)
    tit.desenhar(im, d, 99)
    t2 = Palavras([[("2027", COBRE, "sub")]], 490 + 2 * int(110 * 1.14), -10, tam=110, x=M + tit.f.getlength("e em "))
    t2.desenhar(im, d, 99)
    y = tit.y_fim + 50; c, p = card("E", "Hoje: até 6,73%\nsobre o preço", "e o que muda com CBS e IBS", rotulo="LUCRO PRESUMIDO · ESTOQUE")
    im.alpha_composite(c, (M - p, y - p))
    f = F("Regular", 40)
    for k, l in enumerate(["Tributo por tributo,", "com exemplo em reais"]):
        d.text((M, y + c.height - 2 * p + 50 + k * 54), l, font=f, fill=CARVAO)
    im = im.convert("RGB"); multiply(im, B.MONO, W - M - 104, 80)
    multiply(im, B.LOGO, (W - B.LOGO.width) // 2, 1530)
    im.save(os.path.join(B.SAIDA, "capa.png"))


B.cena = cena
if __name__ == "__main__":
    {"previas": B.previas, "render": B.render, "capa": capa}[sys.argv[1]]()
