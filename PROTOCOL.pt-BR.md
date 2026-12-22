# Raízes de trigo CD104 aos 21 dias

[Classificação funcional e resultados exploratórios](resultados/funcional/LEITURA.md) · [Conferência externa](resultados/validacao/LEIA-ME.md)

Para atualizar as associações a partir das fontes preservadas, execute `scripts/funcional/classificar.py`, `scripts/funcional/contrastes.py` e `scripts/funcional/robustez.py` com Python 3, nessa ordem. As consultas públicas estão em `scripts/funcional/fontes.py go kegg`. Cada versão tem metadados e hash na pasta `bancos/funcional`. As quatro novas abas do Excel e a página leem esses resultados. Os textos interpretativos e as cenas descrevem especificamente os dados desta versão e devem ser reavaliados se a amostra ou o banco mudar.

Abra [CD104.html](docs/index.html) no navegador para explorar os três tratamentos. Em **Baixar dados**, a planilha inclui os grupos sem peptídeo exclusivo. A [nota sobre as tabelas](resultados/apresentacao/LEIA-ME.md) descreve os filtros, os dois bancos e como repetir a análise por proteína.

A página aceita um peptídeo exclusivo por acesso. O relatório biológico abaixo usa também conjuntos de proteínas que compartilham sequências. Os totais dos dois recortes têm unidades diferentes.

A [leitura biológica dos resultados](resultados/interpretacao.md) resume a resposta da raiz à retirada de nitrogênio e à inoculação. O [inventário](inventario_RAW.tsv) identifica cada uma das 18 medições. Todas as pastas citadas aqui estão dentro do projeto `mae`.

## O que as três condições permitem perguntar

- **B · CN_B** é o controle com nitrogênio em meio MS, sem sacarose. Amostras B1, B3 e B4.
- **A · SN_A** é o grupo em meio sem nitrogênio e sem sacarose, sem inoculação. Amostras A1, A3 e A4.
- **C · SNI_C** é o grupo em meio sem nitrogênio e sem sacarose, inoculado com *Herbaspirillum seropedicae* SmR1. Amostras C1, C2 e C4.

São raízes de *Triticum aestivum* cv. CD104. Cada condição tem três réplicas biológicas independentes e duas injeções por réplica. Os sufixos técnicos originais são 3 e 4, exceto B3 com 3 e 5 e C2 com 5 e 6. Não há pareamento entre condições.

**A contra B** estima a resposta à retirada de nitrogênio. **C contra A** compara raízes com e sem inoculação no meio sem nitrogênio. **C contra B** compara o perfil inoculado com o controle nutrido. Neste último contraste mudam dois fatores. Falta a condição inoculada com nitrogênio para separar uma interação entre os dois fatores.

## Como reproduzir a análise

Execute a partir da pasta do projeto no Mac com Apple Silicon. Para a cópia pública, siga o [guia de reprodução](REPRODUCIBILITY.md). Restaure os arquivos e reconstrua o contêiner ZIP com o utilitário fornecido antes de repetir o processamento. O comando completo lê os RAW extraídos e as fontes congeladas, sem baixar novas versões. Reexecutá-lo substitui os resultados calculados nos mesmos diretórios.

```sh
python3 -B scripts/pipeline.py
```

Para recalcular somente a análise a partir das buscas existentes, inclusive os controles de qualidade, os perfis de nitrogênio e a análise de sensibilidade, use

```sh
python3 -B scripts/pipeline.py --apenas-estatistica
```

Adicione `--modo revisado` ou `--modo ampliado` para escolher uma das buscas. Os pilotos na primeira injeção B1_3 são independentes e podem ser refeitos pelos comandos abaixo. O segundo comando executa o par com parâmetros iguais e bancos diferentes.

```sh
python3 -B scripts/buscar.py --piloto
python3 -B scripts/contraprova.py --piloto
python3 -B scripts/evidencias.py piloto piloto_restrito piloto_ampliado
```

### 1. Identificar as amostras e conferir os dados brutos

`scripts/conferir_raw.py` confere as condições, os nove identificadores, os sufixos, a assinatura Finnigan, os tamanhos, os CRC do ZIP, os SHA-256 e o bloco do método. Os 18 arquivos são distintos. O [método dos RAW](metodos_RAW.tsv) foi o mesmo para todos. O LTQ Orbitrap XL registrou os precursores em alta resolução, em modo perfil de 300 a 1.800 m/z. Os dez precursores mais intensos por ciclo eram elegíveis para fragmentação por CID, com energia normalizada 35 e isolamento de 2 m/z. O ion trap mediu os fragmentos em modo centroide.

