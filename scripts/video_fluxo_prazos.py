"""Vídeo narrado interno: Fluxo de Análise de Prazos (experiência de 60 dias).
Tipografia cinética padrão Mosima (skill video-narrado). Uso:
  python3 video_fluxo_prazos.py previas   -> quadros de conferência
  python3 video_fluxo_prazos.py render    -> MP4 final
"""
import os, sys, subprocess, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJ = os.path.join(RAIZ, 'projetos', 'fluxo-prazos')
AUD = os.path.join(PROJ, 'audio')
OUT = os.path.join(PROJ, 'saida')
TMP = os.path.join(PROJ, 'tmp')
FON = os.path.join(RAIZ, 'identidade-visual', 'fontes')
os.makedirs(OUT, exist_ok=True); os.makedirs(TMP, exist_ok=True)

W, H, FPS, M = 1080, 1920, 30, 90
BG = (251, 250, 247)
VERDE = (46, 81, 86); COBRE = (197, 122, 85); CINZA = (160, 160, 158); CARVAO = (70, 70, 70)
BRANCO = (255, 255, 255)

def F(peso, tam):
    return ImageFont.truetype(os.path.join(FON, f'Lato-{peso}.ttf'), tam)

# ---------------------------------------------------------------- narração
NARR = {
 1: "Equipe, vamos começar uma experiência. Por sessenta dias, vamos testar uma nova forma de produzir as peças dos processos em andamento. E ela parte de uma ideia simples: pensar antes de redigir.",
 2: "Hoje, o prazo chega com uma palavra só: recurso, embargos. A peça nasce com apoio da inteligência artificial, e só na correção a gente descobre que faltou o básico, como atacar a decisão recorrida. A proposta é inverter essa ordem. Quem executa lê o processo e pensa a estratégia. E o advogado corrige a ideia, antes que ela vire peça.",
 3: "Três princípios guiam o fluxo. Primeiro: validação proporcional ao risco. Nem todo prazo passa pela mesma régua. Segundo: uma rodada só. Análise e esqueleto chegam juntos ao advogado. Terceiro: autonomia progressiva. Quanto mais você acerta, menos validação precisa.",
 4: "Cada um tem o seu papel. Jéssica distribui os prazos, classifica o nível e valida o previdenciário. Késlei valida imobiliário, sucessões, notarial e tributário. Mayara executa imobiliário e sucessões. Izabéli executa o previdenciário e as demais peças que receber. E cada validador terá um substituto, para o prazo nunca parar.",
 5: "Na distribuição, o advogado não diz o que fazer. Indica só o nível. Nível A, simples: faz direto. Nível B, intermediário, como embargos e contrarrazões: ficha curta, validada por amostragem. Nível C, estratégico, como apelação e agravo: ficha completa e esqueleto, com validação obrigatória. Na dúvida, sobe de nível.",
 6: "A ficha é curta, e não é a peça. São seis perguntas: o cabimento, o nosso objetivo, o que pedimos, o que o juiz decidiu, onde a decisão precisa de reparo, e por quê. Cada resposta aponta o evento ou a folha de onde saiu.",
 7: "No nível C, somam-se três perguntas: julgados conferidos no site do tribunal, o que a inteligência artificial sugeriu, e a sua análise dessa sugestão. A ordem importa: a inteligência artificial entra só depois do seu raciocínio. Junto vem o esqueleto: os tópicos, a prova de cada um e os pedidos.",
 8: "Os prazos internos protegem o prazo final. Num prazo de quinze dias, a ficha sai até o terceiro dia, a validação volta até o quinto, a minuta fica pronta três dias antes do vencimento, e a correção final, um dia antes. Quem valida devolve em até dois dias úteis. Se não voltar, você segue com o seu esqueleto e sinaliza na minuta. O fluxo nunca para.",
 9: "Para quem valida: de dez a quinze minutos por ficha, comentário ponto a ponto, e sempre explicando o porquê da correção, não só o quê. É isso que forma o raciocínio.",
 10: "E aqui está o coração da proposta. Depois de três a cinco fichas sem correção relevante, aquele tipo de peça desce um nível para você. Um erro relevante faz voltar por algumas fichas. É ajuste de régua, não punição. Toda correção que se repete vira checklist. E toda semana, em trinta minutos, a gente estuda junto um caso de nível C.",
 11: "Como toda experiência, vamos medir. Nas primeiras quatro semanas, todo recurso entra como nível C, para calibrar a régua. Em sessenta dias, olhamos os números: quantas fichas, quanto tempo de validação, quantas peças ainda voltaram com correção estrutural. E ajustamos o que for preciso. Depois, vem o fluxo das iniciais.",
 12: "Menos retrabalho. Mais raciocínio. Peças mais claras para quem decide. Não é sobre corrigir mais. É sobre pensar junto, desde o começo. Vamos testar, aprender e construir isso juntos.",
}

