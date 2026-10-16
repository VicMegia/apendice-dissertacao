# -*- coding: utf-8 -*-
"""PA/MS 2 — banco de atores: identifica os constituintes que intervieram nas
sessões com conteúdo indígena e conta suas intervenções por volume.
Critério: página que contém pelo menos um dos termos do léxico indígena; dentro
dela, contam-se as marcas de tomada de palavra no formato do diário de debates.
"""
import os, re, csv, unicodedata
BASE=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LEXICO=re.compile(r"ind[ií]gena|pueblos ind|h[áa]bitat|etnia|abor[ií]gen|lenguas ind", re.I)
FALA=re.compile(r"CONSTITUYENTE\s+([A-ZÁÉÍÓÚÑÜ][A-ZÁÉÍÓÚÑÜ'\- ]{2,40})\s*\(([^)]{2,40})\)")
VOLS=["vol1","vol2","vol3","vol4"]

def norm(s):
    return re.sub(r"\s+"," ",s).strip().title()

def coletar():
    contagem={}
    for v in VOLS:
        caminho=os.path.join(BASE,"04_dados_brutos",v+".txt")
        if not os.path.exists(caminho): continue
        for i,p in enumerate(open(caminho,encoding="utf-8",errors="replace").read().split("\f")):
            if not LEXICO.search(p): continue
            for m in FALA.finditer(p):
                sob, nome = norm(m.group(1)), norm(m.group(2))
                chave=(nome+" "+sob).strip()
                d=contagem.setdefault(chave, {"vol1":0,"vol2":0,"vol3":0,"vol4":0,"paginas":set()})
                d[v]+=1; d["paginas"].add("%s:%d"%(v,i+1))
    return contagem

if __name__=="__main__":
    c=coletar()
    linhas=[]
    for nome,d in c.items():
        tot=sum(d[v] for v in VOLS)
        linhas.append([nome, tot]+[d[v] for v in VOLS])
    linhas.sort(key=lambda r: -r[1])
    saida=os.path.join(BASE,"05_dados_processados","atores_debates_indigenas.csv")
    with open(saida,"w",newline="",encoding="utf-8") as f:
        w=csv.writer(f); w.writerow(["constituinte","total","vol_I","vol_II","vol_III","vol_IV"]); w.writerows(linhas)
    print("atores identificados:", len(linhas), "->", saida)
    for r in linhas[:30]: print("  %-34s %3d  (I %2d | II %2d | III %2d | IV %2d)" % (r[0],r[1],r[2],r[3],r[4],r[5]))
