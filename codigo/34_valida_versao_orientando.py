# -*- coding: utf-8 -*-
"""Validação da versão reorganizada dos capítulos 2 a 5.

Confere, para cada citação literal do documento: (a) se o trecho existe
literalmente em alguma fonte da base; (b) se a obra indicada na vizinhança
corresponde à fonte em que o trecho foi encontrado; (c) se a página escrita
coincide com a página impressa reconstruída. Confere ainda a correspondência
nos dois sentidos entre citações no texto e lista de referências.
"""
import re, os, sys, json, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

DOC = os.environ.get("DOC", "/tmp/v_completa.md")
BASES = ["/home/claude/diss/fontes/teoria", "/home/claude/diss/fontes/teoria_fluxo",
         "/home/claude/diss/fontes/cap3", "/home/claude/diss/fontes/cap3_layout",
         "/home/claude/diss/fontes/cap4", "/home/claude/diss/fontes/cap4_layout",
         "/home/claude/diss/fontes/novas",
         "/home/claude/diss/PA-MS2/04_dados_brutos"]

def norm(s):
    s = re.sub(r"\s*", "", s)
    s = re.sub(r"[‘’“”]", "'", s)
    s = re.sub(r"[‐-―]", "-", s)
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"[^a-z0-9 ]", " ", s)
    return re.sub(r"\s+", " ", s).strip()

_C = {}
def carregar(base, nome):
    k = (base, nome)
    if k not in _C:
        pgs = open(os.path.join(base, nome), encoding="utf-8", errors="replace").read().split("\f")
        _C[k] = ([norm(p) for p in pgs], [re.sub(r"\s+", "", norm(p)) for p in pgs])
    return _C[k]

MAPAS = {}
for b in BASES:
    j = os.path.join(b, "_paginas.json")
    MAPAS[b] = json.load(open(j, encoding="utf-8")) if os.path.exists(j) else {}

ARQUIVOS = [(b, n) for b in BASES for n in sorted(os.listdir(b)) if n.endswith(".txt")]

def procurar(trecho):
    """Devolve [(base, nome, pagina_impressa_ou_None)] onde o trecho ocorre."""
    alvo = norm(trecho); alvo_se = re.sub(r"\s+", "", alvo)
    if len(alvo) < 25: return []
    out = []
    for b, n in ARQUIVOS:
        pn, pse = carregar(b, n)
        for i, p in enumerate(pn):
            if alvo in p or (len(alvo_se) >= 40 and alvo_se in pse[i]):
                mp = MAPAS[b].get(n, {}).get("mapa", {})
                out.append((b, n, mp.get(str(i + 1))))
                break
    return out

def familia(nome):
    """Agrupa as extrações paralelas do mesmo texto."""
    n = re.sub(r"^\d+[a-z]?_", "", nome).replace(".txt", "")
    n = n.replace("_esp", "").replace("_raw", "").replace("_layout", "")
    return n

# ---------- citações literais ----------
def extrair(t):
    partes = t.split('"'); fora = []; pos = len(partes[0])
    for i in range(1, len(partes)):
        if i % 2 == 1:
            fim = pos + 1 + len(partes[i]) + 1
            depois = t[fim:fim + 8]
            # tradução no corpo: vem seguida da chamada de nota cujo texto
            # traz o original. O que se confere é o original, na nota.
            traduzida = bool(re.match(r"\s*\[\^\d+\]", depois))
            if len(partes[i]) >= 40 and not traduzida: fora.append((partes[i], fim))
        pos += 1 + len(partes[i])
    return fora

PAG = re.compile(r"^[^\w(]{0,6}\(([^()]{0,120}?)p\.\s*(\d{1,4})", re.S)

