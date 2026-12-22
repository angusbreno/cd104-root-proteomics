# Proteômica das raízes de trigo CD104

O estudo inclui nove amostras independentes aos 21 dias. A e C cresceram sem N no meio, B com N. Apenas C recebeu *Herbaspirillum seropedicae* SmR1. Os três tratamentos foram cultivados sem sacarose. Cada amostra teve duas medições técnicas, que foram combinadas antes de comparar tratamentos.

## Como localizar cada conjunto

Os arquivos com prefixo `ampliado_` correspondem à contraprova com a referência de trigo Chinese Spring acrescentada às proteínas revisadas de Triticeae. Essa referência pode diferir de CD104. Os arquivos `sage_` conservam a busca com Triticeae revisadas. As duas buscas incluem SmR1 e contaminantes e foram feitas sobre os mesmos dados. Não some os resultados das buscas. A seção Método da página descreve a normalização e os filtros.

- `*_unico_proteinas.tsv` contém um registro por acesso com pelo menos um peptídeo exclusivo. A exclusividade foi conferida na referência ampliada após remover sequências proteicas idênticas e considerar I e L indistinguíveis. A cobertura é uma fração de 0 a 1 e inclui trechos compartilhados. A coluna de cobertura exclusiva usa somente peptídeos únicos.
- `*_unico_intensidades.tsv`, `*_unico_evidencia.tsv` e `*_unico_sequencias.tsv` mostram as áreas normalizadas por amostra, a evidência por tratamento e as sequências exclusivas. Uma célula de intensidade vazia indica que a área não foi obtida.
- `Venn_2_de_3` e `Venn_1_de_3` no ZIP contêm as identidades das sete regiões. Cada réplica com pelo menos um peptídeo exclusivo conta uma vez. A regra de duas ou três réplicas biológicas por tratamento inclui 404 proteínas vegetais, das quais 188 satisfazem o critério nos três tratamentos. A regra de uma ou mais inclui todas as 502. Uma detecção abaixo do corte não comprova ausência.
- `*_sem_exclusivos.tsv` contém as listas de candidatos sem peptídeo exclusivo naquela lista. Para obter os 3.403 grupos vegetais sem nenhum membro identificado individualmente no estudo, filtre Origem igual a Planta, Acessos maior que 1 e Acessos com único em outro grupo igual a 0. A coluna de cobertura refere-se ao representante do grupo. As áreas representam o sinal compartilhado. A aba também preserva casos de um só acesso que perderam exclusividade ao conferir I e L.
- `*_indistinguiveis.tsv` reúne acessos compatíveis com exatamente as mesmas sequências observadas no estudo inteiro. Os grupos podem se sobrepor. As classes de acessos indistinguíveis são disjuntas. Não some os dois totais nem interprete cada candidato como uma proteína detectada separadamente.
- `*_membros.tsv` e `*_peptideos.tsv` relacionam o identificador do grupo a seus acessos e às sequências observadas. As demais tabelas sem o termo `unico` podem usar o grupo como unidade.
- `ampliado_unico_relativas.tsv` fornece os perfis relativos em log2. O mapa de calor e a PCA usam 139 perfis vegetais completos. O mapa inicial mostra os 24 de maior desvio-padrão. O modelo usa 187 perfis com pelo menos duas medições biológicas por condição. As razões estimadas vêm de perfis centrados por forma e carga e podem diferir do quociente de duas áreas médias.
- `ampliado_unico_contrastes.tsv` apresenta A/B, C/A e C/B com ajuste de Benjamini–Hochberg no conjunto de 561 testes. O q global é ajustado em separado para os 187 testes F. As seis medições de C foram adquiridas primeiro. A ordem de aquisição pode influenciar a comparação. Só a proteômica não comprova fixação de N₂ nem a transferência de N ao trigo.

## Reproduzir as tabelas no projeto

Depois das duas buscas e da quantificação local descritas no README do projeto, execute os comandos na pasta `mae`. A etapa de origem relê os arquivos mzML. Para recompor as figuras, use o Python com ReportLab e as fontes do macOS. Se os dados mudarem, gere novamente a planilha e as figuras antes de montar a página.

```sh
export PYTHONPATH="$PWD/scripts"
python3 -B scripts/apresentacao/origem.py
python3 -B scripts/apresentacao/dados.py
python3 -B scripts/apresentacao/unicos.py
python3 -B scripts/apresentacao/grupos.py
ferramentas/estatistica/bin/Rscript --vanilla scripts/apresentacao/modelo.R
python3 -B scripts/apresentacao/publicar_dados.py
```

O arquivo `scripts/apresentacao/figuras.py` gera os três PDFs. A planilha é produzida por `scripts/apresentacao/planilha.mjs` com a biblioteca de planilhas do ambiente do projeto. A verificação em `verificar_excel.py` recebe como argumento a pasta da ferramenta de planilhas. O script `pagina.py` incorpora a planilha, os PDFs e as tabelas em CD104.html. O teste local `testar.mjs` usa a instalação de Chromium deste computador.
