# -*- coding: utf-8 -*-
"""PA/MS 2 — monta o Apêndice de codificação: todo o código utilizado na pesquisa.

Lê os arquivos de código diretamente de 06_codigo/ e da raiz do repositório e monta um
único documento em Word, com sumário paginado por iteração. Nenhum trecho de código é
transcrito à mão: o que aparece no apêndice é o conteúdo dos arquivos no momento da
geração.

Reprodução:  python3 06_codigo/41_apendice_codigo.py
"""
import os, re, subprocess, unicodedata

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REF = "/tmp/ref_codigo.docx"
SAIDA = os.path.join(BASE, "13_dissertacao_final", "Apendice_de_codificacao.docx")
QUEBRA = '\n~~~~~{=openxml}\n<w:p><w:r><w:br w:type="page"/></w:r></w:p>\n~~~~~\n\n'

# ---------------------------------------------------------------------------
# Estrutura do apêndice: partes, arquivos e a finalidade de cada um.
# ---------------------------------------------------------------------------
PARTES = [
 ("Parte I — Constituição e caracterização do corpus",
  "Os cinco programas desta parte transformam os quatro volumes das Actas em um corpus "
  "consultável e o descrevem. Nenhum deles interpreta o conteúdo: medem, contam e "
  "localizam.",
  [
   ("06_codigo/01_ingestao_actas.py",
    "Converte os quatro PDFs das Actas em texto por meio do pdftotext, preservando o "
    "caractere de separação de página, e confere o número impresso no rodapé de cada "
    "página contra a posição física do arquivo. A conferência é o que sustenta a "
    "distinção, mantida em todas as citações, entre página impressa nos volumes I e III "
    "e página do arquivo nos volumes II e IV."),
   ("06_codigo/31_caracteriza_corpus.py",
    "Mede o corpus: páginas, bytes, tomadas de palavra, datas e tipos de sessão, "
    "intervalos entre sessões consecutivas e páginas alcançadas pelo léxico indígena. "
    "Produz os números reportados nos Apêndices A e B, entre eles o intervalo de 28 dias "
    "sem sessão plenária registrada entre 9 de setembro e 7 de outubro de 1999."),
   ("06_codigo/35_registro_de_buscas.py",
    "Declara e executa as 44 buscas realizadas no corpus. Cada busca tem código, rótulo, "
    "expressão regular e finalidade explícita, e o resultado é gravado com as contagens "
    "por volume. É o que permite verificar tanto os achados positivos quanto os "
    "negativos, entre eles a ausência de ocorrências de CONIVE nas 3.639 páginas."),
   ("06_codigo/02_busca.py",
    "Busca por expressão regular nas Actas, com janela de contexto e indicação de "
    "volume e página. O texto é normalizado antes da busca — quebras de linha e espaços "
    "múltiplos são reduzidos a um espaço —, sem o que uma expressão de duas ou mais "
    "palavras falharia sempre que atravessasse uma quebra de linha, o que é frequente "
    "num documento diagramado em coluna estreita."),
   ("06_codigo/10_atores.py",
    "Tabula os atores identificados nos debates sobre a matéria indígena a partir das "
    "tomadas de palavra registradas nas Actas."),
  ]),

 ("Parte II — Codificação e cálculo",
  "Esta parte contém o único programa que calcula os resultados substantivos da "
  "dissertação. A fórmula não é alterada em nenhum ponto; o que o programa declara é o "
  "domínio sobre o qual ela é agregada.",
  [
   ("06_codigo/03_css_li.py",
    "Aplica a fórmula do modelo, Li = |x − y| − |x′ − y|, à codificação do módulo VIII "
    "do CSSM, subgrupo a subgrupo, e reporta as cinco agregações. Lê as pontuações de "
    "codificacao_cssm.json, que é a fonte única de verdade: nenhum escore é digitado no "
    "código. A dimensão em que y é silêncio documental fica fora da média principal, "
    "pela razão exposta no Apêndice E.3."),
  ]),

 ("Parte III — Verificação das citações",
  "Esta parte reúne a rotina de auditoria das citações literais. O procedimento tem três "
  "estágios, repetidos para cada capítulo: reconstruir a paginação impressa das obras a "
  "partir de duas extrações independentes do mesmo PDF; localizar cada citação literal "
  "do capítulo nessas extrações; e auditar o resultado, reportando as citações não "
  "localizadas e as divergências de atribuição e de página.\n\nOs programas desta parte "
  "não são executáveis fora do ambiente original da pesquisa, porque apontam para os "
  "PDFs da bibliografia secundária, que são obras sob direito autoral e não integram o "
  "material de replicação. Constam aqui como registro do procedimento.",
  [
   ("06_codigo/20_paginacao_teoria.py",
    "Reconstrói a paginação impressa das obras teóricas do Capítulo 2, aceitando um "
    "número de página apenas quando uma página vizinha carrega n±1 e interpolando "
    "lacunas somente quando o intervalo impresso iguala o físico."),
   ("06_codigo/20b_paginacao_fluxo.py",
    "Repete a reconstrução sobre a segunda extração das mesmas obras, obtida em modo de "
    "fluxo. Duas extrações independentes são necessárias porque a diagramação em colunas "
    "embaralha a ordem do texto em uma delas."),
   ("06_codigo/21_localiza_citacoes.py",
    "Localiza cada citação literal do Capítulo 2 nas duas extrações e devolve a página, "
    "preferindo a extração que fornece página impressa."),
   ("06_codigo/22_auditoria_cap2.py",
    "Audita o Capítulo 2: verifica se cada citação literal existe na obra a que é "
    "atribuída e reporta as não localizadas."),
   ("06_codigo/23_paginacao_cap3.py",
    "Reconstrói a paginação das obras do Capítulo 3."),
   ("06_codigo/23b_paginacao_cap3_layout.py",
    "Segunda extração das obras do Capítulo 3, preservando o leiaute."),
   ("06_codigo/24_localiza_citacoes_cap3.py",
    "Localizador de citações literais do Capítulo 3."),
   ("06_codigo/25_auditoria_cap3.py",
    "Auditoria do Capítulo 3."),
   ("06_codigo/26_paginacao_cap4.py",
    "Reconstrói a paginação das obras do Capítulo 4."),
   ("06_codigo/26b_paginacao_cap4_layout.py",
    "Segunda extração das obras do Capítulo 4, preservando o leiaute."),
   ("06_codigo/27_localiza_citacoes_cap4.py",
    "Localizador de citações literais do Capítulo 4."),
   ("06_codigo/28_auditoria_cap4.py",
    "Auditoria do Capítulo 4."),
   ("06_codigo/29_abnt_caixa_citacao.py",
    "Ajusta a caixa das citações conforme a NBR 10520:2023, que suprimiu a versalete nas "
    "chamadas em nota e no corpo do texto."),
   ("06_codigo/32_corrige_paginas.py",
    "Recalcula a página de cada citação literal e corrige o texto. Foi escrito depois de "
    "identificado um erro sistemático de uma unidade na reconstrução da paginação, "
    "descrito na nota metodológica ao fim deste apêndice."),
   ("06_codigo/33_paginacao_novas.py",
    "Reconstrói a paginação das obras incorporadas depois da primeira rodada de "
    "verificação."),
   ("06_codigo/34_valida_versao_orientando.py",
    "Auditoria integral da versão reorganizada: percorre todas as citações do documento, "
    "verifica a existência do trecho na obra atribuída e confere a página contra o "
    "rodapé impresso, nas duas formas de citação, parentética e narrativa."),
  ]),

 ("Parte IV — Montagem dos documentos",
  "",
  [
   ("06_codigo/30_monta_volume.py",
    "Monta o volume em Word a partir dos capítulos em markdown, com sumário paginado. A "
    "paginação do sumário é obtida por iteração: o documento é convertido, as páginas "
    "das seções são lidas do PDF resultante e o sumário é reescrito, até que os números "
    "deixem de mudar."),
  ]),

 ("Parte V — Replicação e publicação",
  "",
  [
   ("reproduzir.sh",
    "Ponto de entrada único do material de replicação. Resolve sozinho a própria pasta, "
    "detecta o interpretador de Python, confere a presença e o tamanho dos quatro "
    "arquivos de texto das Actas, executa em sequência a caracterização do corpus, as 44 "
    "buscas e o cálculo de Li, e interrompe na primeira etapa que falhar, informando "
    "qual foi."),
   ("06_codigo/40_pagina_web.py",
    "Gera a página web de replicação: um único arquivo HTML autossuficiente que roda no "
    "navegador sem instalação. O texto das Actas entra comprimido em gzip com marca "
    "temporal fixada em zero, o que torna a geração determinística e permite conferir a "
    "página publicada byte a byte contra a que este programa produz."),
   ("06_codigo/pagina_modelo.html",
    "Modelo da página web. Contém a apresentação e a lógica executada no navegador: a "
    "montagem das tabelas a partir dos arquivos de dados, o recálculo das cinco "
    "agregações de Li quando uma pontuação é alterada e a busca por expressão regular "
    "sobre as 3.639 páginas, que reproduz o procedimento de 02_busca.py. Nenhum número "
    "está escrito no modelo."),
   ("06_codigo/41_apendice_codigo.py",
    "Gera este apêndice. Lê os arquivos de código no momento da geração, de modo que o "
    "documento não pode divergir do código em vigor."),
  ]),
]

