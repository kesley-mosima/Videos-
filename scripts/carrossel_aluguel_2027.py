"""Carrossel (Instagram, 1080x1350, padrão Mosima): aluguel pela empresa x pessoa física, hoje x 2027 x 2033.

Mesmas premissas do vídeo video_narrado_aluguel_2027.py (aluguel comercial de R$ 10 mil/mês, lucro presumido,
CBS 10,5% fixada pelo Senado / 10,4% em 2027, locação com redução de 70%, 2033 = projeção com 26,5%).
Uso: python3 carrossel_aluguel_2027.py   -> projetos/aluguel-hoje-2027/carrossel/slide-0N.png + folha.png
"""
import os, sys
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import video_narrado_tributacao as B
from video_narrado_tributacao import W, M, VERDE, COBRE, CINZA, CARVAO, FUNDO, F, Palavras, kicker, card, P, spr_texto, sombra_card, multiply

H = 1350
SAIDA = os.path.join(B.RAIZ, "projetos", "aluguel-hoje-2027", "carrossel"); os.makedirs(SAIDA, exist_ok=True)
WP = W - 2 * M
N = 8
Y_K, Y_T = 200, 262


def nota(d, txt, y=None, tam=25):
    linhas = txt.split("\n"); f = F("Regular", tam); lh = int(tam * 1.35)
    y = y if y is not None else H - 120 - lh * len(linhas)
    for k, l in enumerate(linhas): d.text((M, y + k * lh), l, font=f, fill="#6E6E6C")


def base(i):
    im = Image.new("RGBA", (W, H), FUNDO); d = ImageDraw.Draw(im)
    # paginação + seta
    f = F("Bold", 26)
    d.text((M, H - 70), f"{i + 1}/{N}", font=f, fill=CINZA, anchor="lm")
    if i < N - 1:
        x1 = W - M; x0 = x1 - 56; yc = H - 70
        d.line([(x0, yc), (x1, yc)], fill=COBRE, width=4)
        d.line([(x1 - 16, yc - 12), (x1, yc), (x1 - 16, yc + 12)], fill=COBRE, width=4, joint="curve")
        d.text((x0 - 18, yc), "arraste", font=f, fill=COBRE, anchor="rm")
    return im, d


