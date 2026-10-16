# -*- coding: utf-8 -*-
"""PA/MS 2 — cálculo da influência lobista sobre o módulo VIII do CSSM.

Aplica, sem alteração, a fórmula do modelo do projeto:

    Li = |x - y| - |x' - y|

em que y é a preferência do grupo, x a posição inicial dos decisores e x' o
resultado constitucional. Os três documentos são, respectivamente, a pauta do
Congresso Extraordinário dos Povos Indígenas (março de 1999), a proposta
presidencial de 5 de agosto de 1999 e o texto sancionado.

O que o script NÃO faz: alterar a fórmula, criar índices auxiliares ou ponderar
dimensões. O que ele declara é o DOMÍNIO sobre o qual a fórmula é agregada,
conforme a validação de y por dimensão descrita no Capítulo 4 e no Apêndice E.3.

A validação distingue três situações. Em uma dimensão, y pode ser preferência
documentada; preferência documentada como piso, quando o resultado veio a
excedê-la; ou silêncio documental, quando o documento nada dispõe sobre a
matéria que a dimensão mede. Onde y é silêncio, o valor de Li não é
interpretável, porque a fórmula mede distância a um ponto ideal e um silêncio
codificado como zero é indistinguível, para ela, de uma preferência por ausência
de direito. Essa dimensão é reportada isoladamente e fica fora da média.

Fonte: 05_dados_processados/codificacao_cssm.json
Saídas: 07_tabelas/li_por_dimensao.csv e 07_tabelas/li_agregacoes.csv

Reprodução:  python3 06_codigo/03_css_li.py
"""
import csv, json, os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTE = os.path.join(BASE, "05_dados_processados", "codificacao_cssm.json")
SAIDA = os.path.join(BASE, "07_tabelas")

DIMS = ["IND.I", "IND.II", "IND.III", "IND.IV", "IND.V", "IND.VI"]
ROTULO = {"IND.I": "línguas", "IND.II": "território e recursos", "IND.III": "educação",
          "IND.IV": "representação política", "IND.V": "salvaguardas positivas",
          "IND.VI": "outras garantias jurídicas"}

# Validação de y por dimensão (Apêndice E.3). "silencio" exclui da média principal.
SITUACAO_Y = {
    "IND.I":  "documentada como piso",
    "IND.II": "documentada",
    "IND.III": "documentada",
    "IND.IV": "silencio",
    "IND.V":  "documentada",
    "IND.VI": "documentada",
}



def perfil(docs, chave):
    return {d: docs[chave][d]["score"] for d in DIMS}


def li(x, xl, y, k):
    return abs(x[k] - y[k]) - abs(xl[k] - y[k])


def media(vals):
    return round(sum(vals) / len(vals), 4) if vals else None


def regime(x, y, k):
    if x[k] < y[k]:  return "x abaixo de y — regime normal"
    if x[k] == y[k]: return "x igual a y — todo ganho conta negativo"
    return "x acima de y — todo ganho conta negativo"


def main():
    docs = json.load(open(FONTE, encoding="utf-8"))["documentos"]
    y, x, xl = perfil(docs, "AG"), perfil(docs, "T0P"), perfil(docs, "DF")
    os.makedirs(SAIDA, exist_ok=True)

    L = {k: li(x, xl, y, k) for k in DIMS}
    documentadas = [k for k in DIMS if SITUACAO_Y[k] != "silencio"]

    print("CÁLCULO POR DIMENSÃO")
    print("%-9s %-26s %4s %4s %5s %8s %8s %6s  %s" %
          ("subgrupo", "rótulo", "y", "x", "x'", "|x-y|", "|x'-y|", "Li", "situação de y"))
    linhas = []
    for k in DIMS:
        a, b = abs(x[k] - y[k]), abs(xl[k] - y[k])
        print("%-9s %-26s %4d %4d %5d %8d %8d %+6d  %s" %
              (k, ROTULO[k], y[k], x[k], xl[k], a, b, L[k], SITUACAO_Y[k]))
        linhas.append([k, ROTULO[k], y[k], x[k], xl[k], a, b, L[k],
                       SITUACAO_Y[k], regime(x, y, k)])

    print("\nMÉDIAS DOS DOCUMENTOS")
    for rot, p in (("y  (pauta de março)", y), ("x  (proposta presidencial)", x), ("x' (texto sancionado)", xl)):
        print("   %-28s seis dimensões %.4f | cinco com y documentado %.4f" %
              (rot, media([p[k] for k in DIMS]), media([p[k] for k in documentadas])))

    # --- agregações ---------------------------------------------------------
    ag = []
    ag.append(("cinco dimensões com y documentado (PRINCIPAL)",
               media([L[k] for k in documentadas])))
    ag.append(("seis dimensões", media([L[k] for k in DIMS])))
    normal = [k for k in DIMS if x[k] < y[k]]
    ag.append(("três dimensões em regime normal (x < y)", media([L[k] for k in normal])))
    # a fórmula é aplicada às médias NÃO arredondadas, para não introduzir
    # erro de arredondamento no resultado agregado
    mx  = sum(x[k]  for k in DIMS) / len(DIMS)
    my  = sum(y[k]  for k in DIMS) / len(DIMS)
    mxl = sum(xl[k] for k in DIMS) / len(DIMS)
    ag.append(("fórmula aplicada às médias das seis dimensões",
               round(abs(mx - my) - abs(mxl - my), 4)))

    print("\nAGREGAÇÕES")
    for rot, v in ag:
        print("   %-52s %+8.4f" % (rot, v))

    with open(os.path.join(SAIDA, "li_por_dimensao.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["subgrupo", "rotulo", "y", "x", "x_linha", "dist_x_y", "dist_xl_y",
                    "Li", "situacao_de_y", "regime"])
        w.writerows(linhas)
    with open(os.path.join(SAIDA, "li_agregacoes.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["dominio_de_agregacao", "valor"])
        w.writerows([[r, v] for r, v in ag])
    print("\ntabelas gravadas em 07_tabelas/")


if __name__ == "__main__":
    main()
