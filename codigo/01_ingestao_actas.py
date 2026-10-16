# -*- coding: utf-8 -*-
"""PA/MS 2 — ingestão dos quatro volumes das Actas.
Converte os PDFs em texto preservando a quebra de página (\f) e verifica que a
página física corresponde ao número impresso no rodapé, condição para que as
citações do texto usem a paginação original.
"""
import os, re, subprocess, sys
BASE=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEST=os.path.join(BASE,"04_dados_brutos")
MAPA={"vol1":"ANC.-Actas.-Vol-I.-agosto.-sept.-1999.pdf",
      "vol2":"ANC.-Actas-Vol-II.-sept.-octubre-1999.pdf",
      "vol3":"ANC.-Actas.-Vol-III.-Oct.-Nov-1999.pdf",
      "vol4":"ANC.-Actas-Vol-IV.-Nov.-Dic-1999-enero-2000.pdf"}

def ingerir(origem):
    for vol, arq in MAPA.items():
        src=os.path.join(origem,arq); dst=os.path.join(DEST,vol+".txt")
        if not os.path.exists(src):
            print("ausente:", src); continue
        subprocess.run(["pdftotext","-layout",src,dst],check=True)
        print(vol, "->", dst)

def auditar():
    """confere se o último número do rodapé de cada página coincide com sua posição"""
    for vol in MAPA:
        caminho=os.path.join(DEST,vol+".txt")
        if not os.path.exists(caminho): continue
        pgs=open(caminho,encoding="utf-8",errors="replace").read().split("\f")
        ok=div=0
        for i,p in enumerate(pgs):
            linhas=[l for l in p.strip().split("\n") if l.strip()]
            if not linhas: continue
            m=re.search(r"(\d{1,4})\s*$", linhas[-1])
            if m:
                if int(m.group(1))==i+1: ok+=1
                else: div+=1
        print("%s: %d páginas; rodapé coincide em %d; diverge em %d" % (vol, len(pgs), ok, div))

if __name__=="__main__":
    if len(sys.argv)>1: ingerir(sys.argv[1])
    auditar()
