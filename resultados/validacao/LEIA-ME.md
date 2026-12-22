# CD104 · conferência independente

O estudo compara raízes de trigo aos 21 dias. B recebeu N, A ficou sem N no meio e C ficou sem N no meio e recebeu *Herbaspirillum seropedicae* SmR1. Há três amostras biológicas independentes por tratamento, cada uma medida duas vezes. As medidas técnicas não aumentam o tamanho amostral.

Este pacote preserva as saídas das buscas, os FASTA usados, a lista dos 18 RAW e mzML com seus hashes SHA-256, os dados das classificações e os scripts. Os arquivos RAW e mzML completos ficam no projeto e não acompanham este ZIP. Nenhum arquivo precisa ser submetido a terceiros para as verificações abaixo. Os arquivos de resultados incluem os nomes originais das corridas. Antes de divulgação pública, verifique consentimento para compartilhar metadados e condições de uso das fontes.

## Conferir sem internet

1. Compare o SHA-256 do ZIP com a impressão digital entregue separadamente. No macOS use `shasum -a 256 Validacao_CD104.zip`. A impressão digital detecta alterações em relação à cópia de referência. Ela não autentica autoria, data de coleta ou veracidade da amostra.
2. Descompacte em uma pasta nova. Abra o terminal nessa pasta e execute o primeiro comando com Python 3.11 ou superior. O verificador usa apenas a biblioteca padrão. O segundo comando é uma conferência estatística complementar com R e os pacotes limma e statmod já instalados.

```sh
python3 -B scripts/validacao/conferir.py
Rscript --vanilla scripts/validacao/modelo.R
```

3. O primeiro comando confere os arquivos listados no manifesto interno `SHA256SUMS`. Depois refaz as operações e compara o resultado a `resultados/validacao/esperado.json`. Saída com código diferente de zero indica divergência ou falha de execução. Não use Python com -O. A opção --rapido pula a varredura do FASTA e só serve para triagem. O modo --originais exige que os RAW e mzML estejam nos caminhos relativos de `resultados/validacao/originais.tsv`. O registro `execucao.txt` corresponde à execução local com os originais.
4. O script em R reconstrói o modelo com os perfis relativos armazenados. O arquivo `verificacao_R.txt` registra as versões testadas. Esperam-se 187 testes F, 561 contrastes com intervalos, 534 testes de enriquecimento e três componentes principais para 139 proteínas. As comparações numéricas usam tolerância de 10⁻⁸ e tolerância absoluta para valores próximos de zero. A orientação dos eixos da PCA pode inverter sem alterar os resultados.

## O que pode ser auditado

- O verificador refaz a seleção de alvos de primeira posição com q no máximo 0,01 simultaneamente no espectro, peptídeo e conjunto de proteínas. Parte das pontuações e valores q salvos pelo buscador. Não recalibra o FDR. A taxa global não assegura a mesma taxa para cada organismo.
- A busca revisada e a ampliada usam os mesmos espectros. A revisada admite até duas clivagens perdidas. Na ampliada o limite foi zero e o comprimento foi de 7 a 30 resíduos. Os parâmetros efetivos estão em `resultados/sage/results.json` e `resultados/ampliado/results.json`. Diferenças não podem ser creditadas apenas ao tamanho do banco.
- A exclusividade das sequências é verificada contra o FASTA ampliado inteiro por um índice de prefixos independente do algoritmo de produção. I e L contam como equivalentes. A auditoria reconstrói a cobertura, as duas regras do Venn, os grupos sem exclusivos, as classes indistinguíveis e os perfis relativos com base nas áreas locais e nos fatores de normalização fornecidos. As áreas, a distribuição de cargas, os fatores de injeção e a classificação taxonômica original são entradas para essa conferência.
- `resultados/validacao/picos_nif.json` contém a união de 181 espectros MS2 candidatos. Cada chave é formada pela corrida e pelo scan. O valor é uma lista com tempo em segundos, vetor m/z e vetor de intensidade. A tabela `intersecao_nif.tsv` identifica os 139 espectros concordantes. As duas buscas devem reconhecer a mesma sequência no mesmo scan, com exclusividade no banco. O verificador recalcula a massa e as séries b e y a partir dos picos armazenados, com tolerância de 0,5 Da, pelo menos um íon de cada série e cobertura de pelo menos 60% das ligações. Usa também o registro de área MS1 com no mínimo três pontos e similaridade isotópica de pelo menos 0,7. A revisão completa da integração MS1 e da conversão exige os arquivos originais.
- As associações funcionais ficam em `resultados/funcional`. As contagens, interseções entre candidatos e o enriquecimento podem ser conferidos com as associações arquivadas. Os arquivos em `bancos/funcional` documentam as consultas e os hashes. A consulta integral do KEGG foi preservada no projeto local. O pacote contém as ligações derivadas da análise e os metadados da consulta. Uma consulta futura pode fornecer uma versão diferente. A recomposição dos bancos públicos é distinta da conferência offline.
- Para replicar as explorações em uma cópia descartável, rode `python3 -B scripts/funcional/contrastes.py` e `python3 -B scripts/funcional/robustez.py`. Consulte `resultados/funcional/LEITURA.md` para os denominadores. As entradas estáticas e as saídas do cálculo são diferentes de uma repetição do experimento. As cenas são hipóteses ilustrativas e não entram nas estatísticas.

## Recontagem da primeira cena

Execute `python3 -B scripts/apresentacao/perfil_c.py --conferir`. O script lê comparações, perfis log₂ e resultados de sensibilidade dos mesmos arquivos nas três quantificações. Reconstrói as razões pelas diferenças das médias log₂ e confere `resultados/funcional/perfil_c.tsv`. Os valores q e os testes de sensibilidade são entradas arquivadas.

Dos 899 conjuntos testáveis em comum, 5 ficaram acima e 6 abaixo dos dois controles com q BH conjunto < 0,05 em C/A e C/B em cada quantificação. O sentido persistiu ao retirar uma amostra por vez e no ajuste linear pelo horário. Em 9 dos 11, há nove valores e nenhuma sobreposição entre C e os seis controles nas três estratégias. Essa separação foi observada após a seleção. Não estima acurácia preditiva ou um novo FDR. As estimativas compartilham amostras e todas as injeções de C vieram primeiro. Esta análise por conjuntos inclui peptídeos compartilhados e deve ser lida separadamente da análise de 187 acessos com peptídeos exclusivos.

## Para avaliação externa

Para reprocessar desde o início, use os arquivos originais e as ferramentas indicadas no guia do projeto. O ZIP não contém os executáveis. O manifesto não pressupõe que uma nova busca produza arquivos idênticos em plataformas diferentes. Compare também a identidade e o sentido das mudanças, a unidade de análise, as sequências e a incerteza. A verificação independente de fixação e transferência de N exigiria outra medida biológica. O material não foi publicado nem enviado a terceiros.

