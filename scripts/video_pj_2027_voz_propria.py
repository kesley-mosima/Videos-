"""Vídeo 'empresa vendendo imóvel: hoje x 2027' com a narração gravada pelo advogado.

Reusa as cenas de video_narrado_pj_hoje_2027.py; os elementos entram no tempo real das palavras
(transcrição Scriptivox, por palavra), convertido pelo mapa de cortes de montar_voz_pj_2027.py.
Uso: python3 video_pj_2027_voz_propria.py previas | render
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import video_narrado_pj_hoje_2027 as V
import video_narrado_tributacao as B

B.SAIDA = os.path.join(B.PROJ, "saida-voz-propria"); os.makedirs(B.SAIDA, exist_ok=True)
B.NOME = "empresa-venda-imovel-hoje-2027-voz-propria"
B.AUDIO = "audio"
B.AUD = [B.dur_audio(i) for i in range(7)]
_m = json.load(open(os.path.join(B.PROJ, "voz", "mapa.json")))
TEMPO, MAPA = _m["tempo"], _m["mapa"]

# instante (s na gravação original) em que cada trecho começa a ser falado
ORIG = {
    (0, "e quanto"): 37.41,
    (1, "são cinco"): 52.08, (1, "imposto de renda,"): 57.16, (1, "adicional"): 64.73,
    (1, "c-s-l-l"): 68.55, (1, "pis e cofins"): 82.84, (1, "total:"): 84.76,
    (2, "são até"): 93.10, (2, "com lucro"): 97.97,
    (3, "pis e cofins saem"): 105.03, (3, "entra a"): 107.67, (3, "sobre o preço"): 115.07,
    (3, "o i-b-s"): 124.20, (3, "imposto de renda e"): 129.58,
    (4, "a c-b-s incide"): 140.97, (4, "o total cai"): 143.80,   # fala cortada: total entra ao fim da frase
    (5, "em dois mil e trinta"): 164.88, (5, "e, se o custo"): 179.82, (5, "por isso"): 197.59,
    (6, "advogado"): 210.47,
}

def no_corte(cena, t):
    for a, b, ini in MAPA[cena]:
        if t < a: return ini / TEMPO
        if t < b: return (ini + t - a) / TEMPO
    a, b, ini = MAPA[cena][-1]; return (ini + b - a) / TEMPO

def quando(cena, trecho, atraso=-0.15):
    return max(0.0, 0.2 + no_corte(cena, ORIG[(cena, trecho.lower())]) + atraso)

V.q = quando
B.quando = quando

_dur = B.dur_cena
def dur_cena(i, els):   # cena 5 sem os valores falados: tempo extra para ler a tabela
    return _dur(i, els) + (2.5 if i == 4 else 0)
B.dur_cena = dur_cena
if __name__ == "__main__":
    {"previas": B.previas, "render": B.render}[sys.argv[1]]()
