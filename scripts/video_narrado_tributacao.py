"""Vídeo narrado (tipografia cinética, padrão Mosima): tributação da venda de imóveis para corretores.

Uso:
  python3 video_narrado_tributacao.py previas   -> quadros estáticos + folha de contato
  python3 video_narrado_tributacao.py render    -> cenas .mp4, concat, mixagem e arquivo final
  python3 video_narrado_tributacao.py capa      -> capa PNG
Pasta do projeto: projetos/tributacao-venda-imoveis (audio/proc0N.wav já processados).
"""
import os, subprocess, sys, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJ = os.path.join(RAIZ, "projetos", "tributacao-venda-imoveis")
FONTES = os.path.join(RAIZ, "identidade-visual", "fontes")
SAIDA = os.path.join(PROJ, "saida"); os.makedirs(SAIDA, exist_ok=True)
NOME = "tributacao-venda-imoveis"

W, H, FPS, M = 1080, 1920, 30, 90
FUNDO, VERDE, COBRE, CINZA, CARVAO, BRANCO = "#FBFAF7", "#2E5156", "#C57A55", "#A0A09E", "#464646", "#FFFFFF"

def F(peso, tam): return ImageFont.truetype(os.path.join(FONTES, f"Lato-{peso}.ttf"), tam)

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(p): return 1 - (1 - clamp(p)) ** 3

# ---------- narração ----------
NARRA = [
    "Corretor, seu cliente vendeu o imóvel. Quanto vai de imposto? Em um minuto, você entende.",
    "Cada lado tem a sua conta. O vendedor paga imposto de renda sobre o lucro, a partir de quinze por cento. O comprador paga o I-T-B-I, com a alíquota do município.",
    "Exemplo: comprou por trezentos mil e vendeu por quinhentos mil. Desconta a corretagem paga pelo vendedor: trinta mil. O lucro é de cento e setenta mil. O imposto: vinte e cinco mil e quinhentos reais.",
    "Mas há casos sem imposto. Único imóvel, vendido por até quatrocentos e quarenta mil. Compra de outro imóvel residencial em até cento e oitenta dias. Ou imóvel comprado até mil novecentos e sessenta e nove.",
    "E a reforma tributária? Em dois mil e vinte e sete, I-B-S e C-B-S chegam aos imóveis. Quem vende o próprio imóvel de vez em quando fica de fora. Entra quem vende mais de três imóveis no ano, ou mais de um que construiu.",
    "Na captação, pergunte quando e por quanto o cliente comprou. Peça as notas de reforma: elas reduzem o lucro. E escritura sempre com o valor real. Valor menor hoje vira imposto maior na revenda.",
    "Antes de fechar o negócio, oriente seu cliente a falar com o advogado de sua confiança.",
]

AUDIO = "audio"   # pasta (dentro de PROJ) com os proc0N.wav da narração

def dur_audio(i):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                          os.path.join(PROJ, AUDIO, f"proc0{i+1}.wav")], capture_output=True, text=True).stdout
    return float(out)

AUD = [dur_audio(i) for i in range(7)]

def quando(cena, trecho, atraso=-0.15):
    """Tempo aproximado (s, relativo à cena) em que o trecho começa a ser falado (proporcional aos caracteres)."""
    txt = NARRA[cena]; k = txt.lower().find(trecho.lower())
    assert k >= 0, (cena, trecho)
    return max(0.0, 0.2 + AUD[cena] * k / len(txt) + atraso)

# ---------- sprites ----------
_cache = {}
def com_alpha(sp, a):
    a = round(clamp(a) * 20) / 20
    if a >= 1: return sp
    k = (id(sp), a)
    if k not in _cache:
        s = sp.copy(); s.putalpha(sp.getchannel("A").point(lambda v: int(v * a))); _cache[k] = s
    return _cache[k]

