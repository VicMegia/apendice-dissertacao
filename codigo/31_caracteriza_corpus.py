# -*- coding: utf-8 -*-
"""PA/MS 2 — caracterização do corpus primário das Actas.

Produz os números que a seção de dados do Capítulo 4 reporta. Nenhum número do
capítulo é digitado à mão: todos saem daqui. O script também DECLARA o que não
pôde ser verificado — em particular, quais volumes trazem número de página
impresso e quais não trazem.
"""
import os, re, json
from collections import Counter, defaultdict
from datetime import date

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRUTO = os.path.join(BASE, "04_dados_brutos")
VOLS = ["vol1", "vol2", "vol3", "vol4"]
ROM = {"vol1": "I", "vol2": "II", "vol3": "III", "vol4": "IV"}

MES = {"enero":1,"febrero":2,"marzo":3,"abril":4,"mayo":5,"junio":6,"julio":7,
       "agosto":8,"septiembre":9,"setiembre":9,"octubre":10,"noviembre":11,"diciembre":12}

CABECALHO = re.compile(
    r"Sesi[óo]n\s+(Ordinaria|Extraordinaria|de\s+Instalaci[óo]n|Especial|Solemne)"
    r"[^\n]{0,60}?d[ií]a\s+(?:[a-záéíóú]+\s+)?([0-3]?\d)\s+de\s+([a-záéíóú]+)\s+de\s+((?:19|20)\d\d)", re.I)

TOMADA_PALAVRA = re.compile(
    r"\b(?:EL |LA )?(?:CONSTITUYENTE|PRESIDENTE|PRESIDENTA|SECRETARIO|SECRETARIA)\b"
    r"[^\n]{0,45}?\.-", re.I)

# léxico restrito: termos que só ocorrem em contexto de matéria indígena.
# "pueblo" isolado foi deliberadamente EXCLUÍDO por ser polissêmico no diário
# ("el pueblo venezolano"), o que inflaria a contagem sem indicar a matéria.
LEXICO = {
 "indígena/indígenas": r"ind[ií]gena",
 "pueblos indígenas":  r"pueblos?\s+ind[ií]gena",
 "hábitat":            r"h[áa]bitat",
 "aborigen/étnic-":    r"abor[ií]gen|[ée]tnic",
 "lenguas/idiomas ind.": r"(?:lenguas?|idiomas?)\s+(?:ind[ií]gena|abor[ií]gen)",
 "derechos originarios": r"derechos?\s+originari",
 "demarcación":        r"demarcaci",
 "resguardo/comunidad ind.": r"resguardo|comunidades?\s+ind[ií]gena",
}
RX = {k: re.compile(v, re.I) for k, v in LEXICO.items()}
QUALQUER = re.compile("|".join(LEXICO.values()), re.I)


def rodape(pagina):
    """Número impresso, quando existir. O diário não é uniforme: o volume I traz
    o número solto ao pé da página e o volume III o traz no formato "Pág: N".
    Os volumes II e IV não trazem número impresso — condição que o script
    registra em vez de contornar."""
    ls = [l.strip() for l in pagina.split("\n") if l.strip()]
    if not ls: return None
    for l in (ls[-1], ls[0]):
        m = re.fullmatch(r"(?:P[áa]g\.?:?\s*)?-?\s*(\d{1,4})\s*-?", l, re.I)
        if m: return int(m.group(1))
    return None


