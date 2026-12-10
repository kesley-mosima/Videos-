"""Vídeo narrado (tipografia cinética, padrão Mosima): aluguel — pessoa física x empresa, hoje x 2027 x 2033.

Premissas: aluguel comercial de R$ 10 mil/mês; PF no carnê-leão (tabela progressiva, sem deduções);
empresa no lucro presumido (presunção de 32%, sem adicional do IRPJ: base trimestral abaixo de R$ 60 mil);
CBS de referência 10,5% fixada pelo Senado (dez/2026), 10,4% em 2027; locação com redução de 70%;
IBS+CBS ~26,5% em 2033 (projeção). Voz animada (ElevenLabs, "Denys Alves").
Reusa o motor de video_narrado_tributacao.py.  Uso: python3 video_narrado_aluguel_2027.py previas | render | capa
"""
import os, sys
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import video_narrado_tributacao as B
from video_narrado_tributacao import (W, M, VERDE, COBRE, CINZA, CARVAO, F, Palavras, Sprite, kicker, card,
                                      rodape, P, spr_texto, sombra_card, multiply)

B.PROJ = os.path.join(B.RAIZ, "projetos", "aluguel-hoje-2027")
B.SAIDA = os.path.join(B.PROJ, "saida"); os.makedirs(B.SAIDA, exist_ok=True)
B.NOME = "aluguel-hoje-2027"
B.AUDIO = "audio"
B.NARRA = [
    "Corretor, aluguel! Quanto o dono do imóvel paga de imposto hoje? E o que muda em dois mil e vinte e sete?",
    "Pessoa física paga só imposto de renda, no carnê-leão: até vinte e sete e meio por cento. Num aluguel de dez mil, cerca de mil oitocentos e quarenta reais por mês. E em dois mil e vinte e sete? Para a maioria, nada muda. I-B-S e C-B-S só entram a partir de quatro imóveis alugados, com receita acima de duzentos e quarenta mil por ano.",
    "Na empresa, no lucro presumido, são quatro tributos sobre o aluguel. Imposto de renda, quatro vírgula oito por cento. C-S-L-L, dois vírgula oitenta e oito. PIS e Cofins, três vírgula sessenta e cinco. Total: onze vírgula trinta e três por cento.",
    "Em dois mil e vinte e sete, PIS e Cofins saem. Entra a C-B-S, com redução de setenta por cento: três vírgula doze por cento. O I-B-S fica quase zerado até dois mil e vinte e oito. Imposto de renda e C-S-L-L continuam.",
    "Num aluguel de dez mil, a empresa paga hoje mil cento e trinta e três reais. Em dois mil e vinte e sete, cerca de mil e oitenta. Quase igual.",
    "Mas, em dois mil e trinta e três, com o I-B-S completo, passa de mil e quinhentos. Se o inquilino for empresa, ele aproveita o crédito. Se for pessoa física, não. Por isso, revise os contratos de aluguel ainda em dois mil e vinte e seis.",
    "Antes de alugar pela empresa ou pela pessoa física, oriente seu cliente a falar com o advogado de sua confiança.",
]
B.AUD = [B.dur_audio(i) for i in range(7)]
q = B.quando
WP = W - 2 * M


