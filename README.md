# Estatística descritiva – Base de supermercado

Projeto final do Módulo 7: estatística descritiva, boxplot e outliers, e visualizações (barras e mapa interativo) sobre uma base de produtos de supermercado.

## Base de dados

`dados/MODULO7_PROJETOFINAL_BASE_SUPERMERCADO.csv` tem 1.107 produtos, 7 categorias e 156 marcas. Os preços estão em **pesos chilenos (CLP$)**.

Tratamentos aplicados:
- **2 linhas duplicadas** foram removidas, sobrando 1.105 produtos.
- **292 produtos com `Preco_Normal = 0`** ficaram fora da análise de preço. Eles não têm preço normal cadastrado (o preço está em outras colunas) e, se entrassem no cálculo, distorceriam média, mediana e boxplot. A análise de **desconto** usa a base completa.

## Arquivos

- **`Profissao_Cientista_de_Dados_M13_Projeto.ipynb`**: o notebook do projeto com as 5 questões respondidas (código, gráficos e interpretação).
- `analise.py`: a mesma análise em script, que gera todos os gráficos na pasta `graficos/`.
- `graficos/`: imagens dos gráficos, mapa interativo (`.html`) e tabelas de apoio (`.csv`).

## Como executar

```bash
pip install -r requirements.txt
jupyter notebook Profissao_Cientista_de_Dados_M13_Projeto.ipynb   # ou: python analise.py
```

## Resultados

### 1. Média e mediana por categoria (preço normal, 813 produtos)

**Média x mediana dentro de cada categoria:** em **todas as 7 categorias a média está ACIMA da mediana**, e nenhuma tem a média abaixo. A diferença é maior em lacteos (+76%) e instantaneos-y-sopas (+71%) e quase nula em congelados (+2%) e comidas-preparadas (+6%).

Como comparação extra, a mediana geral de `preco_normal` é **CLP$ 1.890**:

| Categoria | Média | Mediana | Desvio padrão | Mediana vs. mediana geral |
|---|---:|---:|---:|---|
| comidas-preparadas | 3.955 | 3.740 | 1.322 | **Acima** |
| lacteos | 3.029 | 1.720 | **4.199** | Abaixo |
| congelados | 3.021 | 2.954 | 1.904 | **Acima** |
| belleza-y-cuidado-personal | 2.920 | 2.179 | 2.163 | **Acima** |
| frutas | 1.724 | 1.195 | 1.639 | Abaixo |
| verduras | 1.457 | 1.250 | 972 | Abaixo |
| instantaneos-y-sopas | 1.179 | 689 | 1.276 | Abaixo |

- **Acima da mediana geral:** comidas-preparadas, congelados, belleza-y-cuidado-personal
- **Abaixo da mediana geral:** lacteos, frutas, verduras, instantaneos-y-sopas

Em todas as categorias, as distribuições de preço são assimétricas à direita: alguns produtos caros puxam a média para cima.

![Média e mediana](graficos/1_media_mediana_por_categoria.png)

### 2. Categoria com maior desvio padrão: `lacteos`

Laticínios têm o maior desvio padrão (CLP$ 4.199, maior até que a própria média) e a maior distância entre média e mediana:

- **Média CLP$ 3.029 x mediana CLP$ 1.720**: a média é 76% maior que a mediana.
- Pela **média**, laticínios ficariam entre as categorias mais caras. Pela **mediana**, ficam **abaixo** da mediana geral.
- A maioria dos laticínios é barata (principalmente iogurtes e leite de 1 L). O que puxa a média para cima é um pequeno grupo de produtos muito caros. Por isso a **mediana representa melhor o preço típico** da categoria.

### 3. Boxplot e outliers

![Boxplot](graficos/2_boxplot_maior_desvio.png)

- Q1 = CLP$ 559 · Mediana = CLP$ 1.720 · Q3 = CLP$ 2.929 · IQR = CLP$ 2.370
- Limite superior (Q3 + 1,5·IQR) = **CLP$ 6.484**. O limite inferior é negativo, então não há outliers por baixo.
- **42 outliers**, todos acima do limite superior (de CLP$ 6.534 a CLP$ 19.788):
  - 30 **packs com 12 unidades** de leite de 1 L (ex.: Loncoleche Extra Proteína, CLP$ 19.788)
  - 9 **leites em pó** em embalagens grandes (ex.: Nido Etapa 5+ 1.600 g, CLP$ 16.190)
  - 3 **packs com 6 unidades**

A caixa é estreita e fica perto do zero, enquanto a cauda de pontos se estende até quase CLP$ 20.000. Os outliers **não são erros de cadastro**: são produtos vendidos em atacado ou em embalagem grande, cujo preço soma várias unidades. Eles explicam o desvio padrão alto e a média inflada da categoria. A lista completa está em `graficos/outliers.csv`.

### 4. Média de desconto por categoria

![Barras](graficos/3_barras_desconto_por_categoria.png)

O desconto da base é um valor absoluto em CLP$ (`Preco_Anterior − Preco_Desconto`). A média considera todos os produtos da categoria, inclusive os sem desconto.

- **congelados** tem o maior desconto médio (CLP$ 155) e a maior parte de produtos em promoção (26%).
- Depois vem **belleza-y-cuidado-personal** (CLP$ 121, 18% em promoção).
- **frutas, verduras e instantaneos-y-sopas** não têm nenhum produto com desconto.

### 5. Mapa interativo: categoria × marca × desconto médio

Treemap em que o tamanho de cada bloco é a quantidade de produtos e a cor é o desconto médio. Abra `graficos/4_mapa_desconto_categoria_marca.html` no navegador para passar o mouse e clicar em uma categoria para ampliá-la.

![Mapa](graficos/4_mapa_desconto_categoria_marca.png)

Os descontos estão concentrados em poucas marcas. As maiores médias são de **Magnum** (CLP$ 955), **Nido** (CLP$ 870), **Oral Fresh** (CLP$ 797), **Rexona Clinical** (CLP$ 795) e **Pantene** (CLP$ 685). Entre as marcas com muitos produtos, destacam-se **Savory** (CLP$ 456), **Dove** e **Bresler** (CLP$ 430). As grandes marcas de laticínios (Soprole, Colun, Loncoleche) praticamente não dão desconto.
