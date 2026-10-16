# -*- coding: utf-8 -*-
"""PA/MS 2 — registro reprodutível de todas as buscas realizadas nas Actas.

Cada busca é declarada como um dicionário com rótulo, expressão regular,
volumes e finalidade. O script executa todas e grava o resultado em
05_dados_processados/registro_de_buscas.json, com contagem por volume,
número de páginas atingidas e as primeiras ocorrências localizadas.

Reprodução:  python3 06_codigo/35_registro_de_buscas.py
"""
import os, re, json
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRUTO = os.path.join(BASE, "04_dados_brutos")
VOLS = [("vol1", "I"), ("vol2", "II"), ("vol3", "III"), ("vol4", "IV")]

BUSCAS = [
 # --- léxico de triagem (Apêndice B) -------------------------------------
 ("LEX-01", "indígena e flexões",            r"ind[ií]gena",                       "triagem: identificar páginas com matéria indígena"),
 ("LEX-02", "pueblos indígenas",             r"pueblos?\s+ind[ií]gena",            "triagem: uso do termo povo aplicado aos indígenas"),
 ("LEX-03", "hábitat",                       r"h[áa]bitat",                        "triagem: termo que substituiu território"),
 ("LEX-04", "aborigen / étnico",             r"abor[ií]gen|[ée]tnic",              "triagem: designações alternativas"),
 ("LEX-05", "lenguas / idiomas indígenas",   r"(?:lenguas?|idiomas?)\s+(?:ind[ií]gena|abor[ií]gen)", "triagem: dispositivo linguístico"),
 ("LEX-06", "derechos originarios",          r"derechos?\s+originari",             "triagem: fundamento do direito territorial"),
 ("LEX-07", "demarcación",                   r"demarcaci",                         "triagem: procedimento territorial"),
 ("LEX-08", "resguardo / comunidades ind.",  r"resguardo|comunidades?\s+ind[ií]gena", "triagem: sujeito coletivo"),
 ("LEX-09", "pueblo (isolado) — EXCLUÍDO",   r"\bpueblos?\b",                      "excluído do léxico por polissemia; contagem registrada para justificar a exclusão"),

 # --- organizações (Apêndice C.1) ----------------------------------------
 ("ORG-01", "CONIVE",                        r"CONIVE|Consejo\s+Nacional\s+Indio", "atuação organizacional direta perante a ANC"),
 ("ORG-02", "Conibe (grafia incorreta)",     r"\bConibe\b",                        "verificação da única ocorrência aproximada de CONIVE"),
 ("ORG-03", "FIB / Federación Indígena",     r"Federaci[óo]n\s+Ind[ií]gena",       "organização convocante do Congresso de março"),
 ("ORG-04", "ORPIA",                         r"ORPIA|Organizaci[óo]n\s+Regional\s+de\s+Pueblos", "organização convocante"),
 ("ORG-05", "KUYUJANI",                      r"KUYUJANI",                          "organização convocante"),
 ("ORG-06", "COICA",                         r"COICA|Coordinadora\s+Ind[ií]gena\s+de\s+la\s+Cuenca", "remetente citado no relatório da comissão"),
 ("ORG-07", "Rigoberta Menchú",              r"Rigoberta\s+Mench[úu]",             "remetente citado no relatório da comissão"),
 ("ORG-08", "Convenio 169 / OIT",            r"Convenio\s*(?:n[°º.]?\s*)?169|OIT\b|Organizaci[óo]n\s+Internacional\s+del\s+Trabajo", "difusão de norma internacional"),

 # --- atores (Apêndice D) ------------------------------------------------
 ("ATO-01", "Pocaterra",                     r"POCATERRA",                         "representante indígena, região ocidental"),
 ("ATO-02", "Guevara",                       r"GUEVARA",                           "representante indígena, região sul"),
 ("ATO-03", "González (José Luis)",          r"GONZ[ÁA]LEZ\s*\(JOS[ÉE]\s+LUIS",    "representante indígena, região oriental"),
 ("ATO-04", "Uriana",                        r"URIANA",                            "constituinte indígena eleita fora dos três assentos"),
 ("ATO-05", "Guarulla",                      r"GUARULLA",                          "aliado, experiência regional amazônica"),
 ("ATO-06", "Visconti",                      r"VISCONTI",                          "opositor principal"),
 ("ATO-07", "Olavarría",                     r"OLAVARR[ÍI]A",                      "opositor principal"),
 ("ATO-08", "Istúriz",                       r"IST[ÚU]RIZ",                        "mediador, coordenador da comissão mista"),
 ("ATO-09", "Isaías Rodríguez",              r"RODR[ÍI]GUEZ\s+D[ÍI]AZ|RODR[ÍI]GUEZ\s*\(ISA[ÍI]AS", "decisor que registrou a transmissão do repertório comparado"),
 ("ATO-10", "Ricardo Combellas",             r"Ricardo\s+Combellas|COMBELLAS",      "autor da emenda de fronteiras"),
 ("ATO-11", "Adán Chávez",                   r"CH[ÁA]VEZ\s+FR[ÍI]AS\s*\(AD[ÁA]N|Ad[áa]n\s+Ch[áa]vez", "declarou a origem externa da proposta transitória"),
 ("ATO-12", "Luis Bello (assessor)",         r"Luis\s+(?:Jes[úu]s\s+)?Bello", "assessor dos povos indígenas, presente nos dois espaços técnicos"),

 # --- episódios e dispositivos (Apêndice C.2) ----------------------------
 ("EPI-01", "criação da comissão indígena",  r"Creaci[óo]n\s+de\s+la\s+Comisi[óo]n\s+de\s+los\s+Derechos\s+de\s+los\s+Pueblos\s+Ind[ií]genas", "proposta de Pocaterra, 7 ago."),
 ("EPI-02", "aprovada por unanimidade",      r"Aprobada\s+por\s+unanimidad",        "forma de aprovação"),
 ("EPI-03", "constituciones americanas",     r"constituciones\s+americanas",        "transmissão do repertório comparado"),
 ("EPI-04", "comissão mista",                r"comisi[óo]n\s+mixta",                "foro de negociação sobre povo e território"),
 ("EPI-05", "verificación nominal",          r"verificaci[óo]n\s+nominal",          "pedido de votação nominal"),
 ("EPI-06", "voto salvado",                  r"voto\s+salvado|votos\s+salvados",    "registro de discordância"),
 ("EPI-07", "medicina tradicional",          r"medicina\s+tradicional",             "art. 122"),
 ("EPI-08", "propiedad intelectual",         r"propiedad\s+intelectual",            "art. 124"),
 ("EPI-09", "jurisdicción especial",         r"jurisdicci[óo]n\s+especial",         "art. 260"),
 ("EPI-10", "regiones autónomas",            r"regiones\s+aut[óo]nomas",            "demanda derrotada"),
 ("EPI-11", "consentimiento",                r"consentimiento",                     "demanda derrotada; art. 120 ficou em consulta"),
 ("EPI-12", "circuitos especiales",          r"circuitos\s+especiales",             "representação política"),
 ("ATO-13", "Bello — todas as ocorrências",  r"\bBello\b",                       "controle: a maioria das ocorrências é de homônimos (taquígrafa e universidade)"),
 ("EPI-14", "autonomía regional",           r"regi[óo]n(?:es)?\s+aut[óo]noma|autonom[íi]a\s+regional", "demanda central de março: verificação de ausência total"),
 ("EPI-15", "seguridad de fronteras",        r"seguridad\s+de\s+(?:las\s+)?fronteras|zonas?\s+fronteriza", "emenda do art. 327"),
]

