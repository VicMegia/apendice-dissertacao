# -*- coding: utf-8 -*-
"""Reproduz as Tabelas 1 e 2 da dissertação a partir do Quadro 7.

    Li = |x - y| - |x' - y|

Calcula Li nas etapas T0 -> T1, T1 -> T2 e T0 -> T2, com a pauta de março (y) e
com o informe da comissão (y'), por dimensão, sobre as médias dos documentos e
pela média dos Li, com e sem a dimensão de representação política.

Fonte: 05_dados_processados/codificacao_cssm.json
Saídas: 07_tabelas/tabela1_li_por_dimensao.csv e 07_tabelas/tabela2_li_por_etapa.csv
Uso: python3 codigo/42_li_etapas.py
"""
import csv, json, os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = json.load(open(os.path.join(BASE, "05_dados_processados", "codificacao_cssm.json"),
                      encoding="utf-8"))["documentos"]
DIMS = ["IND.I", "IND.II", "IND.III", "IND.IV", "IND.V", "IND.VI"]
ETAPAS = [("T0P", "T1"), ("T1", "DF"), ("T0P", "DF")]
REFS = [("AG", "março (y)"), ("INF", "informe (y')")]


def media(v):
    return sum(v) / len(v)


def li(x, xl, y):
    return abs(x - y) - abs(xl - y)


def s(doc, dim):
    return DOCS[doc][dim]["score"]


def das_medias(ref, a, b, dims):
    return li(*(media([s(d, k) for k in dims]) for d in (a, b, ref)))


def media_dos_li(ref, a, b, dims):
    return media([li(s(a, k), s(b, k), s(ref, k)) for k in dims])


def grava(nome, cab, linhas):
    pasta = os.path.join(BASE, "07_tabelas")
    os.makedirs(pasta, exist_ok=True)
    with open(os.path.join(pasta, nome), "w", newline="", encoding="utf-8") as fh:
        csv.writer(fh).writerows([cab] + linhas)
    print("\n" + nome)
    for l in [cab] + linhas:
        print("  " + " | ".join(str(c) for c in l))


def main():
    t1 = [[k] + [li(s(a, k), s(b, k), s(r, k)) for r, _ in REFS for a, b in ETAPAS]
          for k in DIMS]
    t1.append(["médias"] + ["%+.2f" % das_medias(r, a, b, DIMS)
                             for r, _ in REFS for a, b in ETAPAS])
    grava("tabela1_li_por_dimensao.csv",
          ["dimensao", "y_T0T1", "y_T1T2", "y_total", "yl_T0T1", "yl_T1T2", "yl_total"], t1)
    t2 = []
    for dims, rot in ((DIMS, "todas"), ([k for k in DIMS if k != "IND.IV"], "sem representação")):
        for nome, f in (("Li das médias", das_medias), ("média dos Li", media_dos_li)):
            for r, rr in REFS:
                t2.append([rr, nome, rot] + ["%+.2f" % f(r, a, b, dims) for a, b in ETAPAS])
    grava("tabela2_li_por_etapa.csv",
          ["referencia", "calculo", "dimensoes", "T0_T1", "T1_T2", "T0_T2"], t2)


if __name__ == "__main__":
    main()
