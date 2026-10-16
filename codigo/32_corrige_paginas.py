# -*- coding: utf-8 -*-
"""Recalcula a página impressa de cada citação literal e corrige o texto.

O mapa de paginação era construído com a chave em base 0 e consumido em base 1,
o que deslocava TODA página citada em +1. Corrigido o mapa, este script refaz a
localização de cada citação, compara com o número escrito no capítulo e reporta
(ou corrige, com --aplicar) as divergências.
"""
import re, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from importlib import import_module

CAPS = {
 "2": ("22_auditoria_cap2", "10_capitulos/02_teoria.md"),
 "3": ("25_auditoria_cap3", "10_capitulos/03_contexto.md"),
 "4": ("28_auditoria_cap4", "10_capitulos/04_desenho.md"),
}
# citação logo após a aspa de fechamento: (Autor, ano, p. N) ou (ano, p. N)
POS = re.compile(r"^[^\w(]{0,4}\(([^()]{0,90}?)p\.\s*([0-9]{1,4})((?:-[0-9]{1,4})?)([^()]{0,40}?)\)")

def main(cap, aplicar):
    mod = import_module(CAPS[cap][0])
    caminho = CAPS[cap][1]
    t = open(caminho, encoding="utf-8").read()
    citacoes = mod.extrair(t)
    ajustes = []
    for cit, fim in citacoes:
        partes = [x.strip() for x in cit.split("[...]") if len(x.strip()) >= 40] or [cit]
        conj = [mod.procurar_em_todas(x) for x in partes]
        if any(not a for a in conj): continue
        arqs = set.intersection(*[{a for a, _ in ac} for ac in conj])
        if not arqs: continue
        pgs = sorted({p for ac in conj for a, p in ac if a in arqs and p})
        if not pgs: continue
        m = POS.match(t[fim:fim + 140])
        if not m: continue
        escrito = int(m.group(2))
        correta = pgs[0] if len(pgs) == 1 else None
        if correta is None:
            # citação que atravessa páginas: usa a menor localizada
            correta = min(pgs)
        if escrito != correta:
            ini_abs = fim + m.start(2)
            ajustes.append((ini_abs, len(m.group(2)), escrito, correta, cit[:70], sorted(arqs)))
    print("capítulo %s — citações conferidas: %d | páginas a corrigir: %d"
          % (cap, len(citacoes), len(ajustes)))
    for _, _, e, c, trecho, arq in ajustes[:80]:
        print("   p. %-5s -> p. %-5s  %s  [%s]" % (e, c, trecho[:58], arq[0][:34]))
    if aplicar and ajustes:
        for ini, tam, e, c, _, _ in sorted(ajustes, reverse=True):
            t = t[:ini] + str(c) + t[ini + tam:]
        open(caminho, "w", encoding="utf-8").write(t)
        print("   >> aplicadas %d correções em %s" % (len(ajustes), caminho))
    return len(ajustes)

if __name__ == "__main__":
    caps = [a for a in sys.argv[1:] if a in CAPS] or list(CAPS)
    ap = "--aplicar" in sys.argv
    for c in caps: main(c, ap)
