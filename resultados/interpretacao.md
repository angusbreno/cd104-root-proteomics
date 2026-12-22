# O que mudou nas raízes de trigo CD104 com a inoculação?

Este relatório inclui resultados por grupo de proteínas e uma verificação mais restritiva da nitrogenase. Na [página de consulta](../docs/index.html), a análise por acesso exige ao menos um peptídeo exclusivo e mantém grupos ambíguos em separado. Os totais podem diferir.

**Aos 21 dias, as raízes inoculadas apresentaram as três subunidades estruturais da nitrogenase bacteriana. Também houve mudanças em enzimas vegetais que redistribuem nitrogênio entre aminoácidos.** Esses dois achados sustentam a hipótese de uma interação ligada ao metabolismo do nitrogênio. Os dados disponíveis não demonstram que a enzima estava ativa, quanto N₂ foi fixado ou se o trigo recebeu nitrogênio do ar.

## O sinal bacteriano mais convincente

Cada bloco preenchido representa uma réplica biológica com pelo menos duas sequências distintas da subunidade. Houve duas medições por réplica. O critério abaixo exige concordância entre as duas buscas no mesmo espectro e conferência do sinal intacto e dos fragmentos.

```text
                            NifH    NifD    NifK
B   Com N, sem bactéria     ░░░     ░░░     ░░░
A   Sem N, sem bactéria     ░░░     ░░░     ░░░
C   Sem N, com SmR1         ███     ███     ███
```

**22 sequências em 139 espectros concordantes** se dividem em 6 de NifH, 6 de NifD e 10 de NifK. Em cada uma das seis injeções de C foram observadas pelo menos quatro sequências de cada subunidade. Nas 12 injeções de A e B, nenhuma passou pelos mesmos critérios. Os peptídeos foram compatíveis com um único acesso da SmR1 entre as referências usadas. Outras estirpes não presentes no banco podem compartilhar essas sequências.

A primeira busca encontrou 25 sequências em 155 espectros. A contraprova com mais sequências de trigo encontrou 26 em 165. O número 22 reúne as sequências sustentadas pelas duas buscas no mesmo espectro, após verificações adicionais. São os mesmos arquivos analisados de duas maneiras. Os totais não devem ser somados. Uma sequência pode aparecer em várias leituras e em várias raízes. Esses números medem evidência de identidade, sem estimar quantidade de proteína ou taxa de reação. Consulte a [concordância por amostra](nitrogenase_concordancia.json), as [sequências comparadas](nitrogenase_sequencias.tsv) e os [espectros da contraprova](ampliado/analise/nitrogenase_espectros.tsv).