def spr_texto(txt, fonte, cor, esp=0):
    if esp:
        larg = sum(fonte.getlength(c) for c in txt) + esp * (len(txt) - 1)
    else:
        larg = fonte.getlength(txt)
    asc, desc = fonte.getmetrics()
    im = Image.new("RGBA", (int(larg) + 4, asc + desc + 4), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if esp:
        x = 0
        for c in txt: d.text((x, 0), c, font=fonte, fill=cor); x += fonte.getlength(c) + esp
    else:
        d.text((0, 0), txt, font=fonte, fill=cor)
    return im

def carregar_logo(arq, larg):
    im = Image.open(os.path.join(PROJ, arq)).convert("RGB")
    h = round(im.height * larg / im.width); return im.resize((larg, h), Image.LANCZOS)

MONO = carregar_logo("monograma.png", 104)
LOGO = carregar_logo("logo-completo.png", 480)

def multiply(base, logo, x, y, a=1.0):
    reg = base.crop((x, y, x + logo.width, y + logo.height)).convert("RGB")
    mix = ImageChops.multiply(reg, logo)
    if a < 1: mix = Image.blend(reg, mix, a)
    base.paste(mix, (x, y))

# ---------- elementos ----------
class Palavras:
    """Linhas de título, palavra a palavra. linhas: [[(palavra, cor, destaque)]]"""
    def __init__(self, linhas, y, t0, tam=88, peso="Black", passo=0.18, x=M, centro=False, entrelinha=1.14, marca=None):
        self.f = F(peso, tam); self.itens = []; self.marcas = []; t = t0; yy = y
        for linha in linhas:
            larg = sum(self.f.getlength(p + " ") for p, *_ in linha) - self.f.getlength(" ")
            xx = (W - larg) / 2 if centro else x
            for p, cor, dest in linha:
                sp = spr_texto(p, self.f, cor); self.itens.append((sp, xx, yy, t))
                if dest:
                    self.marcas.append((dest, xx, yy, self.f.getlength(p), t + 0.3))
                xx += self.f.getlength(p + " "); t += passo
            yy += int(tam * entrelinha)
        self.fim = t; self.y_fim = yy; self.tam = tam
        # junta marcas contíguas da mesma linha
        jun = []
        for m in self.marcas:
            if jun and jun[-1][0] == m[0] and jun[-1][2] == m[2] and abs(jun[-1][1] + jun[-1][3] + self.f.getlength(" ") - m[1]) < 2:
                a = jun[-1]; jun[-1] = (a[0], a[1], a[2], m[1] + m[3] - a[1], m[4])
            else: jun.append(m)
        self.marcas = jun
    def desenhar(self, im, d, t):
        for sp, x, y, t0 in self.itens:
            p = (t - t0) / 0.3
            if p <= 0: continue
            e = ease(p); im.alpha_composite(com_alpha(sp, e), (int(x), int(y + 18 * (1 - e))))
        esp = max(4, int(self.tam * 0.07))
        for tipo, x, y, w, t0 in self.marcas:
            p = ease((t - t0) / 0.45)
            if p <= 0: continue
            asc = self.f.getmetrics()[0]
            yy = y + asc + int(self.tam * 0.12) if tipo == "sub" else y + int(asc * 0.62)
            d.rectangle([x, yy, x + w * p, yy + esp], fill=COBRE)

class Sprite:
    def __init__(self, sp, x, y, t0, sobe=24, dur=0.4):
        self.sp, self.x, self.y, self.t0, self.sobe, self.dur = sp, x, y, t0, sobe, dur
    def desenhar(self, im, d, t):
        p = (t - self.t0) / self.dur
        if p <= 0: return
        e = ease(p); im.alpha_composite(com_alpha(self.sp, e), (int(self.x), int(self.y + self.sobe * (1 - e))))

def kicker(txt):
    f = F("Bold", 30); sp = spr_texto(txt.upper(), f, COBRE, esp=5)
    im = Image.new("RGBA", (sp.width + 84, sp.height), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    asc = f.getmetrics()[0]; d.rectangle([0, asc // 2 + 1, 60, asc // 2 + 5], fill=COBRE)
    im.alpha_composite(sp, (84, 0)); return im

def icone(tipo, r=54):
    s = 3; im = Image.new("RGBA", (2 * r * s, 2 * r * s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([0, 0, 2 * r * s - 1, 2 * r * s - 1], fill=VERDE); c = r * s
    if tipo == "check":
        d.line([(c - 18 * s, c + 1 * s), (c - 5 * s, c + 14 * s), (c + 19 * s, c - 13 * s)], fill=COBRE, width=7 * s, joint="curve")
    elif tipo == "alerta":
        d.polygon([(c, c - 24 * s), (c + 25 * s, c + 19 * s), (c - 25 * s, c + 19 * s)], outline=COBRE, width=5 * s)
        d.rectangle([c - 3 * s, c - 9 * s, c + 3 * s, c + 7 * s], fill=COBRE); d.ellipse([c - 4 * s, c + 10 * s, c + 4 * s, c + 17 * s], fill=COBRE)
    else:
        f = F("Black", 50 * s); d.text((c, c + 2 * s), tipo, font=f, fill=COBRE, anchor="mm")
    return im.resize((2 * r, 2 * r), Image.LANCZOS)

def sombra_card(w, h, raio=28):
    pad = 40; im = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([pad, pad + 10, pad + w, pad + h + 10], raio, fill=(46, 81, 86, 34))
    im = im.filter(ImageFilter.GaussianBlur(18)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([pad, pad, pad + w, pad + h], raio, fill=BRANCO); return im, pad

def card(tipo, titulo, sub=None, rotulo=None, grande=None, w=W - 2 * M, tit_tam=48):
    ft, fs, fr, fg = F("Bold", tit_tam), F("Regular", 35), F("Bold", 27), F("Black", 92)
    linhas_t = titulo.split("\n"); linhas_s = sub.split("\n") if sub else []
    h = 52 + (42 if rotulo else 0) + len(linhas_t) * int(tit_tam * 1.2) + (12 + len(linhas_s) * 46 if sub else 0) + 48
    h = max(h, 150)
    im, pad = sombra_card(w, h); d = ImageDraw.Draw(im)
    ic = icone(tipo); im.alpha_composite(ic, (pad + 32, pad + (h - ic.height) // 2 if not rotulo else pad + 40))
    x = pad + 32 + ic.width + 30; y = pad + 50
    if rotulo:
        im.alpha_composite(spr_texto(rotulo, fr, COBRE, esp=4), (x, y)); y += 42
    for l in linhas_t: d.text((x, y), l, font=ft, fill=VERDE); y += int(tit_tam * 1.2)
    if sub:
        y += 12
        for l in linhas_s: d.text((x, y), l, font=fs, fill=CARVAO); y += 46
    if grande:
        d.text((pad + w - 36, pad + h // 2), grande, font=fg, fill=COBRE, anchor="rm")
    return im, pad

def rodape(txt, y, t0, tam=27):
    f = F("Regular", tam); linhas = txt.split("\n")
    h = int(tam * 1.35) * len(linhas) + 6
    im = Image.new("RGBA", (W - 2 * M, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i, l in enumerate(linhas): d.text((0, i * int(tam * 1.35)), l, font=f, fill="#6E6E6C")
    return Sprite(im, M, y, t0, sobe=0, dur=0.5)

def P(txt, cor=VERDE, dest=None):
    """'palavra palavra' -> lista de (palavra, cor, destaque)."""
    return [(p, cor, dest) for p in txt.split()]

# ---------- cenas ----------
def cena(i):
    els = []; Y_K, Y_T = 250, 318
    if i == 0:
        els.append(Sprite(kicker("Para corretores de imóveis"), M, Y_K, 0.0, sobe=0))
        tit = Palavras([P("Seu cliente"), P("vendeu o imóvel."), P("Quanto vai de"), P("imposto?", COBRE, "sub")], 470, 0.15, tam=104)
        els.append(tit)
        f = F("Regular", 40)
        for k, l in enumerate(["Quem paga, quanto se paga", "e quando não há imposto."]):
            els.append(Sprite(spr_texto(l, f, CARVAO), M, tit.y_fim + 60 + k * 54, quando(0, "em um minuto")))
    elif i == 1:
        els.append(Sprite(kicker("Quem paga o quê"), M, Y_K, 0.0, sobe=0))
        tit = Palavras([P("Cada lado tem"), P("a sua conta.")], Y_T, 0.1); els.append(tit)
        c1, p1 = card("V", "Imposto de renda\nsobre o lucro", "15% até R$ 5 milhões de lucro;\nacima disso, de 17,5% a 22,5%", rotulo="VENDEDOR", grande="15%")
        c2, p2 = card("C", "ITBI", "alíquota definida pelo município,\nmais escritura e registro", rotulo="COMPRADOR")
        y1 = tit.y_fim + 50
        els.append(Sprite(c1, M - p1, y1 - p1, quando(1, "o vendedor")))
        els.append(Sprite(c2, M - p2, y1 + c1.height - 2 * p1 + 36 - p2, quando(1, "o comprador")))
        els.append(rodape("IR sobre ganho de capital: Lei 13.259/2016. ITBI: em regra pago\npelo comprador; alíquota e base fixadas em lei municipal.", 1462, quando(1, "o comprador") + 0.6))
    elif i == 2:
        els.append(Sprite(kicker("Na prática, em reais"), M, Y_K, 0.0, sobe=0))
        tit = Palavras([P("Quanto fica"), P("o imposto?")], Y_T, 0.1); els.append(tit)
        y0 = tit.y_fim + 40; wpan = W - 2 * M
        linhas = [("Valor de venda", "R$ 500.000", "", quando(2, "vendeu por")),
                  ("(−) Corretagem paga\n     pelo vendedor", "R$ 30.000", "", quando(2, "desconta")),
                  ("(−) Valor de compra", "R$ 300.000", "", quando(2, "desconta") + 0.6),
                  ("= Lucro (ganho de capital)", "R$ 170.000", "b", quando(2, "o lucro")),
                  ("Imposto de renda (15%)", "R$ 25.500", "x", quando(2, "o imposto:"))]
        alturas = [118, 150, 118, 118, 140]; hpan = sum(alturas) + 40
        pan, pad = sombra_card(wpan, hpan); els.append(Sprite(pan, M - pad, y0 - pad, quando(2, "exemplo") , sobe=12))
        yy = y0 + 20
        for (rot, val, est, t0), hh in zip(linhas, alturas):
            im = Image.new("RGBA", (wpan - 70, hh), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
            fr = F("Bold" if est else "Regular", 40); fv = F("Black", 60 if est == "x" else 46)
            if est == "b": d.line([(0, 4), (wpan - 70, 4)], fill="#DAD7D0", width=3)
            if est == "x": d.rounded_rectangle([-10, 6, wpan - 60, hh - 6], 18, fill="#F6EDE7")
            ry = hh // 2
            d.multiline_text((10, ry), rot, font=fr, fill=VERDE if est else CARVAO, anchor="lm", spacing=4)
            d.text((wpan - 90, ry), val, font=fv, fill=COBRE if est == "x" else VERDE, anchor="rm")
            els.append(Sprite(im, M + 35, yy, t0, sobe=14)); yy += hh
        fs = F("Bold", 44); t_s = quando(2, "o imposto:") + 1.6
        lin = Palavras([P("Paga-se sobre o"), P("lucro,") + P("não sobre o preço.")], yy + 40, t_s, tam=56, peso="Bold")
        # destaque cobre em "lucro,"
        lin.itens = [(spr_texto(p, lin.f, COBRE) if k == 3 else sp, x, y, tt) for k, (sp, x, y, tt) in enumerate(lin.itens)
                     for p in [["Paga-se", "sobre", "o", "lucro,", "não", "sobre", "o", "preço."][k]]]
        x3, y3 = lin.itens[3][1], lin.itens[3][2]
        lin.marcas = [("sub", x3, y3, lin.f.getlength("lucro"), lin.itens[3][3] + 0.3)]
        els.append(lin)
        els.append(rodape("Conta simplificada: sem os fatores de redução (Lei 11.196/2005, art. 40).\nDARF até o último dia útil do mês seguinte à venda.", 1462, t_s + 0.5))
    elif i == 3:
        els.append(Sprite(kicker("Quando não há imposto"), M, Y_K, 0.0, sobe=0))
        tit = Palavras([P("Três casos de") , P("isenção", COBRE, "sub")], Y_T, 0.1); els.append(tit)
        dados = [("check", "Único imóvel, até R$ 440 mil", "sem outra venda nos últimos 5 anos\nLei 9.250/1995, art. 23", "único imóvel"),
                 ("check", "Recompra residencial em 180 dias", "isenção sobre o valor reinvestido\nLei 11.196/2005, art. 39", "compra de outro"),
                 ("check", "Imóvel comprado até 1969", "redução de 100% do ganho\nLei 7.713/1988, art. 18", "ou imóvel")]
        y = tit.y_fim + 40
        for tp, t1, s1, tr in dados:
            c, p = card(tp, t1, s1, tit_tam=44); els.append(Sprite(c, M - p, y - p, quando(3, tr))); y += c.height - 2 * p + 40
        els.append(rodape("Isenções só para pessoa física residente no Brasil. Cada uma\ntem requisitos próprios: confira antes de afirmar ao cliente.", 1462, quando(3, "ou imóvel") + 0.8))
    elif i == 4:
        els.append(Sprite(kicker("Reforma tributária · 2027"), M, Y_K, 0.0, sobe=0))
        tit = Palavras([P("IBS e CBS na venda:"), P("para quem vale", COBRE, "sub")], Y_T, 0.1); els.append(tit)
        dados = [("check", "Venda eventual do próprio imóvel", "pessoa física comum fica de fora", "quem vende o próprio"),
                 ("alerta", "Mais de 3 imóveis vendidos no ano", "a pessoa física vira contribuinte", "entra quem"),
                 ("alerta", "Mais de 1 imóvel que ela construiu", "regra dos últimos 5 anos", "ou mais de um")]
        y = tit.y_fim + 40
        for tp, t1, s1, tr in dados:
            c, p = card(tp, t1, s1, tit_tam=44); els.append(Sprite(c, M - p, y - p, quando(4, tr))); y += c.height - 2 * p + 40
        els.append(rodape("LC 214/2025, art. 251 (redação da LC 227/2026). Contagem por imóvel,\ninclui partes relacionadas. Alíquotas da transição ainda em definição.", 1462, quando(4, "ou mais de um") + 0.8))
    elif i == 5:
        els.append(Sprite(kicker("Na captação"), M, Y_K, 0.0, sobe=0))
        tit = Palavras([P("O que você"), P("pergunta", COBRE, "sub") + P("ao cliente")], Y_T, 0.1); els.append(tit)
        dados = [("1", "Quando e por quanto comprou?", "define o lucro e as isenções", "pergunte"),
                 ("2", "Notas de reforma e corretagem", "comprovadas, reduzem o lucro tributável", "peça as notas"),
                 ("3", "Escritura com o valor real", "valor menor hoje vira imposto\nmaior na revenda do comprador", "e escritura")]
        y = tit.y_fim + 40
        for tp, t1, s1, tr in dados:
            c, p = card(tp, t1, s1, tit_tam=44); els.append(Sprite(c, M - p, y - p, quando(5, tr))); y += c.height - 2 * p + 40
        els.append(rodape("O cartório informa cada escritura à Receita Federal (DOI).", 1480, quando(5, "valor menor") + 0.6))
    elif i == 6:
        tit = Palavras([P("Antes de fechar"), P("o negócio, oriente"), P("seu cliente a falar"), P("com o") + P("advogado", COBRE, "sub"), P("de sua confiança.", COBRE, "sub")],
                       400, 0.1, tam=84, centro=True)
        els.append(tit)
        els.append(("logo", tit.y_fim + 90, quando(6, "advogado") + 0.4))
    return els

def dur_cena(i, els):
    vis = 0
    for e in els:
        if isinstance(e, Palavras): vis = max(vis, e.fim + 0.6)
        elif isinstance(e, Sprite): vis = max(vis, e.t0 + 0.6)
        else: vis = max(vis, e[2] + 1.2)
    d = max(vis, 0.2 + AUD[i] + 0.6)
    if i == 6: d += 1.0   # respiro final com o logo
    return math.ceil(d * FPS) / FPS

def quadro(els, t):
    im = Image.new("RGBA", (W, H), FUNDO); d = ImageDraw.Draw(im)
    for e in els:
        if isinstance(e, tuple): continue
        e.desenhar(im, d, t)
    im = im.convert("RGB")
    multiply(im, MONO, W - M - 104, 80)
    for e in els:
        if isinstance(e, tuple):
            _, y, t0 = e; a = ease((t - t0) / 0.8)
            if a > 0: multiply(im, LOGO, (W - LOGO.width) // 2, y, a)
    return im

def previas():
    quadros = []
    for i in range(7):
        els = cena(i); dd = dur_cena(i, els); q = quadro(els, dd - 0.05)
        q.save(os.path.join(SAIDA, f"previa-cena0{i+1}.png")); quadros.append(q); print(i + 1, f"{dd:.2f}s")
    tw, th = 360, 640; fol = Image.new("RGB", (tw * 4 + 50, th * 2 + 30), "#333")
    for k, q in enumerate(quadros):
        fol.paste(q.resize((tw, th), Image.LANCZOS), (10 + (k % 4) * (tw + 10), 10 + (k // 4) * (th + 10)))
    fol.save(os.path.join(SAIDA, "folha-de-contato.png"))

def render():
    partes, inicios, t_acum = [], [], 0.0
    for i in range(7):
        els = cena(i); dd = dur_cena(i, els); n = round(dd * FPS)
        tmp = os.path.join(SAIDA, f"_cena0{i+1}.tmp.mp4"); fin = os.path.join(SAIDA, f"cena0{i+1}.mp4")
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-f", "mp4", tmp], stdin=subprocess.PIPE)
        for k in range(n): p.stdin.write(quadro(els, k / FPS).tobytes())
        p.stdin.close()
        if p.wait() != 0: sys.exit(f"ffmpeg falhou na cena {i+1}")
        os.replace(tmp, fin); partes.append(fin); inicios.append(t_acum); t_acum += n / FPS
        print(f"cena {i+1}: {n/FPS:.2f}s")
    lst = os.path.join(SAIDA, "concat.txt")
    open(lst, "w").write("".join(f"file '{x}'\n" for x in partes))
    video = os.path.join(SAIDA, "_video.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", video], check=True)
    entradas, filtros = [], []
    for i in range(7):
        entradas += ["-i", os.path.join(PROJ, AUDIO, f"proc0{i+1}.wav")]
        ms = int((inicios[i] + 0.2) * 1000); filtros.append(f"[{i+1}:a]aformat=sample_rates=44100:channel_layouts=stereo,adelay={ms}|{ms}[a{i}]")
    fc = ";".join(filtros) + ";" + "".join(f"[a{i}]" for i in range(7)) + \
         f"amix=inputs=7:normalize=0,loudnorm=I=-14:TP=-1.5,aresample=44100,apad,atrim=0:{t_acum:.3f}[out]"
    tmp = os.path.join(SAIDA, "_final.tmp.mp4"); fin = os.path.join(SAIDA, NOME + ".mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video] + entradas + ["-filter_complex", fc, "-map", "0:v", "-map", "[out]",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-ac", "2", "-movflags", "+faststart", "-f", "mp4", tmp], check=True)
    os.replace(tmp, fin)
    # narração isolada (MP3)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", fin, "-vn", "-c:a", "libmp3lame", "-b:a", "192k", os.path.join(SAIDA, "narracao.mp3")], check=True)
    print("total", f"{t_acum:.2f}s")

def capa():
    im = Image.new("RGBA", (W, H), FUNDO); d = ImageDraw.Draw(im)
    im.alpha_composite(kicker("Para corretores de imóveis"), (M, 420))
    tit = Palavras([P("Vendeu o imóvel."), P("Quanto vai de"), P("imposto?", COBRE, "sub")], 490, -10, tam=110)
    tit.desenhar(im, d, 99)
    y = tit.y_fim + 50; c, p = card("V", "IR do vendedor,\nsobre o lucro", "+ isenções, ITBI e IBS/CBS", rotulo="A PARTIR DE", grande="15%")
    im.alpha_composite(c, (M - p, y - p))
    f = F("Regular", 40)
    for k, l in enumerate(["O que dizer ao cliente", "antes de fechar a venda"]):
        d.text((M, y + c.height - 2 * p + 50 + k * 54), l, font=f, fill=CARVAO)
    im = im.convert("RGB"); multiply(im, MONO, W - M - 104, 80)
    multiply(im, LOGO, (W - LOGO.width) // 2, 1530)
    im.save(os.path.join(SAIDA, "capa.png"))

if __name__ == "__main__":
    {"previas": previas, "render": render, "capa": capa}[sys.argv[1]]()