def fecha(im, nome, logo_y=None):
    im = im.convert("RGB"); multiply(im, B.MONO, W - M - 104, 70)
    if logo_y is not None: multiply(im, B.LOGO, (W - B.LOGO.width) // 2, logo_y)
    im.save(os.path.join(SAIDA, nome)); return im


def linha_tab(cols, hh, est=""):
    im = Image.new("RGBA", (WP - 70, hh), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if est == "x": d.rounded_rectangle([-10, 6, WP - 60, hh - 6], 18, fill="#F6EDE7")
    elif est == "sep": d.line([(0, 2), (WP - 70, 2)], fill="#E6E3DC", width=2)
    for txt, x, anc, cor, f in cols: d.text((x, hh // 2), txt, font=f, fill=cor, anchor=anc)
    return im


def titulo(im, d, linhas, y=Y_T, tam=80):
    t = Palavras(linhas, y, -10, tam=tam); t.desenhar(im, d, 99); return t


def slides():
    out = []
    # 1 — capa
    im, d = base(0)
    im.alpha_composite(kicker("Para quem aluga imóveis"), (M, 300))
    t = titulo(im, d, [P("Com a reforma,"), P("você já sabe"), P("como fica o seu"), P("aluguel pela"), P("empresa?", COBRE, "sub")], 370, 96)
    f = F("Regular", 40)
    for k, l in enumerate(["Hoje, 2027 e 2033,", "com exemplo em reais."]):
        d.text((M, t.y_fim + 50 + k * 54), l, font=f, fill=CARVAO)
    out.append(fecha(im, "slide-01.png"))

    # 2 — pessoa física
    im, d = base(1)
    im.alpha_composite(kicker("Pessoa física · carnê-leão"), (M, Y_K))
    t = titulo(im, d, [P("Só imposto"), P("de renda")])
    g = Palavras([[("até", CARVAO, None), ("27,5%", COBRE, "sub")]], t.y_fim + 30, -10, tam=110, peso="Black"); g.desenhar(im, d, 99)
    d.text((M, g.y_fim + 30), "Aluguel de R$ 10 mil: ~R$ 1.840 por mês", font=F("Bold", 42), fill=VERDE)
    c, p = card("check", "2027: para a maioria,\nnada muda", "IBS/CBS só a partir de 4 imóveis\nalugados e receita acima de R$ 240 mil/ano",
                rotulo="REFORMA TRIBUTÁRIA", tit_tam=44)
    im.alpha_composite(c, (M - p, g.y_fim + 120 - p))
    nota(d, "IR: tabela progressiva 2026, sem deduções (27,5% − R$ 908,73).\nLC 214/2025, art. 251: mais de 3 imóveis locados e receita\nacima de R$ 240 mil no ano.")
    out.append(fecha(im, "slide-02.png"))

    # 3 — empresa hoje
    im, d = base(2)
    im.alpha_composite(kicker("Empresa · lucro presumido"), (M, Y_K))
    t = titulo(im, d, [P("Quatro tributos"), P("sobre o aluguel")])
    y0 = t.y_fim + 40; fb, fr, fv, fvx = F("Bold", 40), F("Regular", 32), F("Black", 50), F("Black", 60)
    linhas = [("IRPJ", "15% × 32%", "4,80%", ""), ("CSLL", "9% × 32%", "2,88%", "sep"),
              ("PIS + Cofins", "0,65% + 3,00%", "3,65%", "sep"), ("Total", "sobre o aluguel", "11,33%", "x")]
    alt = [118, 118, 118, 140]
    pan, pad = sombra_card(WP, sum(alt) + 40); im.alpha_composite(pan, (M - pad, y0 - pad)); yy = y0 + 20
    for (a, b, c_, est), hh in zip(linhas, alt):
        cols = [(a, 10, "lm", VERDE, fb), (b, 360, "lm", CARVAO, fr), (c_, WP - 90, "rm", COBRE if est == "x" else VERDE, fvx if est == "x" else fv)]
        im.alpha_composite(linha_tab(cols, hh, est), (M + 35, yy)); yy += hh
    nota(d, "Lei 9.249/1995, arts. 15 e 20 (presunção de 32%). Adicional do IRPJ\n(+3,2%) só se a base passar de R$ 60 mil no trimestre. LC 224/2025:\npresunção maior sobre a receita acima de R$ 5 milhões por ano.")
    out.append(fecha(im, "slide-03.png"))

    # 4 — 2027
    im, d = base(3)
    im.alpha_composite(kicker("2027 · reforma tributária"), (M, Y_K))
    t = titulo(im, d, [P("PIS e Cofins saem."), P("Entra a") + P("CBS.", COBRE, "sub")])
    fl = F("Bold", 28); y = t.y_fim + 40
    im.alpha_composite(spr_texto("SAI", fl, CINZA, esp=5), (M, y))
    s = Palavras([[("PIS", CINZA, "risco"), ("+", CINZA, "risco"), ("Cofins:", CINZA, "risco"), ("3,65%", CINZA, "risco")]], y + 42, -10, tam=62, peso="Bold"); s.desenhar(im, d, 99)
    y2 = s.y_fim + 30
    im.alpha_composite(spr_texto("ENTRA", fl, COBRE, esp=5), (M, y2))
    e = Palavras([P("CBS: 10,4% × 30% = 3,12%")], y2 + 42, -10, tam=62, peso="Bold"); e.desenhar(im, d, 99)
    d.text((M, e.y_fim + 4), "locação tem redução de 70% na alíquota", font=F("Regular", 38), fill=CARVAO)
    d.text((M, e.y_fim + 64), "IBS: quase zero até 2028", font=F("Bold", 40), fill=VERDE)
    c, p = card("check", "IRPJ + CSLL continuam", "7,68% sobre o aluguel", tit_tam=44)
    im.alpha_composite(c, (M - p, e.y_fim + 150 - p))
    nota(d, "CBS: 10,5% fixada pelo Senado (dez/2026), menos 0,1 ponto em 2027.\nLC 214/2025: locação com redução de 70%. Residencial: redutor\nsocial de R$ 600 por mês por imóvel.")
    out.append(fecha(im, "slide-04.png"))

    # 5 — hoje x 2027 em reais
    im, d = base(4)
    im.alpha_composite(kicker("Empresa · aluguel de R$ 10 mil/mês"), (M, Y_K))
    t = titulo(im, d, [P("Hoje x") + P("2027:", COBRE, "sub"), P("quase igual")], tam=72)
    y0 = t.y_fim + 40; X1, X2 = WP - 370, WP - 90; fh = F("Bold", 30)
    rot = [("IRPJ", "R$ 480", "R$ 480"), ("CSLL", "R$ 288", "R$ 288"), ("PIS/Cofins", "R$ 365", "—"),
           ("CBS · 3,12%", "—", "R$ 312"), ("IBS", "—", "~0")]
    alt = [60] + [82] * 5 + [110]
    pan, pad = sombra_card(WP, sum(alt) + 40); im.alpha_composite(pan, (M - pad, y0 - pad)); yy = y0 + 20
    im.alpha_composite(linha_tab([("HOJE", X1, "rm", CINZA, fh), ("2027", X2, "rm", COBRE, fh)], alt[0]), (M + 35, yy)); yy += alt[0]
    for (a, h, v), hh in zip(rot, alt[1:-1]):
        im.alpha_composite(linha_tab([(a, 10, "lm", VERDE, F("Bold", 36)), (h, X1, "rm", CARVAO, F("Bold", 40)), (v, X2, "rm", VERDE, F("Black", 40))], hh, "sep"), (M + 35, yy)); yy += hh
    im.alpha_composite(linha_tab([("Total", 10, "lm", VERDE, F("Black", 40)), ("R$ 1.133", X1, "rm", CARVAO, F("Black", 40)),
                                  ("~R$ 1.080", X2, "rm", COBRE, F("Black", 42))], alt[-1], "x"), (M + 35, yy))
    nota(d, "Aluguel comercial, sem redutor social. Não inclui o IR sobre lucros\ndistribuídos acima de R$ 50 mil/mês (10%, Lei 15.270/2025).")
    out.append(fecha(im, "slide-05.png"))

    # 6 — 2033
    im, d = base(5)
    im.alpha_composite(kicker("Empresa: e depois de 2027"), (M, Y_K))
    t = titulo(im, d, [P("O salto"), P("vem depois", COBRE, "sub")], tam=72)
    barras = [("Empresa hoje", 1133, "R$ 1.133", CINZA),
              ("Empresa 2027", 1080, "~R$ 1.080", VERDE), ("Empresa 2033", 1563, "mais de R$ 1.500", COBRE)]
    y = t.y_fim + 36; wmax = WP - 400
    for r, v, txt, cor in barras:
        d.text((M, y + 22), r, font=F("Bold", 36), fill=VERDE, anchor="lm")
        wb = int(wmax * v / 1563); d.rounded_rectangle([M, y + 46, M + wb, y + 92], 14, fill=cor)
        d.text((M + wb + 20, y + 69), txt, font=F("Black", 40), fill=COBRE if "2033" in r else VERDE, anchor="lm"); y += 98
    c, p = card("check", "Créditos podem reduzir a conta", "IBS/CBS pago em reformas, manutenção,\nadministração e compra de imóvel\npode virar crédito",
                tit_tam=40)
    im.alpha_composite(c, (M - p, y + 24 - p))
    nota(d, "2033: ~15,6% antes dos créditos (projeção; alíquota ainda indefinida).\nCrédito só do IBS/CBS cobrado pelo fornecedor (LC 214/2025).")
    out.append(fecha(im, "slide-06.png"))

    # 7 — pontos de atenção
    im, d = base(6)
    im.alpha_composite(kicker("Antes de decidir"), (M, Y_K))
    t = titulo(im, d, [P("O que pesa"), P("na escolha", COBRE, "sub")])
    y = t.y_fim + 40
    itens = [("check", "Inquilino é empresa?", "no regime regular, ele abate a CBS/IBS\nque paga no aluguel"),
             ("1", "Revise os contratos em 2026", "cláusula de repasse do IBS/CBS"),
             ("alerta", "A empresa tem custos próprios", "contador, lucros acima de R$ 50 mil/mês\n(10% de IR) e a transferência dos imóveis")]
    for tp, t1, s1 in itens:
        c, p = card(tp, t1, s1, tit_tam=42); im.alpha_composite(c, (M - p, y - p)); y += c.height - 2 * p + 28
    out.append(fecha(im, "slide-07.png"))

    # 8 — chamada final
    im, d = base(7)
    t = Palavras([P("Antes de decidir se"), P("aluga pela empresa ou"), P("pela pessoa física,"), P("fale com o") + P("advogado", COBRE, "sub"), P("de sua confiança.", COBRE, "sub")],
                 260, -10, tam=76, centro=True); t.desenhar(im, d, 99)
    d.text((W // 2, t.y_fim + 70), "Salve e compartilhe com quem aluga imóveis.", font=F("Regular", 38), fill=CARVAO, anchor="mm")
    d.text((W // 2, H - 150), "@mosimaadv", font=F("Bold", 40), fill=COBRE, anchor="mm")
    out.append(fecha(im, "slide-08.png", logo_y=t.y_fim + 150))
    return out


if __name__ == "__main__":
    qs = slides()
    tw, th = 270, 338; fol = Image.new("RGB", (tw * 4 + 50, th * 2 + 30), "#333")
    for k, q in enumerate(qs):
        fol.paste(q.resize((tw, th), Image.LANCZOS), (10 + (k % 4) * (tw + 10), 10 + (k // 4) * (th + 10)))
    fol.save(os.path.join(SAIDA, "folha.png")); print(len(qs), "slides em", SAIDA)