def paginas(vol):
    return open(os.path.join(BRUTO, vol + ".txt"), encoding="utf-8", errors="replace").read().split("\f")

def main():
    cache = {v: paginas(v) for v, _ in VOLS}
    saida = []
    for cod, rot, padrao, fim in BUSCAS:
        rx = re.compile(padrao, re.I)
        linha = {"codigo": cod, "rotulo": rot, "expressao": padrao, "finalidade": fim,
                 "ocorrencias": {}, "paginas": {}, "total_ocorrencias": 0,
                 "total_paginas": 0, "primeiras_paginas": {}}
        for v, rom in VOLS:
            oc = pg = 0; prim = []
            for i, p in enumerate(cache[v], 1):
                n = len(rx.findall(p))
                if n:
                    oc += n; pg += 1
                    if len(prim) < 5: prim.append(i)
            linha["ocorrencias"][rom] = oc
            linha["paginas"][rom] = pg
            linha["primeiras_paginas"][rom] = prim
            linha["total_ocorrencias"] += oc
            linha["total_paginas"] += pg
        saida.append(linha)
    destino = os.path.join(BASE, "05_dados_processados", "registro_de_buscas.json")
    json.dump(saida, open(destino, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("%-8s %-34s %7s %7s   %s" % ("código", "expressão buscada", "ocorr.", "págs.", "I / II / III / IV"))
    print("-" * 104)
    for l in saida:
        print("%-8s %-34s %7d %7d   %s" % (l["codigo"], l["rotulo"][:34], l["total_ocorrencias"],
              l["total_paginas"], " / ".join(str(l["ocorrencias"][r]) for r in ("I","II","III","IV"))))
    print("\n->", destino)

if __name__ == "__main__":
    main()
