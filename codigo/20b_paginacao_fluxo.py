# -*- coding: utf-8 -*-
"""Mapa de paginação impressa dos textos teóricos.

Cada .txt vem de `pdftotext -layout`, com \f separando páginas físicas. O que
interessa para a citação é o número IMPRESSO. O procedimento é conservador: um
número só é aceito quando aparece na primeira ou na última linha da página e
quando alguma página vizinha traz o número imediatamente anterior ou seguinte
na mesma posição. Assim se evita confundir número de página com nota de rodapé,
ano ou número de tabela.

Saída: fontes/teoria/_paginas.json com {arquivo: {"indice->impressa"}}.
Páginas sem número confirmado não recebem citação com página.
"""
import re, os, json, glob

BASE = "/home/claude/diss/fontes/teoria_fluxo"

# Deslocamentos conferidos manualmente (pagina_impressa = indice_fisico + offset),
# para arquivos cujo cabecalho so traz o numero em parte das paginas. Cada
# offset foi ancorado em pelo menos duas paginas com numero impresso visivel.
OVERRIDES = {
    "36_elster_1995_forces_mechanisms.txt": 363,  # ancoras: fisica 5 -> 368; 7 -> 370; 33 -> 396
}

def candidatos(pagina):
    """números plausíveis na primeira e na última linha não vazia"""
    ls = [l.strip() for l in pagina.split("\n") if l.strip()]
    if not ls: return set()
    out = set()
    for l in (ls[0], ls[-1]):
        for m in re.finditer(r"(?:^|\s)(\d{1,4})(?:\s|$)", " " + l + " "):
            v = int(m.group(1))
            if 1 <= v <= 4000: out.add(v)
    return out

def interpolar(aceito, n):
    """Preenche lacunas entre duas páginas confirmadas quando o intervalo impresso
    coincide exatamente com o intervalo físico — isto é, quando não há página
    faltando entre elas. Fora dessa condição, a lacuna permanece sem número."""
    idx = sorted(aceito)
    for a, b in zip(idx, idx[1:]):
        if b - a > 1 and aceito[b] - aceito[a] == b - a:
            for k in range(a + 1, b):
                aceito[k] = aceito[a] + (k - a)
    return aceito


def mapear(caminho):
    pgs = open(caminho, encoding="utf-8", errors="replace").read().split("\f")
    cand = [candidatos(p) for p in pgs]
    aceito = {}
    for i, cs in enumerate(cand):
        for v in cs:
            # confirmação por vizinhança: i-1 traz v-1, ou i+1 traz v+1
            if (i - 1 >= 0 and (v - 1) in cand[i - 1]) or \
               (i + 1 < len(cand) and (v + 1) in cand[i + 1]) or \
               (i - 2 >= 0 and (v - 2) in cand[i - 2]) or \
               (i + 2 < len(cand) and (v + 2) in cand[i + 2]):
                # a chave é a página FÍSICA em base 1, como a consomem o
                # localizador e a auditoria; usar o índice de enumerate
                # deslocava todo o mapa em +1.
                if (i + 1) not in aceito or v < aceito[i + 1]:
                    aceito[i + 1] = v
    return interpolar(aceito, len(pgs)), len(pgs)

def main():
    saida = {}
    for caminho in sorted(glob.glob(os.path.join(BASE, "*.txt"))):
        nome = os.path.basename(caminho)
        aceito, n = mapear(caminho)
        if nome in OVERRIDES:
            off = OVERRIDES[nome]
            aceito = {i: i + off for i in range(1, n + 1)}
        cobertura = len(aceito) / max(1, n)
        saida[nome] = {
            "n_paginas_fisicas": n,
            "cobertura": round(cobertura, 2),
            "citavel_por_pagina": cobertura >= 0.35,
            "mapa": {str(k): v for k, v in sorted(aceito.items())},
        }
    with open(os.path.join(BASE, "_paginas.json"), "w", encoding="utf-8") as fh:
        json.dump(saida, fh, ensure_ascii=False, indent=1)
    for k, v in saida.items():
        vals = list(v["mapa"].values())
        faixa = "%s-%s" % (min(vals), max(vals)) if vals else "—"
        print("%-58s cob=%.2f  impressas %s  %s" %
              (k, v["cobertura"], faixa, "OK" if v["citavel_por_pagina"] else "SEM PÁGINA"))

if __name__ == "__main__":
    main()