def main():
    rel = {"volumes": {}, "sessoes": [], "lexico": {}, "densidade": []}
    ocorr = Counter()
    sessoes = {}
    dens = defaultdict(lambda: {"paginas": 0, "ocorrencias": 0})
    tot = Counter()

    for v in VOLS:
        caminho = os.path.join(BRUTO, v + ".txt")
        pgs = open(caminho, encoding="utf-8", errors="replace").read().split("\f")
        nbytes = os.path.getsize(caminho)
        falas = paginado = coincide = com_lex = 0
        data_corrente = None
        for i, p in enumerate(pgs, 1):
            m = CABECALHO.search(p)
            if m and m.group(3).lower() in MES:
                data_corrente = "%s-%02d-%02d" % (m.group(4), MES[m.group(3).lower()], int(m.group(2)))
                sessoes.setdefault(data_corrente, {"volume": ROM[v], "pagina": i,
                                                   "tipo": m.group(1).lower()})
            falas += len(TOMADA_PALAVRA.findall(p))
            r = rodape(p)
            if r is not None:
                paginado += 1
                if r == i: coincide += 1
            n = 0
            for k, rx in RX.items():
                c = len(rx.findall(p))
                if c: ocorr[k] += c
                n += c
            if QUALQUER.search(p):
                com_lex += 1
                if data_corrente:
                    dens[(ROM[v], data_corrente)]["paginas"] += 1
                    dens[(ROM[v], data_corrente)]["ocorrencias"] += n
        rel["volumes"][ROM[v]] = {
            "bytes": nbytes, "paginas": len(pgs), "tomadas_de_palavra": falas,
            "paginas_com_numero_impresso": paginado,
            "numero_impresso_coincide_com_a_fisica": coincide,
            "paginacao_verificavel": paginado > 0.5 * len(pgs),
            "paginas_com_lexico": com_lex,
        }
        for k, val in [("bytes", nbytes), ("paginas", len(pgs)),
                       ("tomadas_de_palavra", falas), ("paginas_com_lexico", com_lex),
                       ("paginas_com_numero_impresso", paginado)]:
            tot[k] += val

    rel["total"] = dict(tot)
    rel["total"]["MB"] = round(tot["bytes"] / 1048576, 1)
    rel["total"]["proporcao_lexico_pct"] = round(100 * tot["paginas_com_lexico"] / tot["paginas"], 1)
    rel["lexico"] = dict(ocorr.most_common())
    rel["sessoes"] = [dict(data=d, **s) for d, s in sorted(sessoes.items())]
    rel["densidade"] = sorted(({"volume": k[0], "data": k[1], **val} for k, val in dens.items()),
                              key=lambda r: -r["ocorrencias"])

    # intervalos sem registro plenário
    def dt(s):
        a, b, c = s.split("-"); return date(int(a), int(b), int(c))
    ds = sorted(sessoes)
    rel["lacunas"] = [{"de": a, "ate": b, "dias": (dt(b) - dt(a)).days}
                      for a, b in zip(ds, ds[1:]) if (dt(b) - dt(a)).days > 6]

    saida = os.path.join(BASE, "05_dados_processados", "corpus_caracterizacao.json")
    json.dump(rel, open(saida, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    t = rel["total"]
    print("VOLUME, PAGINAÇÃO E VERIFICABILIDADE")
    for r, d in rel["volumes"].items():
        print("  vol. %-4s %5d p.  %6d tomadas  nº impresso em %4d p. (%s)  léxico em %4d p."
              % (r, d["paginas"], d["tomadas_de_palavra"], d["paginas_com_numero_impresso"],
                 "VERIFICÁVEL" if d["paginacao_verificavel"] else "NÃO VERIFICÁVEL",
                 d["paginas_com_lexico"]))
    print("  TOTAL     %5d p. (%.1f MB)  %6d tomadas  léxico em %d p. (%.1f%%)"
          % (t["paginas"], t["MB"], t["tomadas_de_palavra"],
             t["paginas_com_lexico"], t["proporcao_lexico_pct"]))
    print("\nSESSÕES: %d datas distintas, de %s a %s"
          % (len(rel["sessoes"]), rel["sessoes"][0]["data"], rel["sessoes"][-1]["data"]))
    print("\nINTERVALOS SEM REGISTRO PLENÁRIO (> 6 dias)")
    for l in rel["lacunas"]:
        print("   %s -> %s   %3d dias" % (l["de"], l["ate"], l["dias"]))
    print("\nLÉXICO — ocorrências")
    for k, n in rel["lexico"].items(): print("   %-26s %6d" % (k, n))
    print("\nSESSÕES DE MAIOR DENSIDADE")
    for r in rel["densidade"][:12]:
        print("   vol. %-4s %s   %3d p.  %4d ocorr." % (r["volume"], r["data"], r["paginas"], r["ocorrencias"]))
    print("\n->", saida)


if __name__ == "__main__":
    main()
