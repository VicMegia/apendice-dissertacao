# Apêndice — Repositório da pesquisa

Material de apoio da dissertação de mestrado de **Victor Gabriel da Silva Santos Megia**:
*Lobby Indígena e Constitucionalização de Direitos na Assembleia Nacional Constituinte Venezuelana de 1999*
(Mestrado em Ciências Sociais, FCLAr/UNESP, Araraquara, 2026; orientador: Prof. Dr. Lucas Nascimento Ferraz Costa).

- `index.html`: página web com a descrição e o código dos programas, os dados, os anexos e as fontes.
- `codigo/`: os programas em arquivos separados.
- `05_dados_processados/` e `07_tabelas/`: codificação do CSSM, registro das buscas e resultados.
- `anexos/`: seleção de páginas das fontes primárias (seis PDFs).
- `anexos/actas_completas/`: os quatro volumes das Actas da Assembleia, na íntegra.

Todos os programas em Python usam apenas a biblioteca padrão.

## Dados

- [`05_dados_processados/codificacao_cssm.csv`](05_dados_processados/codificacao_cssm.csv): Codificação do CSSM: códigos e pontuações dos cinco documentos (Quadro 7 da dissertação).
- [`05_dados_processados/codificacao_cssm.json`](05_dados_processados/codificacao_cssm.json): A mesma codificação, no formato lido pelos programas.
- [`05_dados_processados/registro_de_buscas.json`](05_dados_processados/registro_de_buscas.json): Registro das 44 buscas realizadas nas Actas.
- [`07_tabelas/tabela1_li_por_dimensao.csv`](07_tabelas/tabela1_li_por_dimensao.csv): Resultados da Tabela 1.
- [`07_tabelas/tabela2_li_por_etapa.csv`](07_tabelas/tabela2_li_por_etapa.csv): Resultados da Tabela 2.

O programa codigo/42_li_etapas.py reproduz as Tabelas 1 e 2 a partir da codificação. O programa codigo/03_css_li.py, anterior, compara apenas a proposta presidencial e o texto sancionado e apresenta como principal a média de cinco dimensões; na dissertação, a estimativa principal utiliza as seis.

## Anexos

Seleção de páginas das fontes primárias citadas na dissertação, em espanhol e sem alteração do conteúdo. Cada PDF das Actas reúne as páginas de um volume e traz marcadores com o número da página citada. Nos volumes II e IV, sem numeração impressa, o número é o da página do arquivo digital.

| Arquivo | Conteúdo | Fonte | Na dissertação |
|---|---|---|---|
| [`01_informe_comissao_tematica_bello_2005_p432-439.pdf`](anexos/01_informe_comissao_tematica_bello_2005_p432-439.pdf) | **Informe da Comissão dos Direitos dos Povos Indígenas**<br>p. 432-439: informe da comissão, na íntegra | Bello (2005), p. 432-439 | Anexo A |
| [`02_actas_vol1_proposta_presidencial_e_comissao.pdf`](anexos/02_actas_vol1_proposta_presidencial_e_comissao.pdf) | **Proposta presidencial e criação da comissão**<br>p. 9: ordem do dia<br>p. 25: apresentação da proposta presidencial<br>p. 48: registro do recebimento da proposta<br>p. 258: proposta de Nohelí Pocaterra<br>p. 263-265: apoio à criação da comissão<br>p. 275: votação | ANC (1999a), v. I | — |
| [`03_actas_vol2_informe_e_linguas.pdf`](anexos/03_actas_vol2_informe_e_linguas.pdf) | **Apresentação do informe e línguas indígenas**<br>p. 87-92: exposição de Pocaterra em 18 de outubro<br>p. 228-242: debate e votação do uso oficial das línguas | ANC (1999b), v. II | Anexo B (p. 241-242) |
| [`04_actas_vol3_negociacoes_e_votacoes.pdf`](anexos/04_actas_vol3_negociacoes_e_votacoes.pdf) | **Negociações e votações em plenário**<br>p. 60-74: território, soberania e pedido de adiamento<br>p. 284-286: relato de Istúriz sobre a comissão mista<br>p. 289-291: redação sobre o hábitat indígena<br>p. 298-299: intervenção de Pocaterra em 3 de novembro<br>p. 468-469: acordo sobre hábitat e justiça indígena<br>p. 476-477: intervenção de José Luis González<br>p. 791-792 e 796-797: hábitat nas fronteiras, emenda e votação<br>p. 872-874: segunda discussão sobre as línguas<br>p. 987-989: saúde e medicina tradicional | ANC (1999c), v. III | Anexo C (p. 284-286) e Anexo D (p. 796-797) |
| [`05_actas_vol4_regras_eleitorais.pdf`](anexos/05_actas_vol4_regras_eleitorais.pdf) | **Representação política e regras eleitorais**<br>p. 70-75: regras de representação e exigência linguística | ANC (1999d), v. IV | Anexo E (p. 70-71) |
| [`06_conive_1999_congresso_extraordinario_convocacao.pdf`](anexos/06_conive_1999_congresso_extraordinario_convocacao.pdf) | **Convocação do Congresso Extraordinário dos Povos Indígenas**<br>documento completo, com os sete pontos propostos (pauta de março, y) | CONIVE (1999) | — |