def linha_tab(cols, hh, est=""):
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
        tit = Palavras([P("Aluguel: quanto"), P("o dono paga"), P("hoje e em"), P("2027?", COBRE, "sub")], 470, 0.15, tam=104)
        els.append(tit)
        f = F("Regular", 40)
        for k, l in enumerate(["Pessoa física x empresa,", "com exemplo em reais."]):
            els.append(Sprite(spr_texto(l, f, CARVAO), M, tit.y_fim + 60 + k * 54, q(0, "e o que muda")))
    elif i == 1:
        els.append(Sprite(kicker("Pessoa física · carnê-leão"), M, Y_K, 0.0, sobe=0))
        tit = Palavras([P("Só imposto"), P("de renda")], Y_T, 0.1); els.append(tit)
        big = Palavras([[("até", CARVAO, None), ("27,5%", COBRE, "sub")]], tit.y_fim + 50, q(1, "até vinte") - 0.1, tam=120, peso="Black")
        ex = Sprite(spr_texto("Aluguel de R$ 10 mil: ~R$ 1.840 por mês", F("Bold", 44), VERDE), M, big.y_fim + 40, q(1, "num aluguel"))
        els += [big, ex]
        c, p = card("check", "2027: para a maioria,\nnada muda", "IBS/CBS só a partir de 4 imóveis\nalugados e receita acima de R$ 240 mil/ano",
                    rotulo="REFORMA TRIBUTÁRIA", tit_tam=44)
        els.append(Sprite(c, M - p, big.y_fim + 170 - p, q(1, "para a maioria")))
        els.append(rodape("IR: tabela progressiva 2026, sem deduções (27,5% − R$ 908,73).\nLC 214/2025, art. 251: PF vira contribuinte com mais de 3 imóveis\nlocados e receita acima de R$ 240 mil no ano.", 1430, q(1, "i-b-s e c-b-s") + 0.5))
    elif i == 2:
        els.append(Sprite(kicker("Empresa · lucro presumido"), M, Y_K, 0.0, sobe=0))
        tit = Palavras([P("Quatro tributos"), P("sobre o aluguel")], Y_T, 0.1); els.append(tit)
        y0 = tit.y_fim + 40
        linhas = [("IRPJ", "15% × 32%", "4,80%", "", "imposto de renda"),
                  ("CSLL", "9% × 32%", "2,88%", "sep", "c-s-l-l"),
                  ("PIS + Cofins", "0,65% + 3,00%", "3,65%", "sep", "pis e cofins"),
                  ("Total", "sobre o aluguel", "11,33%", "x", "total:")]
        alt = [118, 118, 118, 140]; hpan = sum(alt) + 40
        pan, pad = sombra_card(WP, hpan); els.append(Sprite(pan, M - pad, y0 - pad, q(2, "são quatro"), sobe=12))
        yy = y0 + 20
        for (a, b, c, est, tr), hh in zip(linhas, alt):
            cols = [(a, 10, "lm", VERDE, fb), (b, 360, "lm", CARVAO, fr), (c, WP - 90, "rm", COBRE if est == "x" else VERDE, fvx if est == "x" else fv)]
            els.append(Sprite(linha_tab(cols, hh, est), M + 35, yy, q(2, tr), sobe=14)); yy += hh
        els.append(rodape("Lei 9.249/1995, arts. 15 e 20 (presunção de 32%). Adicional do IRPJ\n(+3,2%) só se a base passar de R$ 60 mil no trimestre. LC 224/2025:\npresunção maior sobre a receita acima de R$ 5 milhões por ano.", 1426, q(2, "total:") + 0.5))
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
        ent = Palavras([P("CBS: 10,4% × 30% = 3,12%")], y2 + 42, q(3, "entra a") + 0.1, tam=62, peso="Bold")
        sub = Sprite(spr_texto("locação tem redução de 70% na alíquota", F("Regular", 38), CARVAO), M, ent.y_fim + 4, q(3, "com redução"))
        ibs = Sprite(spr_texto("IBS: quase zero até 2028", F("Bold", 40), VERDE), M, ent.y_fim + 74, q(3, "o i-b-s"))
        els += [sai, ent_l, ent, sub, ibs]
        c, p = card("check", "IRPJ + CSLL continuam", "7,68% sobre o aluguel", tit_tam=44)
        els.append(Sprite(c, M - p, ent.y_fim + 160 - p, q(3, "imposto de renda e")))
        els.append(rodape("CBS: 10,5% fixada pelo Senado (dez/2026), menos 0,1 ponto em 2027.\nLC 214/2025: locação com redução de 70%. Residencial: redutor\nsocial de R$ 600 por mês por imóvel.", 1450, q(3, "imposto de renda e") + 0.5))
    elif i == 4:
        els.append(Sprite(kicker("Empresa · aluguel de R$ 10 mil/mês"), M, Y_K, 0.0, sobe=0))
        tit = Palavras([P("Hoje x"), P("2027", COBRE, "sub")], Y_T, 0.1); els.append(tit)
        y0 = tit.y_fim + 40; fh = F("Bold", 30)
        X1, X2 = WP - 370, WP - 90
        rot = [("IRPJ", "R$ 480", "R$ 480"), ("CSLL", "R$ 288", "R$ 288"),
               ("PIS/Cofins", "R$ 365", "—"), ("CBS · 3,12%", "—", "R$ 312"), ("IBS", "—", "~0")]
        alt = [70] + [106] * 5 + [130]; hpan = sum(alt) + 40
        pan, pad = sombra_card(WP, hpan); els.append(Sprite(pan, M - pad, y0 - pad, 0.3, sobe=12))
        t_hoje = 0.5; t_27 = q(4, "em dois mil"); t_tot = q(4, "quase igual")
        yy = y0 + 20
        base = Image.new("RGBA", (WP - 70, sum(alt[:-1])), (0, 0, 0, 0)); yb = 0
        base.alpha_composite(linha_tab([("HOJE", X1, "rm", CINZA, fh)], alt[0]), (0, yb)); yb += alt[0]
        for (a, h, _), hh in zip(rot, alt[1:-1]):
            base.alpha_composite(linha_tab([(a, 10, "lm", VERDE, F("Bold", 36)), (h, X1, "rm", CARVAO, F("Bold", 40))], hh, "sep"), (0, yb)); yb += hh
        els.append(Sprite(base, M + 35, yy, t_hoje, sobe=10))
        col = Image.new("RGBA", (WP - 70, sum(alt[:-1])), (0, 0, 0, 0)); yb = 0
        col.alpha_composite(linha_tab([("2027", X2, "rm", COBRE, fh)], alt[0]), (0, yb)); yb += alt[0]
        for (_, _, v), hh in zip(rot, alt[1:-1]):
            col.alpha_composite(linha_tab([(v, X2, "rm", VERDE, F("Black", 40))], hh), (0, yb)); yb += hh
        els.append(Sprite(col, M + 35, yy, t_27, sobe=10))
        tot = linha_tab([("Total", 10, "lm", VERDE, F("Black", 40)), ("R$ 1.133", X1, "rm", CARVAO, F("Black", 40)),
                         ("~R$ 1.080", X2, "rm", COBRE, F("Black", 42))], alt[-1], "x")
        els.append(Sprite(tot, M + 35, yy + sum(alt[:-1]), q(4, "a empresa paga"), sobe=14))
        els.append(rodape("Aluguel comercial, sem redutor social. Não inclui o IR sobre lucros\ndistribuídos acima de R$ 50 mil/mês (10%, Lei 15.270/2025).", 1462, t_tot + 0.4))
    elif i == 5:
        els.append(Sprite(kicker("Empresa: e depois de 2027"), M, Y_K, 0.0, sobe=0))
        tit = Palavras([P("O salto"), P("vem depois", COBRE, "sub")], Y_T, 0.1); els.append(tit)
        barras = [("Pessoa física", 1840, "~R$ 1.840", CINZA, 0.4), ("Empresa hoje", 1133, "R$ 1.133", CINZA, 0.6),
                  ("Empresa 2027", 1080, "~R$ 1.080", VERDE, 0.8), ("Empresa 2033", 1563, "mais de R$ 1.500", COBRE, q(5, "em dois mil e trinta"))]
        y = tit.y_fim + 40; wmax = WP - 400
        for rot, v, txt, cor, t0 in barras:
            im = Image.new("RGBA", (WP, 100), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
            d.text((0, 22), rot, font=F("Bold", 36), fill=VERDE, anchor="lm")
            wb = int(wmax * v / 1840); d.rounded_rectangle([0, 46, wb, 92], 14, fill=cor)
            d.text((wb + 20, 69), txt, font=F("Black", 40), fill=COBRE if "2033" in rot else VERDE, anchor="lm")
            els.append(Sprite(im, M, y, t0, sobe=12)); y += 112
        dados = [("check", "Inquilino empresa: crédito", "no regime regular, abate a CBS/IBS paga", "se o inquilino"),
                 ("1", "Revise os contratos em 2026", "cláusula de repasse do IBS/CBS", "por isso")]
        y += 20
        for tp, t1, s1, tr in dados:
            c, p = card(tp, t1, s1, tit_tam=42); els.append(Sprite(c, M - p, y - p, q(5, tr))); y += c.height - 2 * p + 30
        els.append(rodape("2033: IBS + CBS com redução de 70% (~7,95%) + IRPJ e CSLL = ~15,6%.\nProjeção: alíquota combinada ainda indefinida (26,5% de referência).", 1490, q(5, "por isso") + 0.6))
    elif i == 6:
        tit = Palavras([P("Antes de alugar"), P("pela empresa ou pela"), P("pessoa física, oriente"), P("seu cliente a falar"), P("com o") + P("advogado", COBRE, "sub"), P("de sua confiança.", COBRE, "sub")],
                       380, 0.1, tam=80, centro=True)
        els.append(tit)
        els.append(("logo", tit.y_fim + 90, q(6, "advogado") + 0.4))
    return els


def capa():
    im = Image.new("RGBA", (W, B.H), B.FUNDO); d = ImageDraw.Draw(im)
    im.alpha_composite(kicker("Para corretores de imóveis"), (M, 420))
    tit = Palavras([P("Aluguel: quanto"), P("paga hoje"), P("e em")], 490, -10, tam=110)
    tit.desenhar(im, d, 99)
    t2 = Palavras([[("2027", COBRE, "sub")]], 490 + 2 * int(110 * 1.14), -10, tam=110, x=M + tit.f.getlength("e em "))
    t2.desenhar(im, d, 99)
    y = tit.y_fim + 50; c, p = card("%", "Empresa hoje: 11,33%\n2027: ~10,8%", "pessoa física: até 27,5% de IR", rotulo="PESSOA FÍSICA X EMPRESA")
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
