# -*- coding: utf-8 -*-
"""PA/MS 2 — busca por expressão regular nas Actas, com página e contexto.

O texto é normalizado antes da busca: quebras de linha e espaços múltiplos são
reduzidos a um espaço. Sem isso, uma expressão de duas ou mais palavras falha
sempre que ela atravessa uma quebra de linha, o que é frequente em um documento
diagramado em coluna estreita.

A página reportada é a página FÍSICA do arquivo. Nos volumes I e III ela coincide
com o número impresso, conferido página a página. Nos volumes II e IV não há
número impresso, e a página reportada é a do arquivo.

Uso:
    python3 06_codigo/02_busca.py "padrão"
    python3 06_codigo/02_busca.py "padrão" vol2,vol3
    python3 06_codigo/02_busca.py "padrão" vol2 600
    python3 06_codigo/02_busca.py "padrão" todos 800 100

Argumentos: padrão (expressão regular), volumes, tamanho da janela de contexto e
número máximo de ocorrências a exibir.
"""
import os, re, sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WS = re.compile(r"\s+")
IMPRESSA = {"vol1": True, "vol2": False, "vol3": True, "vol4": False}


def buscar(padrao, vols=("vol1", "vol2", "vol3", "vol4"), janela=800, maxn=40):
    rx = re.compile(padrao, re.I)
    n = 0
    for v in vols:
        caminho = os.path.join(BASE, "04_dados_brutos", v + ".txt")
        if not os.path.exists(caminho):
            print("ausente: %s — rode antes 01_ingestao_actas.py" % caminho)
            continue
        paginas = open(caminho, encoding="utf-8", errors="replace").read().split("\f")
        for i, bruta in enumerate(paginas):
            p = WS.sub(" ", bruta)          # normaliza antes de buscar
            for m in rx.finditer(p):
                a = max(0, m.start() - janela // 3)
                marca = "p. impressa" if IMPRESSA[v] else "p. do arquivo"
                print("[%s | %s %d] %s\n" % (v, marca, i + 1, p[a:a + janela].strip()))
                n += 1
                if n >= maxn:
                    print("(interrompido em %d ocorrências; use o quarto argumento para ampliar)" % maxn)
                    return
    if n == 0:
        print("nenhuma ocorrência de %r" % padrao)
    else:
        print("total exibido: %d" % n)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(1)
    arg = sys.argv[2] if len(sys.argv) > 2 else "todos"
    vols = ("vol1", "vol2", "vol3", "vol4") if arg in ("todos", "all") else tuple(arg.split(","))
    janela = int(sys.argv[3]) if len(sys.argv) > 3 else 800
    maxn = int(sys.argv[4]) if len(sys.argv) > 4 else 40
    buscar(sys.argv[1], vols, janela, maxn)
