# -*- coding: utf-8 -*-
"""Monta o volume com sumário estático e paginação correta, por iteração."""
import re, subprocess, unicodedata, os

REF="/tmp/ref_abnt.docx"
OUT_DOCX="/home/claude/diss/PA-MS2/13_dissertacao_final/Capitulos_2_3_4.docx"
OUT_PDF ="/home/claude/diss/PA-MS2/13_dissertacao_final/Capitulos_2_3_4.pdf"
CH=["10_capitulos/02_teoria.md","10_capitulos/03_contexto.md","10_capitulos/04_desenho.md"]

QUEBRA = "\n```{=openxml}\n<w:p><w:r><w:br w:type=\"page\"/></w:r></w:p>\n```\n\n"

def norm(s):
    s=unicodedata.normalize("NFKD",s).encode("ascii","ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+"," ",s).strip()

front=open("/tmp/juntos_front.md",encoding="utf-8").read().replace("\\newpage",QUEBRA)
body="".join(open(f,encoding="utf-8").read().rstrip()+"\n"+QUEBRA for f in CH)
refs=open("/tmp/refs_23_4.md",encoding="utf-8").read()

itens=[]
for ln in (body+"\n"+refs).split("\n"):
    m=re.match(r"^(#{1,2}) +(.+?)\s*$", ln)
    if m: itens.append((len(m.group(1)), m.group(2).strip()))

def build(md):
    open("/tmp/juntos.md","w",encoding="utf-8").write(md)
    subprocess.run(["pandoc","/tmp/juntos.md","-o",OUT_DOCX,"--reference-doc="+REF,
                    "--from=markdown+footnotes+pipe_tables+raw_attribute"],check=True)
    subprocess.run(["soffice","--headless","--convert-to","pdf","--outdir",
                    os.path.dirname(OUT_PDF),OUT_DOCX],
                   check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    return subprocess.run(["pdftotext",OUT_PDF,"-"],capture_output=True,text=True).stdout.split("\f")

def primeira_pagina_de_corpo(raw):
    """Devolve o índice (1-based) da primeira página posterior ao sumário."""
    ini=None
    for i,p in enumerate(raw,1):
        if "SUMÁRIO" in p: ini=i; break
    if ini is None: return 1
    j=ini
    while j<len(raw) and len(re.findall(r"\.{3,}\s*\d+\s*$", raw[j-1], re.M))>=3:
        j+=1
    return j+1 if j==ini else j

def paginas(raw):
    """Casa o título com o INÍCIO de uma linha da página, permitindo que ele siga
    por linhas seguintes (títulos longos quebram na renderização). Casar com
    qualquer trecho da página faria 'Referências' cair na primeira ocorrência
    da palavra no corpo do texto."""
    ini=primeira_pagina_de_corpo(raw)
    paginas_lin=[[norm(l) for l in p.split("\n") if l.strip()] for p in raw]
    res={}
    for nv,t in itens:
        alvo=norm(t); res[t]=None
        for i in range(ini, len(paginas_lin)+1):
            lin=paginas_lin[i-1]
            casou=False
            for j in range(len(lin)):
                acc=""
                for k in range(j, min(j+4, len(lin))):
                    acc=(acc+" "+lin[k]).strip()
                    if acc.startswith(alvo): casou=True; break
                    if not alvo.startswith(acc): break
                if casou: break
            if casou: res[t]=i; break
    return res

def toc(mapa):
    L=["# SUMÁRIO","","| | |","|---|---:|"]
    for nv,t in itens:
        pg=mapa.get(t) or ""
        if nv==1: L.append("| **%s** | **%s** |" % (t.upper().replace("|","/"), pg))
        else:     L.append("| %s | %s |" % (t.replace("|","/"), pg))
    return "\n".join(L)+"\n"+QUEBRA

mapa={t:None for _,t in itens}
raw=None
for it in range(5):
    raw=build(front+toc(mapa)+body+refs)
    novo=paginas(raw)
    if novo==mapa: print("convergiu na iteração",it); break
    mapa=novo
faltam=[t for t,p in mapa.items() if p is None]
print("entradas:",len(itens),"| sem página:",len(faltam),"| páginas:",len(raw))
for t in faltam: print("   [!]",t)
