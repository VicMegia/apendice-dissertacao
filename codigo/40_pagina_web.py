# -*- coding: utf-8 -*-
"""PA/MS 2 — gera a página web de replicação a partir dos mesmos dados da dissertação.

Junta em um único arquivo HTML autossuficiente:
  04_dados_brutos/vol1..4.txt          texto das Actas, normalizado e comprimido em gzip
  05_dados_processados/codificacao_cssm.json
  05_dados_processados/registro_de_buscas.json
  05_dados_processados/corpus_caracterizacao.json

Nenhum número é digitado no HTML: a tabela de codificação, as cinco agregações de Li, o
registro das 44 buscas e a caracterização do corpus são montados no navegador a partir
desses arquivos. A busca livre reproduz o procedimento de 02_busca.py — normalização de
espaços antes da busca, página impressa nos volumes I e III, página do arquivo nos II e IV.

Uso:  python3 06_codigo/40_pagina_web.py 06_codigo/pagina_modelo.html saida.html
"""
import base64, gzip, io, json, os, re, sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WS = re.compile(r"\s+")
VOLS = ["vol1", "vol2", "vol3", "vol4"]


def main(modelo, saida):
    actas = {}
    for v in VOLS:
        caminho = os.path.join(BASE, "04_dados_brutos", v + ".txt")
        pags = open(caminho, encoding="utf-8", errors="replace").read().split("\f")
        actas[v] = [WS.sub(" ", p).strip() for p in pags]

    proc = os.path.join(BASE, "05_dados_processados")
    meta = {
        "codificacao": json.load(open(os.path.join(proc, "codificacao_cssm.json"), encoding="utf-8")),
        "buscas": json.load(open(os.path.join(proc, "registro_de_buscas.json"), encoding="utf-8")),
        "corpus": json.load(open(os.path.join(proc, "corpus_caracterizacao.json"), encoding="utf-8")),
    }

    bruto = json.dumps(actas, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    # mtime=0 torna a compressão determinística: o mesmo corpus gera o mesmo arquivo
    buf = io.BytesIO()
    with gzip.GzipFile(fileobj=buf, mode="wb", compresslevel=9, mtime=0) as fh:
        fh.write(bruto)
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    mjson = json.dumps(meta, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")

    html = open(modelo, encoding="utf-8").read().replace("__META__", mjson).replace("__ACTAS__", b64)
    open(saida, "w", encoding="utf-8").write(html)
    print("%s — %.2f MB; %d páginas embutidas" %
          (saida, len(html.encode("utf-8")) / 1048576, sum(len(actas[v]) for v in VOLS)))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(__doc__); sys.exit(1)
    main(sys.argv[1], sys.argv[2])
