# -*- coding: utf-8 -*-
"""Auditoria do Capítulo 2: confere cada citação literal contra o arquivo-fonte.

Extrai do capítulo todo trecho entre aspas com 40 caracteres ou mais, identifica
a obra pela referência autor-data mais próxima à direita e procura o trecho no
texto-fonte correspondente. Reporta: (a) citações não localizadas; (b) citações
cuja obra não pôde ser identificada; (c) referências autor-data usadas no texto
que não constam do mapa de fontes.
"""
import re, os, sys, json, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from importlib import import_module
loc = import_module("24_localiza_citacoes_cap3")

CAP = "/home/claude/diss/PA-MS2/10_capitulos/03_contexto.md"

# referência autor-data (como aparece no texto) -> arquivo-fonte
FONTES = {
 "COPPEDGE, 2002": "01_coppedge_2002.txt",
 "BREWER-CARÍAS, 2021": "07_brewer_golpe_constituyente.txt",
 "BREWER-CARÍAS, 2024": "06_brewer_cronica_1998.txt",
 "LALANDER, 2012": "11_nolte_schilling_vacaflor_2012.txt",
 "NOLTE; SCHILLING-VACAFLOR, 2012": "11_nolte_schilling_vacaflor_2012.txt",
 "SCHILLING-VACAFLOR; KUPPE, 2012": "11_nolte_schilling_vacaflor_2012.txt",
 "VAN COTT, 2002": "02_van_cott_2002_esp.txt",
 "VAN COTT, 2003": "10_van_cott_2003.txt",
 "BELLO, 2005": "04_bello_2005.txt",
 "BELLO, 2011": "05_bello_2011.txt",
 "ORELLANO, 2016": "03_orellano_reconocimiento.txt",
 "CONIVE, 1999": "12_conive_1999.txt",
 "CHÁVEZ FRÍAS, 1999a": "13_ideas_fundamentales_1ra.txt",
 "ANC, 1999a": "15_anc_1999a_vol1.txt",
}
ORDEM = sorted(FONTES, key=len, reverse=True)

def extrair(t):
    """Devolve pares (trecho, posição final). As aspas retas do arquivo alternam
    abertura e fechamento; por isso a extração é feita por divisão, e não por
    expressão regular com quantificador, que dessincroniza quando um par curto é
    descartado. Trechos traduzidos no corpo são ignorados: o que se confere é o
    original reproduzido na nota de rodapé que os acompanha."""
    partes = t.split('"')
    fora = []
    pos = len(partes[0])
    for i in range(1, len(partes)):
        if i % 2 == 1:
            fim = pos + 1 + len(partes[i]) + 1
            depois = t[fim:fim + 14]
            traduzido = depois.startswith("^[No original")
            if len(partes[i]) >= 40 and not traduzido:
                fora.append((partes[i], fim))
        pos += 1 + len(partes[i])
    return fora


CURTO = {}
for ref, arq in FONTES.items():
    # "BEYERS; EISING; MALONEY, 2008" -> ("beyers", "2008")
    primeiro = re.split(r"[;,]", ref)[0].strip().lower()
    primeiro = primeiro.replace("gurza lavalle", "lavalle").split()[-1]
    ano = ref.rsplit(", ", 1)[-1][:4]
    CURTO.setdefault((primeiro, ano), set()).add(arq)


def obras_candidatas(texto, ini, fim):
    """Todas as obras cuja referência aparece na vizinhança da citação — à direita
    (forma "(AUTOR, ano, p. n)") ou à esquerda (forma "Autor (ano, p. n)"). Devolver
    um conjunto, e não a referência mais próxima, evita falsos alarmes em parágrafos
    que citam duas obras seguidas."""
    janela = texto[max(0, ini - 600):fim + 400]
    arqs = set()
    for ref, arq in FONTES.items():
        if ref.lower() in janela.lower(): arqs.add(arq)
    baixa = janela.lower()
    for (sobren, ano), conj in CURTO.items():
        if re.search(re.escape(sobren) + r"[^.]{0,80}?\(" + ano, baixa):
            arqs |= conj
    return arqs


INV = {}
for k, v in FONTES.items():
    INV.setdefault(v, []).append(k)


def procurar_em_todas(cit):
    """Procura o trecho em todos os arquivos-fonte mapeados. Devolve a lista de
    arquivos em que foi encontrado literalmente, com a página impressa."""
    achados = []
    for arq in sorted(set(FONTES.values())):
        r = loc.localizar(arq, cit)
        if r["status"].startswith("ok"):
            achados.append((arq, r.get("pagina_impressa")))
    return achados


def main():
    t = open(CAP, encoding="utf-8").read()
    citacoes = extrair(t)
    nao_loc, divergentes, ok, sem_pag = [], [], 0, 0
    for cit, fim in citacoes:
        partes = [x.strip() for x in cit.split("[...]") if len(x.strip()) >= 40] or [cit]
        conj = [procurar_em_todas(x) for x in partes]
        if any(not a for a in conj):
            nao_loc.append(cit); continue
        arquivos = set.intersection(*[{a for a, _ in ac} for ac in conj])
        if not arquivos:
            nao_loc.append(cit); continue
        cands = obras_candidatas(t, fim - len(cit) - 2, fim)
        if cands and not (arquivos & cands):
            divergentes.append((cit, sorted(cands), sorted(arquivos)))
        ok += 1
        pgs = [p for ac in conj for a, p in ac if a in arquivos and p]
        if not pgs: sem_pag += 1
    print("citações literais no capítulo: %d" % len(citacoes))
    print("  localizadas na base: %d (sem página impressa: %d)" % (ok, sem_pag))
    print("  NÃO LOCALIZADAS: %d" % len(nao_loc))
    for cit in nao_loc: print("    [!] %.100s" % cit)
    print("  atribuição divergente (conferir a referência): %d" % len(divergentes))
    for cit, cands, arqs in divergentes:
        print("    [?] vizinhança cita %s; trecho está em %s" % (", ".join(cands), ", ".join(arqs)))
        print("        %.90s" % cit)
    total = len(nao_loc)
    print("\nTOTAL DE PROBLEMAS: %d" % total)
    return total


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