OBSOLETOS = os.path.join(BASE, "06_codigo", "_obsoletos")


def norm(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def corpo(sumario_linhas):
    p = []
    p.append('::: {custom-style="CapaTitulo"}\nAPÊNDICE DE CODIFICAÇÃO\n:::\n')
    p.append('::: {custom-style="Capa"}\nTodo o código utilizado na pesquisa\n:::\n')
    p.append('::: {custom-style="Capa"}\nOs mecanismos de influência lobista sobre a '
             'constitucionalização de direitos sociais no processo constituinte '
             'venezuelano de 1999 — o grupo de direitos dos povos indígenas\n:::\n')
    p.append('::: {custom-style="Capa"}\nVictor Gabriel da Silva Santos Megia\n:::\n')
    p.append('::: {custom-style="Capa"}\nOrientação: Prof. Dr. Lucas Nascimento Ferraz '
             'Costa\n:::\n')
    p.append('::: {custom-style="Capa"}\nUNESP — Araraquara\n:::\n')
    p.append(QUEBRA)

    p.append("# Nota preliminar\n")
    p.append(
        "Este apêndice reúne o código efetivamente utilizado na pesquisa, na íntegra e "
        "sem edição. Os trechos não foram transcritos: o documento é gerado por um "
        "programa que lê os arquivos de código no momento da geração, de modo que o "
        "apêndice não pode divergir do que foi executado.\n")
    p.append(
        "Os programas estão organizados por função, e não por ordem de numeração. Cada "
        "um é precedido de um parágrafo que declara o que faz e por que existe. A "
        "numeração dos arquivos preserva a ordem cronológica em que foram escritos, o "
        "que explica que a sequência não coincida com a das partes deste apêndice.\n")
    p.append(
        "Todos os programas em Python usam apenas a biblioteca padrão da linguagem. Não "
        "há dependência de pacotes externos, e portanto não há versão de biblioteca que "
        "possa alterar um resultado. As pontuações do módulo VIII do CSSM não estão "
        "escritas em nenhum programa: residem em codificacao_cssm.json, com o "
        "dispositivo e a justificativa de cada uma, e são lidas de lá.\n")
    p.append(
        "As linhas de código que excedem a largura útil da página aparecem quebradas "
        "pela formatação do documento. A versão canônica é sempre o arquivo, não a "
        "reprodução impressa.\n")
    p.append(QUEBRA)

    p.append("# Sumário\n")
    p.extend(sumario_linhas)
    p.append(QUEBRA)

    for titulo, intro, arquivos in PARTES:
        p.append("# " + titulo + "\n")
        if intro:
            p.append(intro + "\n")
        for caminho, finalidade in arquivos:
            p.append("## " + os.path.basename(caminho) + "\n")
            p.append(finalidade + "\n")
            codigo = open(os.path.join(BASE, caminho), encoding="utf-8").read().rstrip("\n")
            p.append("~~~~~\n" + codigo + "\n~~~~~\n")
        p.append(QUEBRA)

    p.append("# Programas retirados de uso\n")
    p.append(
        "Os arquivos abaixo pertencem a versões anteriores da pesquisa e produziriam "
        "números que contradizem os resultados em vigor. Não foram utilizados na versão "
        "atual e por isso não são reproduzidos aqui; permanecem no repositório, em "
        "06_codigo/_obsoletos/, apenas como registro. O motivo de cada um é o "
        "seguinte.\n")
    leia = open(os.path.join(OBSOLETOS, "LEIA-ME.txt"), encoding="utf-8").read().rstrip()
    p.append("~~~~~\n" + leia + "\n~~~~~\n")
    p.append(QUEBRA)

    p.append("# Nota metodológica sobre a verificação de páginas\n")
    p.append(
        "A rotina da Parte III passou por uma correção que merece registro, porque diz "
        "respeito à confiabilidade das páginas citadas. A reconstrução da paginação "
        "impressa associava cada página aceita ao seu índice contado a partir de zero, "
        "enquanto o localizador e a auditoria liam esse mesmo mapa contando a partir de "
        "um. O resultado era um deslocamento sistemático de uma unidade, que atingiu 116 "
        "citações e permaneceu invisível porque as auditorias verificavam o texto citado "
        "e a obra a que era atribuído, nunca a página contra o rodapé impresso. A "
        "conferência da paginação passou a ser uma etapa separada, e as duas formas de "
        "citação, a parentética e a narrativa, passaram a ser verificadas em "
        "separado.\n")
    p.append(
        "O episódio deixou uma regra de trabalho: uma auditoria que não erra nunca é "
        "prova de que não há erro, apenas de que o erro não está no que ela olha.\n")
    return "\n".join(p)


def build(md, saida):
    open("/tmp/apendice_codigo.md", "w", encoding="utf-8").write(md)
    subprocess.run(["pandoc", "/tmp/apendice_codigo.md", "-o", saida,
                    "--reference-doc=" + REF,
                    "--from=markdown+raw_attribute+fenced_divs"], check=True)
    subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir",
                    os.path.dirname(saida), saida], check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    pdf = saida[:-5] + ".pdf"
    return subprocess.run(["pdftotext", pdf, "-"], capture_output=True,
                          text=True).stdout.split("\f")