O relato de Bello (2005, p. 62-64) sobre a proposta indígena de setembro não foi reproduzido aqui; pode ser lido na edição que a IWGIA mantém em acesso público: [Bello (2005)](https://www.iwgia.org/en/documents-and-publications/documents/74-iwgia-derechos-de-los-pueblos-indigenas-en-el-nuevo-ordenamiento-juridico-venezolano-2005-es/file.html).

**Fontes**

- ANC — ASAMBLEA NACIONAL CONSTITUYENTE. Gaceta Constituyente (Diario de Debates). Caracas: Imprenta del Congreso de la República, 1999a-1999d. 4 v.
- CONIVE — CONSEJO NACIONAL INDIO DE VENEZUELA et al. Congreso Extraordinario de los Pueblos Indígenas de Venezuela: hacia la Asamblea Nacional Constituyente. Ciudad Bolívar, 1999. Documento de convocação. Cópia da página abyayala.nativeweb.org/venezuela/conive1.html, salva em 3 dez. 2025.
- BELLO, Luis Jesús. Derechos de los pueblos indígenas en el nuevo ordenamiento jurídico venezolano. Copenhague: IWGIA, 2005.

## Actas completas

Os quatro volumes do diário de debates da Assembleia, na íntegra: 3.635 páginas. Os volumes I, II e III estão divididos em duas partes. O nome de cada arquivo indica as páginas que ele contém, com a numeração utilizada nas citações da dissertação. No navegador, a contagem da segunda parte recomeça em 1: para obter a página citada, some 486 (volume I), 496 (volume II) ou 529 (volume III).

| Volume | Sessões | Páginas | Arquivos |
|---|---|---|---|
| Volume I | sessões 1 a 19, de 3 de agosto a 9 de setembro de 1999 | 971 | [p. 1-486](anexos/actas_completas/actas_vol1_p0001-0486.pdf) e [p. 487-971](anexos/actas_completas/actas_vol1_p0487-0971.pdf) |
| Volume II | sessões 20 a 31, de 7 a 30 de outubro de 1999 | 992 | [p. 1-496](anexos/actas_completas/actas_vol2_p0001-0496.pdf) e [p. 497-992](anexos/actas_completas/actas_vol2_p0497-0992.pdf) |
| Volume III | sessões 32 a 43, de 31 de outubro a 13 de novembro de 1999 | 1.058 | [p. 1-529](anexos/actas_completas/actas_vol3_p0001-0529.pdf) e [p. 530-1058](anexos/actas_completas/actas_vol3_p0530-1058.pdf) |
| Volume IV | sessões 44 a 62, de 14 de novembro de 1999 a 30 de janeiro de 2000 | 614 | [p. 1-614](anexos/actas_completas/actas_vol4_p0001-0614.pdf) |

## Demais fontes primárias

- [CONIVE. Congreso Extraordinario de los Pueblos Indígenas de Venezuela: hacia la Asamblea Nacional Constituyente (1999)](http://abyayala.nativeweb.org/venezuela/conive1.html). Documento de convocação do Congresso de março; é a pauta indígena (y) da codificação. Reproduzido na pasta `anexos/`.
- [Consejo Nacional Indígena de Venezuela. Comunicado de 19 de julho de 1999](https://es.amazonwatch.org/news/1999/0719-indigenous-leaders-elect-three-representatives-to-historical-process). Eleição dos três representantes indígenas e compromisso com o plano aprovado em março.
- [Bello (2005), livro completo](https://watanibasocioambiental.org/wp-content/uploads/2022/01/IWGIA-Derechos-de-los-Pueblos-Indigenas-en-el-nuevo-ordenamiento-juridico-venezolano-2005-ES-1.pdf). Resume as conclusões do Congresso de março (p. 52-56), relata a proposta indígena de setembro (p. 62-64) e reproduz o informe da comissão (p. 432-439).
- [Chávez Frías. Ideas fundamentales para la Constitución Bolivariana de la V República (1999)](https://urru.org/videosbolibananos/VB_1999/19990805_Propuesta_Constitucion_Chavez.pdf). Proposta presidencial de 5 de agosto (T0).
- [Costa (2026). Codebook do CSSM](https://datacons.com.br/). Métricas e códigos utilizados na codificação.
