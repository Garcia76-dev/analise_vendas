# Estatística descritiva – Base de vendas

Análise de uma base de vendas (categoria, marca, `preco_normal`, `desconto`) com Python:

1. Média e mediana de `preco_normal` por categoria e as categorias **acima/abaixo da mediana geral**
2. Desvio padrão por categoria e a **categoria com maior desvio**
3. **Boxplot** de `preco_normal` dessa categoria, com a interpretação de média x mediana
4. **Outliers** pela regra do boxplot (abaixo de Q1 − 1,5·IQR ou acima de Q3 + 1,5·IQR)
5. **Gráfico de barras** com a média de desconto por categoria
6. **Mapa interativo (treemap)** por categoria e marca, com a média de desconto

## Como executar

```bash
pip install -r requirements.txt
python analise.py dados/vendas.csv   # aceita .csv ou .xlsx
```

Os resultados vão para `graficos/`:

| Arquivo | Conteúdo |
|---|---|
| `1_media_mediana_por_categoria.png` | Média e mediana por categoria + linha da mediana geral |
| `2_boxplot_maior_desvio.png` | Boxplot da categoria de maior desvio, com os outliers destacados |
| `3_barras_desconto_por_categoria.png` | Média de desconto por categoria |
| `4_mapa_desconto_categoria_marca.html` | Treemap interativo (abra no navegador) |
| `4_mapa_desconto_categoria_marca.png` | Imagem estática do treemap |
| `estatisticas_por_categoria.csv` | Tabela com média, mediana, desvio e classificação |
| `outliers.csv` | Linhas identificadas como outliers |

Se as colunas da sua base tiverem outros nomes, ajuste as constantes `COL_*` no topo de `analise.py`.

## Como ler os resultados

- **Acima/abaixo da mediana:** compara a mediana de cada categoria com a mediana geral de `preco_normal`.
- **Média x mediana:** quando a média fica bem acima da mediana, poucos produtos caros puxam a média para cima (assimetria à direita). Nesse caso a mediana representa melhor o preço típico da categoria.
- **Boxplot:** a caixa vai de Q1 a Q3 (50% centrais dos dados), a linha interna é a mediana e os pontos além dos "bigodes" são os outliers.

`gerar_base_exemplo.py` cria uma base fictícia só para testar o código.