def paginas_das_secoes(paginas):
    """Devolve {titulo normalizado: página impressa} varrendo o PDF após o sumário."""
    # O corpo começa depois da última página do sumário. Procurar o início do corpo pelo
    # título da primeira parte não serve: esse mesmo título consta do sumário.
    inicio, ultima_do_sumario = 0, None
    for i, pg in enumerate(paginas):
        if "SUMÁRIO" in pg or "Sumário" in pg:
            ultima_do_sumario = i
            break
    if ultima_do_sumario is not None:
        fim_sumario = norm("Nota metodológica sobre a verificação de páginas")
        for i in range(ultima_do_sumario, min(ultima_do_sumario + 8, len(paginas))):
            if fim_sumario in norm(paginas[i]):
                ultima_do_sumario = i
        inicio = ultima_do_sumario + 1
    # Cuidado necessário: o código de 41_apendice_codigo.py, que também é reproduzido no
    # apêndice, contém os títulos das seções como texto. Procurar o título em minúsculas
    # encontraria essa ocorrência, e não o título. Os títulos de primeiro nível são
    # renderizados em caixa alta pelo estilo Heading1, e é por essa forma que se procura.
    achados = {}
    alvos = []
    for titulo, _, arquivos in PARTES:
        alvos.append((titulo, 1))
        for caminho, _ in arquivos:
            alvos.append((os.path.basename(caminho), 2))
    alvos.append(("Programas retirados de uso", 1))
    alvos.append(("Nota metodológica sobre a verificação de páginas", 1))
    for alvo, nivel in alvos:
        agulha = alvo.upper() if nivel == 1 else alvo
        for i in range(inicio, len(paginas)):
            pg = paginas[i].replace("\n", " ")
            pg = re.sub(r"\s+", " ", pg)
            if agulha in pg:
                achados[alvo] = i + 1
                break
    return achados