A NifH participa do fornecimento de elétrons. A NifD e a NifK compõem a parte catalítica da nitrogenase de molibdênio. O conjunto torna biologicamente plausível que a bactéria tenha produzido os componentes estruturais da enzima. A espectrometria de peptídeos não mostra diretamente a montagem do complexo, a incorporação dos cofatores ou a redução de N₂. [Estrutura e maturação da nitrogenase](https://pmc.ncbi.nlm.nih.gov/articles/PMC5812491/).

Atribuições bacterianas isoladas também apareceram nos controles. Na contraprova foram 8 espectros candidatos em B, 6 em A e 5.686 em C. Com pelo menos dois peptídeos distintos de um mesmo acesso por amostra, em pelo menos duas das três amostras de uma condição e sem detecção nas outras duas, restaram 129 candidatos exclusivos de C e nenhum exclusivo de A ou B. O controle de erro global não assegura o mesmo erro para o subconjunto bacteriano. Por isso, a leitura da nitrogenase prioriza a repetição, os controles e a especificidade de sequência. [Candidatos de SmR1](ampliado/analise/candidatos_SmR1.tsv).

## A resposta do trigo nas três comparações

A análise do banco com plantas revisadas foi preservada. A contraprova, que inclui o proteoma de referência do trigo, oferece cobertura maior para explorar a fisiologia da raiz. Para este resumo conservador foram considerados os **899 conjuntos vegetais testáveis nas três formas de quantificar** da contraprova. Cada mudança abaixo teve a mesma direção e q ajustado menor que 0,05 nas três. A contagem se refere a conjuntos de proteínas indistinguíveis pelos peptídeos observados. Eles podem se sobrepor. Não são contagens de genes independentes.

```text
Comparação                         Mais abundantes   Menos abundantes
A sobre B   Retirada de N                 18                44       62
C sobre A   Inoculação sem N              37                32       69
C sobre B   Inoculado versus nutrido      24                14       38
```

As faixas abaixo mostram a menor e a maior razão entre as três maneiras de quantificar os mesmos dados. Não são intervalos de confiança. Cada exemplo representa um conjunto específico de acessos. O comportamento de outros membros da mesma família pode ser diferente. Os [resultados concordantes](ampliado/analise/concordantes.tsv) permitem consultar a lista completa. Para intervalos de confiança em log2, veja as análises [direta](ampliado/analise/direta/comparacoes.tsv), [local](ampliado/analise/local/comparacoes.tsv) e [alinhada](ampliado/analise/alinhada/comparacoes.tsv).

### A sobre B · O que mudou com a retirada de N?

Um conjunto de glutamina sintetase com anotação cloroplastidial ficou em **24% a 33%** do valor do controle. Um conjunto de glutamato sintase dependente de ferredoxina ficou em **33% a 50%**. Essas enzimas participam da incorporação do amônio em glutamina e glutamato. Há várias formas de glutamina sintetase no trigo. A variação de um conjunto não deve ser estendida automaticamente a toda a família. [Assimilação de N nas plantas](https://pubmed.ncbi.nlm.nih.gov/34973427/) e [isoformas de glutamina sintetase em trigo](https://www.mdpi.com/1422-0067/21/17/6299).

### C sobre A · O que mudou com a inoculação no meio sem N?

Um conjunto de **alanina aminotransferase** foi 2,20 a 2,41 vezes mais abundante. Um de **aspartato aminotransferase** foi 1,77 a 2,00 vezes mais abundante. Ambos tinham medidas nas nove amostras biológicas. O maior q ajustado entre os métodos foi 0,0118 e 0,0169, respectivamente.

Essas reações são reversíveis. As enzimas transferem grupos amino entre o glutamato e esqueletos de carbono ligados à alanina ou ao aspartato. Sua abundância é compatível com uma reorganização do metabolismo de carbono e nitrogênio. Não se conhece a direção efetiva das reações nas raízes, nem se a fonte foi N novo ou a reciclagem das reservas da planta. [Metabolismo de aminoácidos em plantas](https://academic.oup.com/jxb/article/65/19/5527/2877427).

Há uma pista adicional no transportador de amônio, com estimativa de 3,21 vezes em C sobre A na análise local. Ela depende de apenas duas sequências e não pôde ser comparada nas três estratégias do painel. Convém mantê-la como hipótese. A família completa da glutamina sintetase não apresentou aumento consistente com a inoculação. [Painel exploratório por família](ampliado/analise/local/comparacoes_nitrogenio.tsv).

### C sobre B · A raiz inoculada se parece com a raiz nutrida?

**Em parte.** O mesmo conjunto de aspartato aminotransferase permaneceu 2,10 a 2,65 vezes mais abundante em C que em B. Um conjunto de glutamato desidrogenase ficou em 53% a 67% do controle. A nitrito redutase vegetal dependente de ferredoxina foi reconhecida diretamente nas três raízes de B e em nenhuma de A ou C. Isso descreve o limite de detecção nestas amostras, sem presumir concentração zero. [Detecção por réplica](ampliado/analise/deteccao_nitrogenio.tsv).

Em [27 conjuntos](ampliado/analise/aproximacao_concordante.tsv), a retirada de N e a inoculação produziram mudanças em sentidos opostos e o valor de C ficou mais perto de B do que o de A, nas três quantificações. Entre eles estão catalase e proteínas ligadas à fotossíntese. Esses sinais podem refletir mudanças no estresse, no metabolismo ou no desenvolvimento. A aproximação de um conjunto não demonstra recuperação fisiológica. Os dois contrastes compartilham o grupo A.

## Até onde é seguro generalizar?

- **A proximidade global depende da forma de medir.** Entre os mesmos 776 conjuntos com dados completos nas nove amostras e nos três métodos, a integração no tempo da própria identificação aproximou C de B. As duas análises que usam os picos alinhados aproximaram C de A. A conclusão mais defensável é mudança em proteínas específicas. Não há base robusta para dizer que o proteoma inteiro voltou ao estado nutrido. [Comparação dos métodos](ampliado/analise/concordancia.json).
- **A qualidade das medições variou.** Em B3, A3 e C2, as duas injeções da mesma amostra discordaram quando se usou a integração alinhada. Na contraprova com MS2 direto a correlação entre pares variou de 0,552 a 0,964. Extraindo o sinal na própria injeção, ficou entre 0,980 e 0,989. Nenhuma amostra foi excluída. A boa repetibilidade técnica ajuda a avaliar a medição, sem aumentar o número de réplicas biológicas.
- **As raízes recebiam luz ou estavam esverdeadas, segundo a equipe.** A presença de proteínas fotossintéticas é compatível com esse relato. A iluminação pode favorecer o desenvolvimento de cloroplastos em raízes, como descrito em [estudos de esverdeamento de raízes](https://pmc.ncbi.nlm.nih.gov/articles/PMC3336121/). Ao retirar anotações de plastídios e fotossíntese, a análise local ainda aproximou C de B nos 842 conjuntos completos, inclusive ao retirar uma amostra por vez. Isso não resolve a discordância entre métodos.
- **As seis injeções de C vieram primeiro**, entre 25 e 26 de novembro de 2020, seguidas de A e B até 29 de novembro. A direção das diferenças concordantes se manteve ao incluir uma tendência linear de tempo e ao retirar uma amostra por vez. Um efeito de lote ou mudança brusca de sensibilidade continua possível. [Ordem registrada pelo instrumento](ampliado/analise/ordem_de_aquisicao.tsv).
- **11,9% e 46,9% são proporções de espectros identificados.** Dos 280.149 MS2, passaram pelos três filtros 33.323 na busca com plantas revisadas e 131.476 na contraprova, incluindo contaminantes. A segunda busca usou limites de digestão mais estreitos. No piloto B1_3, mantendo os critérios idênticos e trocando apenas o banco, a identificação passou de 1.251 para 7.795 dos 15.912 MS2. O banco vegetal reduzido limitava o reconhecimento. A referência completa é Chinese Spring, não CD104. O banco revisado foi reconstruído a partir da descrição do original.

## Conclusão para discussão

> Nas raízes de trigo CD104 cultivadas em meio sem nitrogênio, a inoculação com *H. seropedicae* SmR1 esteve associada à detecção reprodutível de NifH, NifD e NifK e a mudanças em aminotransferases vegetais. Os resultados são compatíveis com a presença dos componentes estruturais da nitrogenase e com uma alteração do metabolismo de aminoácidos da raiz. A atividade de fixação e a transferência de nitrogênio atmosférico ao trigo permanecem por demonstrar.

Se houver nova coleta, a pergunta prioritária é se o N do ar chega à planta. Um estudo com **¹⁵N₂** e controles adequados pode rastrear a incorporação do marcador. Para distinguir N das bactérias aderidas à raiz de N incorporado pelo trigo, é especialmente informativo medir tecido vegetal separado da biomassa bacteriana, inclusive a parte aérea. Nitrogênio total e biomassa complementam a avaliação de benefício à planta. Um ensaio de redução de acetileno forneceria evidência indireta de atividade da nitrogenase, sem resolver sozinho a transferência. Incluir a condição com N e bactéria e intercalar a ordem das injeções ajudaria a separar os efeitos. [Métodos e limites para avaliar fixação em cereais](https://pmc.ncbi.nlm.nih.gov/articles/PMC9133800/).

[Guia do projeto, critérios e comandos](../README.md) · [Banco vegetal reconstruído](../bancos/banco_final.fasta) · [Banco combinado](../bancos/banco_final_SmR1.fasta) · [Resumo completo da contraprova](ampliado/analise/resumo.json)