def dur_audio(n):
    p = os.path.join(AUD, f'c{n:02d}.wav')
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]))

def cue(n, trecho):
    """Instante (s, relativo à cena) em que o trecho começa a ser falado (proporção de caracteres)."""
    txt = NARR[n]; i = txt.find(trecho)
    if i < 0: raise ValueError(f'cena {n}: trecho não achado: {trecho}')
    return 0.2 + dur_audio(n) * i / len(txt)

# ---------------------------------------------------------------- utilitários de desenho
def wrap(texto, fonte, larg):
    linhas, atual = [], ''
    for p in texto.split(' '):
        t = (atual + ' ' + p).strip()
        if fonte.getlength(t) <= larg or not atual: atual = t
        else: linhas.append(atual); atual = p
    if atual: linhas.append(atual)
    return linhas

def ease(x):
    x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3

class El:
    """Elemento pronto: imagem RGBA, posição, instante de entrada e tipo de animação."""
    def __init__(s, img, x, y, t0, anim='sobe', dur=0.35):
        s.img, s.x, s.y, s.t0, s.anim, s.dur = img, x, y, t0, anim, dur
    def fim(s): return s.t0 + s.dur

class Linha:
    """Sublinhado/riscado desenhado da esquerda para a direita."""
    def __init__(s, x0, x1, y, esp, cor, t0, dur=0.45):
        s.x0, s.x1, s.y, s.esp, s.cor, s.t0, s.dur = x0, x1, y, esp, cor, t0, dur
    def fim(s): return s.t0 + s.dur