def sumario(paginas_por_titulo):
    linhas = []
    for titulo, _, arquivos in PARTES:
        pg = paginas_por_titulo.get(titulo, "")
        linhas.append("**%s** %s\n" % (titulo, ("— p. %s" % pg) if pg else ""))
        for caminho, _ in arquivos:
            nome = os.path.basename(caminho)
            pg = paginas_por_titulo.get(nome, "")
            linhas.append("&nbsp;&nbsp;&nbsp;&nbsp;%s %s\n" % (nome, ("— p. %s" % pg) if pg else ""))
    for extra in ["Programas retirados de uso", "Nota metodológica sobre a verificação de páginas"]:
        pg = paginas_por_titulo.get(extra, "")
        linhas.append("**%s** %s\n" % (extra, ("— p. %s" % pg) if pg else ""))
    return linhas


def main():
    os.makedirs(os.path.dirname(SAIDA), exist_ok=True)
    linhas = sumario({})
    anterior = None
    for tentativa in range(4):
        paginas = build(corpo(linhas), SAIDA)
        mapa = paginas_das_secoes(paginas)
        if mapa == anterior:
            print("paginação estável na tentativa %d" % (tentativa + 1))
            break
        anterior = mapa
        linhas = sumario(mapa)
    else:
        print("paginação não estabilizou em 4 tentativas; última usada")
    build(corpo(linhas), SAIDA)
    print(SAIDA)


if __name__ == "__main__":
    main()
