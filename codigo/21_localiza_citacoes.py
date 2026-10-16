# -*- coding: utf-8 -*-
"""Localiza citações literais nos textos teóricos e devolve a página impressa.

Há duas extrações de cada PDF: `teoria_fluxo/` (pdftotext em ordem de leitura,
melhor para artigos em duas colunas) e `teoria/` (pdftotext -layout, melhor para
tabelas). A citação é procurada primeiro na versão em fluxo. A comparação
normaliza acentuação, aspas tipográficas, pontuação e espaços — mas não altera o
texto que será impresso na dissertação.

Entrada: JSON [{"arquivo": "...", "citacao": "..."}].
Nenhuma citação entra no texto sem passar por aqui.
"""
import re, os, json, sys, unicodedata

DIRS = ["/home/claude/diss/fontes/teoria_fluxo", "/home/claude/diss/fontes/teoria"]
MAPAS = {}
for d in DIRS:
    caminho = os.path.join(d, "_paginas.json")
    MAPAS[d] = json.load(open(caminho, encoding="utf-8")) if os.path.exists(caminho) else {}

def norm(s):
    """Normaliza para comparação: primeiro uniformiza aspas tipográficas e
    travessões (a dobra para ASCII os apagaria, dessincronizando a comparação),
    depois desfaz ligaturas tipograficas (fi, fl) e remove acentuacao e
    toda pontuacao, inclusive apostrofos."""
    s = re.sub(r"\u00ad\s*", "", s)   # hifenização de fim de linha
    s = re.sub(r"[\u2018\u2019\u201c\u201d]", "'", s)
    s = re.sub(r"[\u2010-\u2015]", "-", s)
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"[^a-z0-9 ]", " ", s)
    return re.sub(r"\s+", " ", s).strip()

def sem_espacos(s):
    return s.replace(" ", "")


_CACHE = {}


def paginas(caminho):
    """Normalização das páginas em cache: os arquivos são lidos e normalizados
    uma única vez por execução."""
    if caminho not in _CACHE:
        pgs = open(caminho, encoding="utf-8", errors="replace").read().split("\f")
        _CACHE[caminho] = [(p, norm(p), sem_espacos(norm(p))) for p in pgs]
    return _CACHE[caminho]


def buscar(d, arquivo, alvo):
    caminho = os.path.join(d, arquivo)
    if not os.path.exists(caminho): return None
    cache = paginas(caminho)
    mapa = MAPAS[d].get(arquivo, {}).get("mapa", {})
    alvo_ce = sem_espacos(alvo)
    for i, (p, np, npce) in enumerate(cache):
        if alvo in np:
            return {"status": "ok", "extracao": os.path.basename(d),
                    "pagina_fisica": i + 1, "pagina_impressa": mapa.get(str(i + 1))}
        # a extração de alguns PDFs suprime espaços entre palavras; a comparação
        # sem espaços evita descartar uma citação correta por defeito da fonte
        if alvo_ce in npce:
            return {"status": "ok (fonte sem espaços)", "extracao": os.path.basename(d),
                    "pagina_fisica": i + 1, "pagina_impressa": mapa.get(str(i + 1))}
    for i in range(len(cache) - 1):
        if alvo in norm(cache[i][0] + " " + cache[i + 1][0]):
            a, b = mapa.get(str(i + 1)), mapa.get(str(i + 2))
            return {"status": "ok (atravessa páginas)", "extracao": os.path.basename(d),
                    "pagina_fisica": "%d-%d" % (i + 1, i + 2),
                    "pagina_impressa": ("%s-%s" % (a, b)) if a and b else None}
    return None

def localizar(arquivo, citacao):
    alvo = norm(citacao)
    if len(alvo) < 25: return {"status": "CITAÇÃO CURTA DEMAIS"}
    achados = [r for r in (buscar(d, arquivo, alvo) for d in DIRS) if r]
    if not achados:
        return {"status": "NÃO LOCALIZADA"}
    # entre as duas extrações, prefere a que devolve número de página impressa
    com_pagina = [r for r in achados if r["pagina_impressa"] is not None]
    r = (com_pagina or achados)[0]
    r["citavel"] = r["pagina_impressa"] is not None
    return r

def main(caminho_json):
    itens = json.load(open(caminho_json, encoding="utf-8"))
    problemas = sem_pagina = 0
    for it in itens:
        r = localizar(it["arquivo"], it["citacao"])
        it["verificacao"] = r
        if not r["status"].startswith("ok"):
            problemas += 1
            print("[!] %s :: %s :: %.70s" % (r["status"], it["arquivo"], it["citacao"]))
        elif not r.get("citavel"):
            sem_pagina += 1
            print("[~] sem página impressa :: %s :: %.60s" % (it["arquivo"], it["citacao"]))
    saida = caminho_json.replace(".json", "_verificado.json")
    json.dump(itens, open(saida, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("\ntotal=%d  não localizadas=%d  sem página=%d  -> %s" %
          (len(itens), problemas, sem_pagina, saida))

if __name__ == "__main__":
    main(sys.argv[1])