def img_texto(txt, fonte, cor):
    bb = fonte.getbbox(txt)
    im = Image.new('RGBA', (int(fonte.getlength(txt)) + 4, bb[3] + 8), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((0, 0), txt, font=fonte, fill=cor)
    return im

def icone(tipo, rotulo='', d=84):
    im = Image.new('RGBA', (d, d), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    dr.ellipse((0, 0, d - 1, d - 1), fill=VERDE)
    if tipo == 'check':
        dr.line([(d*.28, d*.52), (d*.44, d*.67), (d*.73, d*.35)], fill=COBRE, width=int(d*.1), joint='curve')
    elif tipo == 'alerta':
        dr.rounded_rectangle((d*.45, d*.22, d*.55, d*.6), radius=4, fill=COBRE)
        dr.ellipse((d*.44, d*.68, d*.56, d*.8), fill=COBRE)
    else:
        f = F('Black', int(d * (0.5 if len(rotulo) == 1 else 0.36)))
        w = f.getlength(rotulo); bb = f.getbbox(rotulo)
        dr.text(((d - w) / 2, (d - (bb[3] + bb[1])) / 2), rotulo, font=f, fill=COBRE)
    return im

def com_sombra(card, raio=28):
    w, h = card.size; pad = 30
    sh = Image.new('RGBA', (w + 2*pad, h + 2*pad), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((pad, pad + 8, pad + w, pad + h + 8), radius=raio, fill=(30, 50, 55, 40))
    sh = sh.filter(ImageFilter.GaussianBlur(14))
    sh.alpha_composite(card, (pad, pad))
    return sh, pad

def card(titulo, corpo, tipo='num', rotulo='', larg=W - 2*M, ft=44, fc=34, icd=84, cor_t=VERDE):
    pad = 34; tx = pad + icd + 28; lw = larg - tx - pad
    ftit, fcor = F('Bold', ft), F('Regular', fc)
    lt = wrap(titulo, ftit, lw) if titulo else []
    lc = wrap(corpo, fcor, lw) if corpo else []
    lh_t, lh_c = int(ft * 1.2), int(fc * 1.3)
    h_txt = len(lt) * lh_t + (8 if lt and lc else 0) + len(lc) * lh_c
    h = max(icd, h_txt) + 2 * pad
    im = Image.new('RGBA', (larg, h), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    dr.rounded_rectangle((0, 0, larg - 1, h - 1), radius=28, fill=BRANCO)
    im.alpha_composite(icone(tipo, rotulo, icd), (pad, (h - icd) // 2 if h_txt < icd + 20 else pad))
    y = pad + max(0, (icd - h_txt) // 2) if h_txt < icd else pad
    for l in lt: dr.text((tx, y), l, font=ftit, fill=cor_t); y += lh_t
    if lt and lc: y += 8
    for l in lc: dr.text((tx, y), l, font=fcor, fill=CARVAO); y += lh_c
    return com_sombra(im)

# ---------------------------------------------------------------- construção das cenas
class Cena:
    def __init__(s, n):
        s.n = n; s.els = []; s.linhas = []; s.y = 250
    def kicker(s, txt, t0=0.0):
        f = F('Bold', 30); im = Image.new('RGBA', (W - 2*M, 44), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
        dr.line([(0, 20), (60, 20)], fill=COBRE, width=4); x = 80
        for ch in txt:
            dr.text((x, 3), ch, font=f, fill=COBRE); x += f.getlength(ch) + 5
        s.els.append(El(im, M, s.y, t0, 'fade', 0.4)); s.y += 74
    def titulo(s, txt, destaque, t0=0.3, tam=84, centro=False, cor=VERDE):
        f = F('Black', tam); lh = int(tam * 1.14); larg = W - 2*M
        linhas = wrap(txt, f, larg); i = 0; esp = f.getlength(' ')
        for l in linhas:
            palavras = l.split(' ')
            x = (W - f.getlength(l)) / 2 if centro else M
            for p in palavras:
                hl = destaque and destaque in p
                im = img_texto(p, f, COBRE if hl else cor)
                tp = t0 + i * 0.18
                s.els.append(El(im, int(x), s.y, tp, 'sobe', 0.3))
                if hl:
                    w = f.getlength(p.rstrip('.,:;?!'))
                    s.linhas.append(Linha(x, x + w, s.y + tam * 1.08, max(5, int(tam * .07)), COBRE, tp + 0.3))
                x += f.getlength(p) + esp; i += 1
            s.y += lh
        s.y += 26
        return t0 + i * 0.18
    def sub(s, txt, t0, tam=40, cor=CARVAO, centro=False, peso='Regular'):
        f = F(peso, tam); lh = int(tam * 1.3)
        for l in wrap(txt, f, W - 2*M):
            im = img_texto(l, f, cor); x = (W - im.width) // 2 if centro else M
            s.els.append(El(im, x, s.y, t0, 'sobe', 0.35)); s.y += lh
        s.y += 24
    def card(s, t0, *a, gap=22, **k):
        im, pad = card(*a, **k)
        s.els.append(El(im, M - pad, s.y - pad, t0, 'sobe', 0.35))
        s.y += im.height - 2*pad + gap
        return im.height - 2*pad
    def img(s, im, x, t0, anim='sobe', dur=0.35, gap=22):
        s.els.append(El(im, x, s.y, t0, anim, dur)); s.y += im.height + gap

def monta():
    C = []
    # 1 · Abertura
    c = Cena(1); c.y = 470
    c.kicker('EXPERIÊNCIA · 60 DIAS')
    c.titulo('Pensar antes de redigir.', 'antes', t0=cue(1, 'pensar antes') - 0.6, tam=112)
    c.sub('Nosso novo fluxo de produção de peças nos processos em andamento.', cue(1, 'Por sessenta'), tam=44)
    c.y += 20
    c.card(cue(1, 'nova forma'), 'Uma experiência de 60 dias', 'Vamos testar, medir e ajustar juntos.', 'check')
    C.append(c)
    # 2 · Por que existe
    c = Cena(2)
    c.kicker('POR QUE ESTE FLUXO EXISTE')
    c.titulo('Vamos inverter a ordem.', 'inverter', t0=cue(2, 'A proposta'))
    f = F('Regular', 36); fb = F('Bold', 30)
    hoje = ['O prazo chega só com “recurso”', 'A peça nasce com apoio da IA', 'Na correção, falta o básico']
    larg = W - 2*M; pad = 34; lh = 56
    h = pad + 44 + len(hoje) * lh + pad - 10
    im = Image.new('RGBA', (larg, h), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    dr.rounded_rectangle((0, 0, larg - 1, h - 1), radius=28, fill=(243, 242, 238))
    x = pad
    for ch in 'HOJE': dr.text((x, pad - 4), ch, font=fb, fill=CINZA); x += fb.getlength(ch) + 5
    yy = pad + 44; ys = []
    for l in hoje:
        dr.text((pad, yy), l, font=f, fill=CINZA); ys.append((yy, f.getlength(l))); yy += lh
    y_card = c.y
    c.img(im, M, cue(2, 'Hoje'), gap=30)
    t_r = cue(2, 'inverter')
    for k, (yy, w) in enumerate(ys):
        c.linhas.append(Linha(M + pad, M + pad + w, y_card + yy + 27, 4, COBRE, t_r + k * 0.25))
    s0 = cue(2, 'Quem executa')
    fbx = F('Bold', 30)
    lab = Image.new('RGBA', (larg, 40), (0, 0, 0, 0)); d2 = ImageDraw.Draw(lab); x = 0
    for ch in 'AGORA': d2.text((x, 0), ch, font=fbx, fill=COBRE); x += fbx.getlength(ch) + 5
    c.img(lab, M, s0, 'fade', gap=14)
    c.card(s0, 'Quem executa lê o processo', 'e pensa a estratégia antes de redigir', 'num', '1', gap=16)
    c.card(cue(2, 'E o advogado'), 'O advogado corrige a ideia', 'antes que ela vire peça', 'num', '2', gap=16)
    C.append(c)
    # 3 · Princípios
    c = Cena(3)
    c.kicker('TRÊS PRINCÍPIOS')
    c.titulo('A régua certa para cada prazo.', 'régua')
    c.card(cue(3, 'Primeiro'), 'Validação proporcional ao risco', 'Nem todo prazo passa pela mesma régua.', 'num', '1')
    c.card(cue(3, 'Segundo'), 'Uma rodada só', 'Análise e esqueleto chegam juntos ao advogado.', 'num', '2')
    c.card(cue(3, 'Terceiro'), 'Autonomia progressiva', 'A validação diminui à medida que você acerta.', 'num', '3')
    C.append(c)
    # 4 · Papéis
    c = Cena(4)
    c.kicker('PAPÉIS')
    c.titulo('Cada um sabe o seu papel.', 'papel')
    kw = dict(ft=40, fc=31, icd=76, gap=16)
    c.card(cue(4, 'Jéssica'), 'Jessica', 'Distribui os prazos, classifica o nível e valida previdenciário', 'num', 'J', **kw)
    c.card(cue(4, 'Késlei'), 'Kesley', 'Valida imobiliário, sucessões, notarial e tributário', 'num', 'K', **kw)
    c.card(cue(4, 'Mayara'), 'Mayara', 'Executa imobiliário e sucessões: lê, preenche a ficha, redige', 'num', 'M', **kw)
    c.card(cue(4, 'Izabéli'), 'Izabely', 'Executa previdenciário e as demais peças atribuídas', 'num', 'I', **kw)
    c.card(cue(4, 'E cada validador'), 'Substituto (a definir)', 'Valida na ausência da Jessica ou do Kesley', 'alerta', **kw)
    C.append(c)
    # 5 · Níveis
    c = Cena(5)
    c.kicker('CLASSIFICAÇÃO NA DISTRIBUIÇÃO')
    c.titulo('O advogado indica só o nível.', 'nível')
    c.card(cue(5, 'Nível A'), 'Simples · faz direto', 'Ciência, juntada, cumprimento de despacho. Validação só na correção final.', 'num', 'A')
    c.card(cue(5, 'Nível B'), 'Intermediário · ficha curta', 'Embargos, contrarrazões, impugnação. Validação por amostragem.', 'num', 'B')
    c.card(cue(5, 'Nível C'), 'Estratégico · ficha + esqueleto', 'Apelação, agravo, recursos. Validação obrigatória, em uma rodada.', 'num', 'C')
    c.sub('Na dúvida, classifica-se no nível mais alto.', cue(5, 'Na dúvida'), tam=38, cor=COBRE, peso='Bold')
    C.append(c)
    # 6 · Ficha B
    c = Cena(6)
    c.kicker('FICHA DE ANÁLISE · NÍVEL B')
    c.titulo('A ficha não é a peça.', 'não')
    kw = dict(ft=36, fc=29, icd=64, gap=12)
    c.card(cue(6, 'o cabimento'), 'Cabimento', 'decisão, intimação, prazo, preparo, efeitos', 'num', '1', **kw)
    c.card(cue(6, 'o nosso objetivo'), 'Objetivo', 'o que queremos nesta fase', 'num', '2', **kw)
    c.card(cue(6, 'o que pedimos'), 'Pedido', 'o que pedimos e com qual fundamento', 'num', '3', **kw)
    c.card(cue(6, 'o que o juiz'), 'Decisão', 'o que o juiz decidiu em cada ponto', 'num', '4', **kw)
    c.card(cue(6, 'onde a decisão'), 'Reparo', 'em que trecho a decisão precisa de reparo', 'num', '5', **kw)
    c.card(cue(6, 'e por quê'), 'Por quê', 'o que o juiz não viu ou não considerou', 'num', '6', **kw)
    c.sub('Cada resposta aponta o evento/ID ou a folha.', cue(6, 'Cada resposta'), tam=34, cor=COBRE, peso='Bold')
    C.append(c)
    # 7 · Nível C
    c = Cena(7)
    c.kicker('NÍVEL C · FICHA COMPLETA + ESQUELETO')
    c.titulo('A IA entra depois do seu raciocínio.', 'depois', t0=cue(7, 'A ordem importa'))
    kw = dict(ft=40, fc=31, icd=76, gap=16)
    c.card(cue(7, 'julgados'), 'Julgados conferidos', 'nº, tribunal, data e link, conferidos no site do tribunal', 'num', '+', **kw)
    c.card(cue(7, 'o que a inteligência'), 'O que a IA sugeriu', 'só depois de responder tudo por conta própria', 'num', 'IA', **kw)
    c.card(cue(7, 'e a sua'), 'Sua análise da IA', 'concorda, discorda, o que ela não viu?', 'check', **kw)
    c.card(cue(7, 'Junto vem'), 'Esqueleto', 'tópicos na ordem · prova de cada tópico (evento/folha) · pedido principal e subsidiário', 'num', '≡' if False else 'E', **kw)
    C.append(c)
    # 8 · Prazos internos
    c = Cena(8)
    c.kicker('PRAZOS INTERNOS')
    c.titulo('O prazo interno protege o prazo final.', 'protege', tam=76)
    larg = W - 2*M; pad = 30; rh = 84
    linhas = [('Ficha entregue', 'até o 3º dia', '1º dia', 'a ficha sai'),
              ('Validação devolvida', 'até o 5º dia', '2º dia', 'a validação volta'),
              ('Minuta pronta', '3 dias antes', '3º dia', 'a minuta'),
              ('Correção final', '1 dia antes', '4º dia', 'e a correção')]
    fh, fr, frb = F('Bold', 25), F('Regular', 32), F('Bold', 32)
    cx = [pad, 450, 700]
    th = pad + 50 + rh * len(linhas) + pad - 20
    base = Image.new('RGBA', (larg, th), (0, 0, 0, 0)); dr = ImageDraw.Draw(base)
    dr.rounded_rectangle((0, 0, larg - 1, th - 1), radius=28, fill=BRANCO)
    for x, t in zip(cx, ['ETAPA', '15 DIAS ÚTEIS', '5 DIAS ÚTEIS']): dr.text((x, pad), t, font=fh, fill=COBRE)
    sh, sp = com_sombra(base)
    y_tab = c.y
    c.els.append(El(sh, M - sp, y_tab - sp, cue(8, 'Num prazo'), 'sobe', 0.35))
    for k, (a, b, d, q) in enumerate(linhas):
        row = Image.new('RGBA', (larg, rh), (0, 0, 0, 0)); d2 = ImageDraw.Draw(row)
        d2.line([(pad, 4), (larg - pad, 4)], fill=(232, 230, 225), width=2)
        d2.text((cx[0], 24), a, font=frb, fill=VERDE); d2.text((cx[1], 24), b, font=fr, fill=CARVAO); d2.text((cx[2], 24), d, font=fr, fill=CARVAO)
        c.els.append(El(row, M, y_tab + pad + 50 + k * rh, cue(8, q), 'sobe', 0.3))
    c.y += th + 26
    kw = dict(ft=38, fc=30, icd=72, gap=14)
    c.card(cue(8, 'Quem valida'), 'Validação volta em até 2 dias úteis', 'ou quem valida avisa e aciona o substituto', 'check', **kw)
    c.card(cue(8, 'Se não voltar'), 'Não voltou? O fluxo segue.', 'siga com o seu esqueleto e sinalize na minuta', 'alerta', **kw)
    c.sub('Prazos de 10 e de 30 dias seguem a mesma proporção.', cue(8, 'Quem valida'), tam=28, cor=CARVAO)
    C.append(c)
    # 9 · Como validar
    c = Cena(9)
    c.kicker('COMO VALIDAR · JESSICA E KESLEY')
    c.titulo('Corrija o porquê, não só o quê.', 'porquê')
    c.card(cue(9, 'de dez'), '10 a 15 minutos', 'por ficha', 'num', '1')
    c.card(cue(9, 'comentário'), 'Ponto a ponto', 'comentário na própria ficha: “ok”, “falta atacar X”, “tira o tópico 3”', 'num', '2')
    c.card(cue(9, 'e sempre'), 'Explique o porquê', 'é isso que forma o raciocínio', 'num', '3')
    C.append(c)
    # 10 · Autonomia
    c = Cena(10)
    c.kicker('AUTONOMIA PROGRESSIVA')
    c.titulo('Acertou? Ganha autonomia.', 'autonomia')
    c.card(cue(10, 'Depois de'), '3 a 5 fichas sem correção relevante', 'aquele tipo de peça desce um nível para você', 'check')
    c.card(cue(10, 'Um erro'), 'Erro relevante', 'volta ao nível anterior por algumas fichas. Ajuste de régua, não punição.', 'alerta')
    c.card(cue(10, 'Toda correção'), 'Correção repetida vira checklist', 'os checklists crescem com a prática', 'num', '+')
    c.card(cue(10, 'E toda semana'), '30 minutos por semana', 'um caso de nível C, estudado em conjunto', 'num', '30')
    C.append(c)
    # 11 · Implantação
    c = Cena(11)
    c.kicker('IMPLANTAÇÃO · É UMA EXPERIÊNCIA')
    c.titulo('Vamos testar, medir e ajustar.', 'medir')
    c.card(cue(11, 'Nas primeiras'), 'Semanas 1 a 4', 'todo recurso entra como nível C, para calibrar a régua', 'num', '1')
    c.card(cue(11, 'Em sessenta'), 'Revisão em 60 dias', 'fichas feitas, tempo de validação, peças com correção estrutural', 'num', '60')
    c.card(cue(11, 'Depois, vem'), 'Depois: fluxo das iniciais', 'com a mesma lógica', 'num', '→' if False else '+')
    C.append(c)
    # 12 · Fechamento
    c = Cena(12); c.y = 330
    c.titulo('Menos retrabalho. Mais raciocínio.', 'raciocínio', t0=0.2, tam=96, centro=True)
    c.sub('Peças mais claras para quem decide.', cue(12, 'Peças'), tam=44, centro=True)
    c.sub('Pensar junto, desde o começo.', cue(12, 'É sobre'), tam=44, centro=True, cor=COBRE, peso='Bold')
    logo = Image.open(os.path.join(RAIZ, 'identidade-visual', 'logo-completo.png')).convert('RGBA')
    logo = logo.resize((480, int(480 * logo.height / logo.width)), Image.LANCZOS)
    from PIL import ImageChops
    fundo_l = Image.new('RGB', logo.size, BG); claro = Image.new('RGB', logo.size, (255, 255, 255))
    claro.paste(logo, (0, 0), logo)
    mult = ImageChops.multiply(fundo_l, claro).convert('RGBA')
    logo = mult  # multiply sobre o fundo: o branco vira exatamente a cor do fundo
    c.y = max(c.y + 40, 1000)
    c.img(logo, (W - 480) // 2, cue(12, 'Vamos testar'), 'fade', 0.8)
    C.append(c)
    for c in C:
        if c.n in (1, 12): continue
        dy = max(0, (1640 - c.y) // 2)
        for e in c.els: e.y += dy
        for l in c.linhas: l.y += dy
        c.y += dy
    return C

# ---------------------------------------------------------------- render
MONO = Image.open(os.path.join(RAIZ, 'identidade-visual', 'logo-simbolo.png')).convert('RGBA').resize((104, 104), Image.LANCZOS)

def fundo(n):
    im = Image.new('RGBA', (W, H), BG + (255,))
    if n != 12: im.alpha_composite(MONO, (W - M - 104, 80))
    return im

def com_alpha(img, a):
    if a >= 0.999: return img
    r, g, b, al = img.split(); al = al.point(lambda v: int(v * a))
    return Image.merge('RGBA', (r, g, b, al))

def quadro(cena, t, base=None, feitos=None):
    """Desenha o quadro no instante t. Se base/feitos forem dados, assa os elementos concluídos."""
    im = base if base is not None else fundo(cena.n)
    out = im.copy() if base is not None else im
    for k, e in enumerate(cena.els):
        if feitos is not None and k in feitos: continue
        if t < e.t0: continue
        p = ease((t - e.t0) / e.dur)
        dy = int(18 * (1 - p)) if e.anim == 'sobe' else 0
        if p >= 1 and feitos is not None:
            base.alpha_composite(e.img, (int(e.x), int(e.y))); feitos.add(k)
            out.alpha_composite(e.img, (int(e.x), int(e.y)))
        else:
            out.alpha_composite(com_alpha(e.img, p), (int(e.x), int(e.y + dy)))
    dr = ImageDraw.Draw(out)
    for l in cena.linhas:
        if t < l.t0: continue
        p = ease((t - l.t0) / l.dur)
        dr.rectangle((l.x0, l.y - l.esp / 2, l.x0 + (l.x1 - l.x0) * p, l.y + l.esp / 2), fill=l.cor)
    return out

def duracao(cena):
    vis = max([e.fim() for e in cena.els] + [l.fim() for l in cena.linhas]) + 0.8
    d = max(vis, 0.2 + dur_audio(cena.n) + 0.6)
    if cena.n == 12: d += 1.5
    return round(d * FPS) / FPS

def previas(C):
    th = []
    for c in C:
        q = quadro(c, duracao(c) - 0.05).convert('RGB')
        q.save(os.path.join(TMP, f'previa{c.n:02d}.png'))
        dr = ImageDraw.Draw(q); dr.line([(0, int(H * .8)), (W, int(H * .8))], fill=(255, 0, 0), width=3)
        th.append(q.resize((270, 480)))
    folha = Image.new('RGB', (270 * 6 + 70, 480 * 2 + 30), (220, 220, 220))
    for i, t in enumerate(th): folha.paste(t, (10 + (i % 6) * 280, 10 + (i // 6) * 490))
    folha.save(os.path.join(OUT, 'folha-contato.png'))
    for c in C: print(c.n, f'{duracao(c):.2f}s', 'y final', c.y)

def render(C):
    partes = []
    for c in C:
        d = duracao(c); nf = int(round(d * FPS))
        dst = os.path.join(TMP, f'cena{c.n:02d}.mp4'); tmp = dst + '.part.mp4'
        p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                              '-i', '-', '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
        base = fundo(c.n); feitos = set()
        for i in range(nf):
            p.stdin.write(quadro(c, i / FPS, base, feitos).convert('RGB').tobytes())
        p.stdin.close()
        if p.wait() != 0: raise SystemExit(f'ffmpeg falhou na cena {c.n}')
        os.replace(tmp, dst); partes.append((dst, d)); print('cena', c.n, f'{d:.2f}s')
    lst = os.path.join(TMP, 'lista.txt')
    open(lst, 'w').write(''.join(f"file '{p}'\n" for p, _ in partes))
    mudo = os.path.join(TMP, 'video_mudo.mp4')
    subprocess.check_call(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', mudo])
    # mixagem
    total = sum(d for _, d in partes); ini = 0; ins, filt = [], []
    for k, (c, (_, d)) in enumerate(zip(C, partes)):
        ins += ['-i', os.path.join(AUD, f'c{c.n:02d}.wav')]
        ms = int((ini + 0.2) * 1000); filt.append(f'[{k}:a]adelay={ms}|{ms}[a{k}]'); ini += d
    filt.append(''.join(f'[a{k}]' for k in range(len(C))) + f'amix=inputs={len(C)}:normalize=0,loudnorm=I=-14:TP=-1.5,apad,atrim=0:{total:.3f},aresample=44100[m]')
    narr = os.path.join(OUT, 'narracao.wav')
    subprocess.check_call(['ffmpeg', '-y', '-loglevel', 'error', *ins, '-filter_complex', ';'.join(filt), '-map', '[m]', '-ac', '2', '-ar', '44100', narr])
    final = os.path.join(OUT, 'fluxo-prazos-experiencia.mp4'); tmp = final + '.part.mp4'
    subprocess.check_call(['ffmpeg', '-y', '-loglevel', 'error', '-i', mudo, '-i', narr, '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                           '-c:a', 'aac', '-b:a', '192k', '-ac', '2', '-ar', '44100', '-movflags', '+faststart', '-shortest', tmp])
    os.replace(tmp, final); print('ok', final, f'{total:.1f}s')

if __name__ == '__main__':
    C = monta()
    if sys.argv[1:] == ['render']: render(C)
    else: previas(C)
