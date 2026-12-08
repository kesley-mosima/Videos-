"""Monta a narração do vídeo 'empresa vendendo imóvel: hoje x 2027' a partir da gravação do advogado.

Corta regravações e falas de bastidor, encurta pausas longas e gera um arquivo por cena (audio/proc0N.wav)
mais o mapa de tempo (original -> tempo dentro da cena) usado para sincronizar as animações.
Uso: python3 montar_voz_pj_2027.py
"""
import json, os, subprocess

PROJ = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "projetos", "pj-hoje-2027")
SRC = os.path.join(PROJ, "voz", "nova-gravacao-25.m4a")
PAUSA_MAX, PAUSA_NOVA = 0.55, 0.35          # pausas acima de 0,55 s viram 0,35 s
TEMPO = 1.10                                # aceleração da fala (sem mudar o tom)

# trechos mantidos por cena (segundos da gravação original); entre eles, cortes de regravação
CENAS = [
    [(26.90, 33.95), (37.30, 46.80)],                         # 1  Muitos têm dúvidas... 1º de janeiro
    [(47.80, 62.60), (64.60, 73.65), (82.75, 90.15)],          # 2  Hoje... (sem "PIS e Cofins 3,35%")
    [(91.15, 101.95)],                                         # 3  Numa venda de 500 mil...
    [(102.95, 135.15)],                                        # 4  Em 2027...
    [(136.70, 148.45), (154.05, 159.65)],                      # 5  No mesmo exemplo... (sem "o total cai cai. Cancelo...")
    [(161.65, 171.60), (179.70, 187.45), (197.45, 206.20)],    # 6  Mas o salto... (sem as duas regravações)
    [(206.20, 216.10)],                                        # 7  Antes de vender...
]

sil = [tuple(map(float, l.split())) for l in open(os.path.join(PROJ, "voz", "silencios.txt"))]

def partes(a, b):
    """Divide [a,b] encurtando pausas longas internas. Retorna lista de (ini, fim)."""
    out, cur = [], a
    for s0, s1 in sil:
        s0, s1 = max(s0, a), min(s1, b)
        if s1 - s0 > PAUSA_MAX and s0 > a and s1 < b:
            meio = PAUSA_NOVA / 2
            out.append((cur, s0 + meio)); cur = s1 - meio
    out.append((cur, b)); return out

mapa = []
for i, trechos in enumerate(CENAS):
    segs = [p for a, b in trechos for p in partes(a, b)]
    filtros, t, m = [], 0.0, []
    for k, (a, b) in enumerate(segs):
        filtros.append(f"[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.015,afade=t=out:st={b-a-0.02:.3f}:d=0.02[s{k}]")
        m.append([a, b, t]); t += b - a
    cadeia = "".join(f"[s{k}]" for k in range(len(segs))) + f"concat=n={len(segs)}:v=0:a=1," \
             f"atempo={TEMPO},highpass=f=80,afftdn=nf=-28,acompressor=threshold=-20dB:ratio=3:attack=5:release=80,aresample=44100[out]"
    dst = os.path.join(PROJ, "audio", f"proc0{i+1}.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", SRC, "-filter_complex", ";".join(filtros) + ";" + cadeia,
                    "-map", "[out]", "-ac", "1", dst], check=True)
    mapa.append(m); print(f"cena {i+1}: {t / TEMPO:.2f}s ({len(segs)} pedaços)")
json.dump({"tempo": TEMPO, "mapa": mapa}, open(os.path.join(PROJ, "voz", "mapa.json"), "w"))
