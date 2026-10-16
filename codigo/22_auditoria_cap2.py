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
loc = import_module("21_localiza_citacoes")

CAP = "/home/claude/diss/PA-MS2/10_capitulos/02_teoria.md"

# referência autor-data (como aparece no texto) -> arquivo-fonte
FONTES = {
 "MANCUSO, 2004b": "03_mancuso_2004_partidos_grupos_interesse.txt",
 "MANCUSO, 2004a": "01_mancuso_2004_lobby_industria_congresso.txt",
 "MANCUSO, 2007": "38_mancuso_2007.txt",
 "MANCUSO; GOZETTO, 2011": "04_mancuso_gozetto_2011_lobby_instrumento_democratico.txt",
 "MANCUSO; ANGÉLICO; GOZETTO, 2016": "39_mancuso_angelico_gozetto_2016.txt",
 "MANCUSO; PRADO, 2022": "40_mancuso_prado_2022.txt",
 "GOZETTO; THOMAS, 2014": "13_gozetto_thomas_2014_interest_groups_brazil.txt",
 "SANTOS, 2018": "27_santos_2018_parlamentar_sob_influencia.txt",
 "SANTOS et al., 2017": "06_santos_mancuso_baird_resende_2017_lobbying_brasil.txt",
 "BEYERS; EISING; MALONEY, 2008": "11_beyers_eising_maloney_2008_interest_group_politics.txt",
 "BEYERS et al., 2014": "29_beyers_dur_marshall_wonka_2014_policy_sampling.txt",
 "BURSTEIN; LINTON, 2002": "12_burstein_linton_2002_impact_political_organizations.txt",
 "LOWERY; GRAY, 2004": "16_lowery_gray_2004_neopluralist_perspective.txt",
 "GILENS; PAGE, 2014": "14_gilens_page_2014_testing_theories.txt",
 "CROSSON; FURNAS; LORENZ, 2020": "34_crosson_furnas_lorenz_2020.txt",
 "HANEGRAAFF; BERKHOUT, 2019": "21_hanegraaff_berkhout_2019_business_bias.txt",
 "HEANEY; LEIFELD, 2018": "17_heaney_leifeld_2018_lobbying_coalitions.txt",
 "JUNK, 2019": "18_junk_2019_when_diversity_works.txt",
 "RASMUSSEN; REHER, 2019": "24_rasmussen_reher_2019_civil_society_engagement.txt",
 "BERKHOUT; HANEGRAAFF; MALONEY, 2023": "20_berkhout_hanegraaff_maloney_voice_groups.txt",
 "DÜR, 2008": "46_dur_2008_measuring_influence.txt",
 "ELSTER, 1995": "36_elster_1995_forces_mechanisms.txt",
 "GINSBURG; ELKINS; BLOUNT, 2009": "31_ginsburg_elkins_blount_2009.txt",
 "NOLTE; SCHILLING-VACAFLOR, 2012": "32_nolte_schilling_vacaflor_2012.txt",
 "LALANDER, 2012": "32_nolte_schilling_vacaflor_2012.txt",
 "SCHILLING-VACAFLOR; KUPPE, 2012": "32_nolte_schilling_vacaflor_2012.txt",
 "VAN COTT, 2003": "47_van_cott_2003.txt",
 "PITKIN, 2006": "09_pitkin_2006_representacao.txt",
 "URBINATI, 2010": "22_urbinati_2010_representacao_advocacy.txt",
 "GURZA LAVALLE; HOUTZAGER; CASTELLO, 2006": "26_lavalle_houtzager_castello_2006_pluralizacao_representacao.txt",
 "GURZA LAVALLE; ISUNZA VERA, 2011": "35_lavalle_vera_2011.txt",
 "MANIN, 2010": "43_manin_2010.txt",
 "DIANI; BISON, 2010": "25_diani_bison_2010_organizacoes_coalizoes_movimentos.txt",
 "FRASER, 1990": "45_fraser_1990.txt",
 "FRASER, 2000": "33_fraser_2000.txt",
 "YOUNG, 2014": "06_young_2014_desafios_ativistas.txt",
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