`scripts/converter.py` gera os mzML com detecção de picos pelo leitor da Thermo e confere estrutura e totais de espectros. Os arquivos válidos são reaproveitados. Um único aviso ocorreu em B3_5, espectro 18953 sem dados de m/z. O arquivo permaneceu na análise. O total de MS2 do denominador é o informado pelo instrumento. A busca considera erros isotópicos do precursor de 0, +1 e +2. A desconvolução de fragmentos de alta resolução foi desativada porque estes fragmentos foram medidos no ion trap. Determinar os picos do MS1 e considerar os isótopos do precursor são operações distintas.

### 2. Reconstruir o banco e conferir a espécie

`bancos/scripts/gerar.py` usa o UniProt 2026_04 de 4 de novembro de 2026. A [consulta vegetal](https://www.uniprot.org/uniprotkb?query=taxonomy_id%3A147389%20AND%20reviewed%3Atrue) inclui a tribo Triticeae inteira e só entradas revisadas. O banco perdido foi reconstruído conforme a descrição, sem possibilidade de garantir identidade com a cópia histórica.

- [banco_final.fasta](bancos/banco_final.fasta) tem 795 sequências de 869 entradas originais, com 74 cópias idênticas removidas. A comparação exigiu identidade integral de aminoácidos. Há 51 grupos com redundância, dos quais 49 incluem mais de um táxon. Havendo empate, o cabeçalho de trigo recebe prioridade. Sequências distintas, inclusive fragmentos, foram mantidas. A [auditoria de acessos](bancos/auditoria/correspondencias.tsv) permite rastrear as origens.
- [SmR1.fasta](bancos/SmR1.fasta) contém as 4.732 sequências da [estirpe SmR1](https://www.uniprot.org/proteomes/UP000000329). Elas coincidem com um subconjunto exato do arquivo local. Ficaram fora 55 registros. Somente duas proteínas da estirpe eram revisadas nessa versão. Restringir também a bactéria excluiria NifH, NifD e NifK. Para conservar esses alvos, a busca empregou SmR1 completa. A [versão estritamente revisada nos dois organismos](bancos/banco_final_SmR1_so_revisadas.fasta) tem 797 sequências e foi preservada separadamente.
- [banco_final_SmR1.fasta](bancos/banco_final_SmR1.fasta) combina as 5.527 sequências vegetais e bacterianas. Somam-se 387 [contaminantes de referência](https://github.com/maxperutzlabs-ms/perutz-ms-contaminants) na busca. Os alvos reversos de controle de erros são gerados durante a busca.
- A [contraprova separada](https://github.com/angusbreno/cd104-root-proteomics/releases/download/v1.0.0/References-CD104.zip) acrescenta a referência [UP000019116](https://www.uniprot.org/proteomes/UP000019116) de *T. aestivum* Chinese Spring. Não é uma sequência específica da CD104. Dos 130.674 registros adicionados, 387 repetiam sequências já representadas no conjunto em construção. Restaram 136.201 alvos com contaminantes. Ver [correspondências](bancos/contraprova/aliases.tsv). As duas estratégias têm resultados próprios e não se somam.

### 3. Identificar os peptídeos e controlar falsas identificações

O arquivo [sage.json](configuracao/sage.json) define a busca com a parte vegetal revisada. Emprega Trypsin/P após K ou R inclusive antes de prolina, até duas clivagens perdidas, peptídeos de 7 a 50 resíduos e 500 a 6.000 Da. Há carbamidometilação fixa em C, oxidação variável em M e acetilação variável do N-terminal da **proteína**, com até três modificações variáveis por peptídeo. A tolerância é ±10 ppm no precursor e ±0,5 Da nos íons b e y. Exigem-se pelo menos cinco picos correspondentes e somente o primeiro resultado por espectro.

Na [contraprova](configuracao/ampliado.json), o limite de memória com o proteoma grande exigiu critérios de digestão mais estreitos. Foram considerados peptídeos sem clivagem perdida, de 7 a 30 resíduos, 500 a 4.000 Da, com até duas modificações variáveis e carga dos fragmentos até 2. Isso pode perder sequências reais. Para isolar o efeito do banco no piloto, [restrito.json](configuracao/restrito.json) impôs os mesmos limites ao banco menor. A diferença entre as duas buscas completas combina os efeitos do banco e desses parâmetros.

Cada busca completa juntou as 18 injeções para a competição alvo e reverso. `scripts/evidencias.py` mantém alvos de primeiro lugar com valores q ≤ 0,01 simultaneamente em espectro, peptídeo e conjunto de acessos proteicos. O [cálculo de FDR do Sage](https://github.com/lazear/sage/blob/v0.14.7/crates/sage/src/fdr.rs) opera sobre combinações de acessos compatíveis com o peptídeo. Podem existir conjuntos parcialmente sobrepostos. Contá-los como genes, isoformas individualizadas ou proteínas independentes inflaria a interpretação.

Para distinguir as origens, leucina e isoleucina são tratadas como indistinguíveis. Peptídeos compatíveis com contaminantes ou com planta e bactéria são isolados. A atribuição inicial à SmR1 é também conferida na referência de trigo completa. O FDR global de 1% não garante 1% de erro no subconjunto bacteriano pequeno. O critério exploratório mais exigente usa duas sequências distintas atribuídas a um só acesso por réplica, em duas ou três réplicas biológicas de C e nenhuma nos controles A e B. Não se usa transferência de sinal entre injeções para essa evidência.

### 4. Medir a abundância relativa e conferir o sinal

As saídas ficam em [resultados/sage/analise](resultados/sage/analise) e [resultados/ampliado/analise](resultados/ampliado/analise). As duas buscas são análises das mesmas amostras. As três estimativas abaixo compartilham os dados de origem. A concordância é um teste de sensibilidade e não representa replicação independente.

- `direta` usa a integração MS1 do Sage com tolerância de 5 ppm, cargas combinadas, ângulo espectral mínimo configurado em 0,7 e q da feição ≤ 0,01. Exige identificação da mesma peptidoforma por fragmentação naquela injeção.
- `alinhada` permite usar o sinal MS1 alinhado entre injeções mesmo sem identificação MS2 naquela injeção. Mantém o filtro de q da feição. A transferência pode introduzir [falsas correspondências](https://pubmed.ncbi.nlm.nih.gov/31547658/). Não é usada para identificar a bactéria.
- `local` é uma verificação exploratória acrescentada após observar baixa concordância técnica. O código [sinal_local.py](scripts/sinal_local.py) lê os picos de cada mzML, parte somente de identificações MS2 aprovadas na injeção e trata separadamente cada forma e carga. Extrai o íon monoisotópico e M+1 a ±5 ppm e ±35 s do MS2, pelo primeiro espectro aceito da forma e carga na ordem da lista. Exige um ponto monoisotópico a até 5 s do MS2, pelo menos três pontos separados por até 6 s entre vizinhos, dois com M+1 e cosseno dos perfis ≥ 0,7. Integra o sinal monoisotópico por trapézios. Esta verificação usa o FDR das identificações e critérios físicos para o pico. Não estima um novo FDR de área. Os detalhes de cada integração estão em `auditoria_local.tsv`.

A predição de tempo de retenção não convergiu na busca revisada. O registro traz R² indefinido. Na ampliada, R² foi 0,877. O equipamento não mediu mobilidade iônica. Os diagnósticos de mobilidade não foram interpretados. A diferença entre os métodos de quantificação foi preservada nos resultados.

Para as três subunidades da nitrogenase, [conferir_nif.py](scripts/conferir_nif.py) cruza injeção, espectro e sequência nas duas buscas. Exige que a sequência corresponda a um único acesso da SmR1 e não corresponda a planta ou contaminante, inclusive com I/L equiparadas. Confere o sinal M e M+1, pelo menos um fragmento compatível de cada série b e y e picos compatíveis com fragmentação em pelo menos 60% das ligações peptídicas. A verificação usa ±0,5 Da e até duas cargas nos fragmentos, inferiores à carga do precursor. É uma auditoria automática complementar sobre os próprios espectros, sem novo cálculo de FDR. Não discrimina todas as possíveis estirpes externas ao banco e não é validação experimental de atividade.

### 5. Comparar as três condições

[comparar.R](scripts/comparar.R) normaliza intensidades log2 pela mediana dos desvios de peptidoformas vegetais presentes em pelo menos 12 das 18 injeções. Não se normaliza a planta pelo sinal bacteriano. A média dos log2 das duas injeções representa cada amostra. Quando só uma medição foi observada, seu valor é mantido. Não há imputação de zeros ou valores baixos.

O procedimento retém formas observadas em pelo menos três amostras biológicas, centraliza cada forma por sua mediana e resume por medianas sucessivas para a sequência e o conjunto de acessos. Descarta sequências ambíguas entre conjuntos observados. Para testar um conjunto, exige ao menos duas sequências distintas no estudo e um valor em pelo menos duas das três amostras biológicas de **cada** condição. A intensidade é relativa, sem padrão absoluto.

O modelo de [limma](https://bioconductor.org/packages/release/bioc/html/limma.html) tem um fator com três níveis, sem pareamento, e moderação empírica robusta das variâncias. A hipótese global de igualdade das três médias usa um teste F com dois contrastes linearmente independentes e correção Benjamini–Hochberg entre conjuntos. Os três pares usam testes t moderados e correção simultânea entre todos os pares e conjuntos dentro de cada estratégia. A coluna principal é `q_BH_conjunto` < 0,05. Os intervalos de 95% estão em log2, sem ajuste de multiplicidade. A coluna `razao` é 2 elevado ao log2FC. Uma razão de 2 corresponde ao dobro, 0,5 à metade. Para converter limites de confiança em razões, elevar 2 a cada limite.

[concordancia.py](scripts/concordancia.py) lista os grupos testáveis nas três estratégias e separa os que têm a mesma direção e q < 0,05 em cada uma delas. A interseção é uma regra descritiva de consistência, sem estimativa própria de FDR. Os contrastes são correlacionados, inclusive porque compartilham amostras. `aproximacao_concordante.tsv` requer essa regra para A/B e C/A e distância absoluta em log2 entre C e B menor do que entre A e B nas três estratégias. Não é um teste de equivalência ou de recuperação fisiológica.

### 6. Checar a robustez e interpretar a bioquímica

- [nitrogenio.R](scripts/nitrogenio.R) agrupa peptídeos vegetais de dez famílias por descrição funcional concordante em todos os acessos do grupo. Separa formas de glutamato sintase e exclui a globina GLB1 da nitrito redutase dependente de ferredoxina. A análise exploratória requer formas em pelo menos 2 de 3 amostras de cada condição e duas sequências por amostra para formar a mediana. Usa Welch para cada comparação, com correção BH considerando os 30 testes possíveis do painel. Um grupo particular e a família completa podem mudar em direções distintas. `deteccao_nitrogenio.tsv` mantém a informação de detecção mesmo quando não é possível quantificar os três grupos.
- [robustez.R](scripts/robustez.R) verifica a direção dos contrastes retirando uma réplica biológica por vez e incluindo a média dos horários das duas injeções como covariável linear. A distribuição temporal não permite descartar um efeito de lote. `distancias.tsv` calcula, para os conjuntos completos, a média das diferenças quadráticas em log2 entre pares de amostras de condições distintas, descontando metade da variabilidade interna de cada condição. Resultados próximos de zero ou negativos podem refletir ruído. `concordancia.json` repete o cálculo com os mesmos conjuntos completos nas três estratégias.
- `sem_plastidios` repete a integração local, normalização e estatística após remover conjuntos com anotações de fotossíntese ou plastídios. Este filtro textual amplo é um controle de sensibilidade, não uma classificação completa de localização celular.
- [validar.py](scripts/validar.py) verifica o inventário contra o diretório do ZIP, confere as identificações contra os resultados originais, recalcula as massas, testa os requisitos de cobertura e os limites de confiança e checa a concordância da nitrogenase. Execute `python3 -B scripts/validar.py` ao final das duas análises.

### Ambiente e alternativas por linha de comando

Os programas ficam em `ferramentas`. O leitor [ThermoRawFileParser](https://github.com/CompOmics/ThermoRawFileParser) veio da distribuição ARM64 v.2.0.0-dev, com runtime .NET 10.0.9 disponível no sistema. O código do conversor é aberto e o acesso RAW depende das bibliotecas da Thermo. O executável do [Sage](https://pubmed.ncbi.nlm.nih.gov/37819886/) veio da distribuição v0.14.7 e registra 0.14.6 internamente. Parâmetros efetivos ficam nos arquivos `results.json`, e os registros de uma nova execução são gravados em `resultados/logs`. R 4.5.3, limma 3.68.5 e statmod 1.5.2 foram instalados no ambiente local. As versões estão no [arquivo do ambiente](configuracao/R_osx_arm64.lock) e em `versoes_R.txt`.

Para uma futura reanálise independente, [OpenMS](https://openms.de/) oferece módulos de detecção, alinhamento e quantificação por linha de comando. O fluxo [nf-core/quantms](https://nf-co.re/quantms) organiza etapas de proteômica em lote. A cadeia usada aqui permite rastrear cada espectro até o RAW, preservar o banco solicitado e comparar as intensidades com e sem transferência. Os resultados dessas alternativas não foram usados como confirmação.
