# -*- coding: utf-8 -*-
"""NBR 10520:2023 — nome do autor na citação com apenas a inicial maiúscula.
Siglas institucionais permanecem em caixa alta."""
import re, glob, sys

SIGLAS = {"ANC","CONIVE","IWGIA","CNE","OIT","ONU","FIB","ORPIA","ORPIZ",
          "KUYUJANI","USIP","IPEA","UNESP","ABNT","CSSM","EUA"}

PARTICULAS = {"de","da","do","dos","das","e","van","von","del","della","la","le"}

def cap_palavra(p, primeira):
    if p.upper() in SIGLAS: return p.upper()
    if not primeira and p.lower() in PARTICULAS: return p.lower()
    # preserva hífen: BREWER-CARÍAS -> Brewer-Carías
    return "-".join(x[:1].upper()+x[1:].lower() for x in p.split("-"))

def cap_nome(nome):
    nome = nome.strip()
    if nome.upper() in SIGLAS: return nome.upper()
    ps = nome.split()
    return " ".join(cap_palavra(p, i==0) for i,p in enumerate(ps))

def cap_autores(bloco):
    """'MANCUSO; GOZETTO' -> 'Mancuso; Gozetto'"""
    return "; ".join(cap_nome(x) for x in bloco.split(";"))

# (AUTOR[; AUTOR], ANO...)  — só quando o bloco de autor está todo em caixa alta
CIT = re.compile(
    r"\((?P<aut>[A-ZÀ-ÜÇ][A-ZÀ-ÜÇ' ’.;-]{1,80}?)(?P<et>(?: \*?et al\.?\*?)?)(?P<resto>, *(?:\[s\.d\.\]|\d{4}[a-z]?)[^()]*)\)")
# AUTOR (ANO...) — citação narrativa
NAR = re.compile(
    r"(?<![\wÀ-ÿ])(?P<aut>[A-ZÀ-ÜÇ]{2,}(?:[ -][A-ZÀ-ÜÇ]{2,})*)(?P<resto> *\((?:\[s\.d\.\]|\d{4}[a-z]?)[,)])")

def so_maiusculas(s):
    letras = [c for c in s if c.isalpha()]
    return letras and all(c.isupper() for c in letras)

def sub_cit(m):
    a=m.group("aut")
    if not so_maiusculas(a): return m.group(0)
    return "(" + cap_autores(a) + m.group("et") + m.group("resto") + ")"

def sub_nar(m):
    a=m.group("aut")
    if a.upper() in SIGLAS: return m.group(0)
    return cap_autores(a) + m.group("resto")

alvos = sys.argv[1:]
for path in alvos:
    s=open(path,encoding="utf-8").read(); o=s
    s=CIT.sub(sub_cit,s)
    s=NAR.sub(sub_nar,s)
    if s!=o:
        open(path,"w",encoding="utf-8").write(s)
        print("alterado:",path)
