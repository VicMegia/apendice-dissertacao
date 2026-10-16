#!/usr/bin/env bash
# Reproducao completa do PA-MS2. Nao recebe argumentos.
# Rode de qualquer lugar:  bash ~/Documentos/PA-MS2_reproducao_v2/reproduzir.sh
set -u
cd "$(dirname "$(readlink -f "$0")")" || exit 1
echo "Pasta de trabalho: $(pwd)"
echo

PY=""
for c in python3 python py; do
  if command -v "$c" >/dev/null 2>&1; then PY="$c"; break; fi
done
if [ -z "$PY" ]; then
  echo "ERRO: nenhum interpretador Python encontrado."
  echo "No Ubuntu/Debian:  sudo apt install python3"
  exit 1
fi
echo "Python: $($PY --version 2>&1)  [$(command -v $PY)]"
echo

faltando=0
for v in 1 2 3 4; do
  f="04_dados_brutos/vol$v.txt"
  if [ -s "$f" ]; then
    echo "ok  $f  ($(wc -c < "$f") bytes)"
  else
    echo "FALTA $f"; faltando=1
  fi
done
echo
if [ "$faltando" -eq 1 ]; then
  echo "Os textos das Actas nao estao aqui. Converta os quatro PDFs antes:"
  echo "  $PY 06_codigo/01_ingestao_actas.py <pasta com os 4 PDFs>"
  echo "(exige pdftotext:  sudo apt install poppler-utils)"
  exit 1
fi
echo "Os textos ja estao convertidos. Nao e preciso pdftotext nem os PDFs."
echo

rodar () {
  echo "==================================================================="
  echo ">>> $2"
  echo "    ($PY 06_codigo/$1)"
  echo "==================================================================="
  "$PY" "06_codigo/$1"
  st=$?
  if [ $st -ne 0 ]; then
    echo
    echo "!!! ESTA ETAPA FALHOU (codigo $st). Copie a mensagem acima."
    return $st
  fi
  echo
}

rodar 31_caracteriza_corpus.py  "Etapa 1 de 3 - caracterizacao do corpus (Apendices A e B)"  || exit 1
rodar 35_registro_de_buscas.py  "Etapa 2 de 3 - as 44 buscas declaradas (Apendice C)"        || exit 1
rodar 03_css_li.py              "Etapa 3 de 3 - CSSM, Li e agregacoes (Apendice F)"          || exit 1

echo "==================================================================="
echo "Concluido. Confira contra os valores esperados:"
echo "  corpus ....... 3.639 paginas, 15.042 tomadas de palavra, 57 datas"
echo "  buscas ....... CONIVE = 0 ; 'regiones autonomas' = 0 ; fronteiras = 31"
echo "  Li principal . +1.2000  (demais: +0.5000 / +3.3333 / -1.1667)"
echo
echo "Saidas gravadas em:"
echo "  05_dados_processados/registro_de_buscas.json"
echo "  07_tabelas/li_por_dimensao.csv"
echo "  07_tabelas/li_agregacoes.csv"
echo
echo "Busca avulsa nas Actas:"
echo "  $PY 06_codigo/02_busca.py \"medicina tradicional\""
echo "==================================================================="