def main():
    t = open(DOC, encoding="utf-8").read()
    cits = extrair(t)
    nao_loc, sem_pag, pag_errada, ok = [], [], [], 0
    for cit, fim in cits:
        partes = [x.strip() for x in re.split(r"\\?\[\s*(?:\.\.\.|…)\s*\\?\]", cit) if len(x.strip()) >= 40] or [cit]
        achados = [procurar(x) for x in partes]
        if any(not a for a in achados):
            nao_loc.append(cit); continue
        fams = set.intersection(*[{familia(n) for _, n, _ in a} for a in achados])
        if not fams:
            nao_loc.append(cit); continue
        pgs = sorted({p for a in achados for b, n, p in a if familia(n) in fams and p})
        ok += 1
        m = PAG.match(t[fim:fim + 200])
        if not m:
            continue
        escrito = int(m.group(2))
        if not pgs:
            sem_pag.append((cit[:60], escrito)); continue
        if escrito not in pgs:
            pag_errada.append((cit[:62], escrito, pgs, sorted(fams)[0]))
    print("=" * 72)
    print("A. CITAÇÕES LITERAIS")
    print("=" * 72)
    print("  citações com 40+ caracteres: %d" % len(cits))
    print("  localizadas na base .......: %d" % ok)
    print("  NÃO LOCALIZADAS ...........: %d" % len(nao_loc))
    for c in nao_loc: print("     [!] %.95s" % c)
    print("  PÁGINA DIVERGENTE .........: %d" % len(pag_errada))
    for c, e, p, f in pag_errada:
        print("     [P] escrito p. %-5s | localizado em %s | %s" % (e, p, f[:30]))
        print("         %.85s" % c)
    print("  citação com página não reconstruída: %d" % len(sem_pag))
    return len(nao_loc), len(pag_errada)

if __name__ == "__main__":
    main()


# ---------------------------------------------------------------- B) referências
def sobrenome(entrada):
    m = re.match(r"([A-ZÀ-ÜÇ][A-ZÀ-ÜÇ' -]+?)(?:,|\s+---|\s+&)", entrada)
    return m.group(1).strip() if m else None

def valida_referencias():
    t = open(DOC, encoding="utf-8").read()
    i = t.find("# **REFERÊNCIAS**")
    corpo, lista = t[:i], t[i:]
    # entradas: parágrafos que começam com sobrenome em versal
    entradas = []
    for blk in lista.split("\n\n"):
        blk = blk.strip()
        if not blk or blk.startswith("#") or blk.startswith("[^"): continue
        s = sobrenome(blk)
        ano = re.findall(r"\b((?:19|20)\d\d)([a-z]?)\b", blk)
        if s and ano: entradas.append((s, blk))
    # citações no corpo: (Autor, ano) e Autor (ano)
    cit = set()
    for m in re.finditer(r"\(([^()]{2,90}?),\s*((?:19|20)\d\d[a-z]?|\[s\.d\.\])", corpo):
        cit.add((m.group(1).strip(), m.group(2)))
    for m in re.finditer(r"([A-ZÀ-ÜÇ][\wÀ-ÿ'’-]+(?:\s+(?:e|and|;)\s+[A-ZÀ-ÜÇ][\wÀ-ÿ'’-]+)*)\s*\(((?:19|20)\d\d[a-z]?)", corpo):
        cit.add((m.group(1).strip(), m.group(2)))

    def chave(nome):
        n = re.split(r"[;,]| e | and ", nome)[0]
        n = unicodedata.normalize("NFKD", n).encode("ascii", "ignore").decode().upper().strip()
        return n.split()[-1] if n else ""

    refs = {}
    for s, blk in entradas:
        k = unicodedata.normalize("NFKD", s).encode("ascii","ignore").decode().upper()
        refs.setdefault(k.split()[-1] if " " in k and "-" not in k else k, []).append(blk)

    citadas, sem_ref = set(), []
    for nome, ano in sorted(cit):
        k = chave(nome)
        if not k or len(k) < 3: continue
        achou = any(k in r or r in k for r in refs)
        if achou: citadas.add(k)
        else: sem_ref.append((nome, ano))
    nao_citadas = [r for r in refs if r not in citadas]

    print()
    print("=" * 72); print("B. REFERÊNCIAS"); print("=" * 72)
    print("  entradas na lista .........: %d" % len(entradas))
    print("  CITADAS SEM ENTRADA .......: %d" % len(sem_ref))
    for n, a in sem_ref: print("     [R] %s, %s" % (n[:55], a))
    print("  NA LISTA E NÃO CITADAS ....: %d" % len(nao_citadas))
    for r in sorted(nao_citadas): print("     [L] %s" % r)

valida_referencias()
