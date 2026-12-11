"""
Projeto: Estatística descritiva aplicada a uma base de vendas.

Etapas:
 1. Carregar a base de vendas
 2. Média e mediana de preco_normal por categoria + categorias acima/abaixo da mediana
 3. Desvio padrão por categoria e categoria de maior desvio
 4. Boxplot de preco_normal da categoria de maior desvio
 5. Identificação dos outliers (regra de 1,5 x IQR, a mesma do boxplot)
 6. Gráfico de barras: média de desconto por categoria
 7. Mapa interativo (treemap) por categoria e marca com a média de desconto

Uso:
    python analise.py                       # usa dados/vendas.csv
    python analise.py caminho/para/base.csv # ou .xlsx
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import plotly.graph_objects as go
import seaborn as sns

plt.rcParams["text.parse_math"] = False  # "R$" não vira fórmula matemática

# ---------------------------------------------------------------------------
# Configuração: ajuste os nomes das colunas se a sua base usar outros nomes
# ---------------------------------------------------------------------------
COL_CATEGORIA = "categoria"
COL_MARCA = "marca"
COL_PRECO = "preco_normal"
COL_DESCONTO = "desconto"

PASTA_GRAFICOS = Path("graficos")
PASTA_GRAFICOS.mkdir(exist_ok=True)
sns.set_theme(style="whitegrid")


MOEDA = "CLP$"   # a base é de um supermercado chileno: preços em pesos chilenos


def moeda(valor: float) -> str:
    return f"{MOEDA} {valor:,.0f}".replace(",", ".")


def tipo_produto(titulo: str) -> str:
    """Classifica o título do produto para explicar os outliers."""
    t = str(titulo).lower()
    if t.startswith("pack 12"):
        return "Packs com 12 unidades"
    if t.startswith("pack 6"):
        return "Packs com 6 unidades"
    if "polvo" in t:
        return "Leite em pó (embalagens grandes)"
    return "Outros"


def carregar_base(caminho: str) -> pd.DataFrame:
    caminho = Path(caminho)
    if caminho.suffix.lower() in (".xlsx", ".xls"):
        df = pd.read_excel(caminho)
    else:
        df = pd.read_csv(caminho, sep=None, engine="python")  # detecta , ou ;
    df.columns = df.columns.str.strip().str.lower()
    for col in (COL_PRECO, COL_DESCONTO):
        if df[col].dtype == object:  # trata "1.234,56" / "R$ 10,00"
            df[col] = (df[col].astype(str).str.replace("R$", "", regex=False)
                       .str.replace("%", "", regex=False).str.strip()
                       .str.replace(".", "", regex=False).str.replace(",", ".", regex=False))
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df = df.dropna(subset=[COL_CATEGORIA, COL_PRECO])
    n_dup = df.duplicated().sum()
    df = df.drop_duplicates()
    print(f"Linhas duplicadas removidas: {n_dup}")
    return df


def main(caminho: str) -> None:
    # 1. Carregar ---------------------------------------------------------
    df = carregar_base(caminho)
    print(f"Base carregada: {len(df)} linhas, {df[COL_CATEGORIA].nunique()} categorias, "
          f"{df[COL_MARCA].nunique()} marcas")

    # Produtos com preco_normal = 0 não têm preço normal cadastrado (o preço está em outras
    # colunas). Se entrassem no cálculo, distorceriam média, mediana e boxplot, então a análise
    # de PREÇO usa só preco_normal > 0. A análise de DESCONTO usa a base completa.
    df_preco = df[df[COL_PRECO] > 0]
    print(f"Produtos com {COL_PRECO} = 0 (fora da análise de preço): {len(df) - len(df_preco)}")
    print(f"Produtos usados na análise de preço: {len(df_preco)}\n")

    # 2. Média e mediana por categoria ------------------------------------
    estat = (df_preco.groupby(COL_CATEGORIA)[COL_PRECO]
               .agg(media="mean", mediana="median", desvio_padrao="std", qtd="count")
               .sort_values("media", ascending=False))

    # Referência: mediana geral do preco_normal (todas as vendas)
    mediana_geral = df_preco[COL_PRECO].median()
    estat["posicao_vs_mediana_geral"] = estat["mediana"].apply(
        lambda m: "Acima" if m > mediana_geral else ("Igual" if m == mediana_geral else "Abaixo"))
    # Dentro de cada categoria: a média está acima ou abaixo da própria mediana?
    estat["media_vs_mediana"] = estat.apply(
        lambda r: "Média > mediana (assimetria à direita)" if r.media > r.mediana
        else "Média < mediana (assimetria à esquerda)" if r.media < r.mediana
        else "Média = mediana", axis=1)

    print(f"Mediana geral de {COL_PRECO}: {moeda(mediana_geral)}\n")
    print("Estatísticas de preco_normal por categoria:")
    print(estat.round(2).to_string(), "\n")
    estat.round(2).to_csv(PASTA_GRAFICOS / "estatisticas_por_categoria.csv")

    print("Categorias ACIMA da mediana geral:",
          ", ".join(estat.index[estat.posicao_vs_mediana_geral == "Acima"]) or "nenhuma")
    print("Categorias ABAIXO da mediana geral:",
          ", ".join(estat.index[estat.posicao_vs_mediana_geral == "Abaixo"]) or "nenhuma", "\n")

    # Gráfico extra: média x mediana por categoria com a linha da mediana geral
    fig, ax = plt.subplots(figsize=(11, 6))
    estat[["media", "mediana"]].rename(columns={"media": "Média", "mediana": "Mediana"}) \
        .plot(kind="bar", ax=ax, color=["#4C72B0", "#DD8452"])
    ax.axhline(mediana_geral, color="red", ls="--", label=f"Mediana geral ({moeda(mediana_geral)})")
    ax.set_title("Média e mediana de preço normal por categoria")
    ax.set_xlabel("Categoria"); ax.set_ylabel(f"Preço normal ({MOEDA})")
    ax.legend(); plt.xticks(rotation=30, ha="right"); plt.tight_layout()
    plt.savefig(PASTA_GRAFICOS / "1_media_mediana_por_categoria.png", dpi=150); plt.close()

    # 3. Categoria de maior desvio padrão ---------------------------------
    cat_maior_dp = estat["desvio_padrao"].idxmax()
    linha = estat.loc[cat_maior_dp]
    print(f"Categoria com MAIOR desvio padrão: {cat_maior_dp} "
          f"(desvio = {moeda(linha.desvio_padrao)})")
    print(f"  média = {moeda(linha.media)} | mediana = {moeda(linha.mediana)}")
    if linha.media > linha.mediana:
        print("  Interpretação: a média é maior que a mediana, ou seja, poucos produtos de preço\n"
              "  muito alto puxam a média para cima (assimetria à direita). A mediana representa\n"
              "  melhor o preço 'típico' dessa categoria.\n")
    else:
        print("  Interpretação: a média é menor ou igual à mediana, indicando valores baixos\n"
              "  puxando a média para baixo (assimetria à esquerda).\n")

    # 4 e 5. Boxplot + outliers ------------------------------------------
    dados_cat = df_preco.loc[df_preco[COL_CATEGORIA] == cat_maior_dp, COL_PRECO]
    q1, q3 = dados_cat.quantile([0.25, 0.75])
    iqr = q3 - q1
    lim_inf, lim_sup = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    outliers = df_preco[(df_preco[COL_CATEGORIA] == cat_maior_dp)
                        & ((df_preco[COL_PRECO] < lim_inf) | (df_preco[COL_PRECO] > lim_sup))]

    print(f"Boxplot de {cat_maior_dp}: Q1 = {moeda(q1)}, Q3 = {moeda(q3)}, IQR = {moeda(iqr)}")
    print(f"  Limites (1,5 x IQR): inferior = {moeda(lim_inf)}, superior = {moeda(lim_sup)}")
    print(f"  Outliers encontrados: {len(outliers)}")
    if len(outliers):
        cols = [c for c in ("title", COL_MARCA, COL_PRECO) if c in df.columns]
        print(outliers[cols].sort_values(COL_PRECO, ascending=False).to_string(), "\n")
        outliers.to_csv(PASTA_GRAFICOS / "outliers.csv", index=False)

    fig, ax = plt.subplots(figsize=(10, 6))
    sns.boxplot(x=dados_cat, ax=ax, color="#8FB3D9", width=0.4,
                flierprops=dict(marker="o", markerfacecolor="red", markersize=7))
    if len(outliers):
        # Resume os outliers por tipo de produto (ex.: packs de 12 unidades, leite em pó)
        tipos = outliers["title"].apply(tipo_produto) if "title" in outliers else None
        texto = (f"{len(outliers)} outliers – de {moeda(outliers[COL_PRECO].min())} "
                 f"a {moeda(outliers[COL_PRECO].max())}")
        if tipos is not None:
            texto += "\n" + "\n".join(f"• {t}: {n}" for t, n in tipos.value_counts().items())
        ax.text(0.99, 0.97, texto, transform=ax.transAxes, ha="right", va="top", fontsize=9,
                color="darkred", bbox=dict(boxstyle="round", fc="white", ec="darkred", alpha=0.9))
        if tipos is not None:
            print("Outliers por tipo de produto:")
            print(tipos.value_counts().to_string(), "\n")
    ax.axvline(linha.media, color="green", ls="--", label=f"Média ({moeda(linha.media)})")
    ax.axvline(linha.mediana, color="black", ls="-", label=f"Mediana ({moeda(linha.mediana)})")
    faixa = (f"acima de {moeda(lim_sup)}" if lim_inf < dados_cat.min()
             else f"fora de {moeda(lim_inf)} a {moeda(lim_sup)}")
    ax.set_title(f"Distribuição de preço normal – {cat_maior_dp} (maior desvio padrão)\n"
                 f"{len(outliers)} outlier(s) {faixa} (em vermelho)")
    ax.set_xlabel(f"Preço normal ({MOEDA})"); ax.legend(loc="lower left")
    plt.tight_layout(); plt.savefig(PASTA_GRAFICOS / "2_boxplot_maior_desvio.png", dpi=150); plt.close()

    # 6. Barras: média de desconto por categoria --------------------------
    desc_cat = (df.groupby(COL_CATEGORIA)[COL_DESCONTO]
                  .agg(desconto_medio="mean", pct_com_desconto=lambda x: (x > 0).mean() * 100)
                  .sort_values("desconto_medio", ascending=False))
    print("Média de desconto por categoria (considerando todos os produtos):")
    print(desc_cat.round(1).to_string(), "\n")
    desc_cat.round(2).to_csv(PASTA_GRAFICOS / "desconto_por_categoria.csv")

    fig, ax = plt.subplots(figsize=(11, 6))
    barras = ax.bar(desc_cat.index, desc_cat["desconto_medio"],
                    color=sns.color_palette("viridis", len(desc_cat)))
    ax.bar_label(barras, padding=3, fontsize=9,
                 labels=[f"{moeda(v)}\n({p:.0f}% c/ desconto)"
                         for v, p in zip(desc_cat["desconto_medio"], desc_cat["pct_com_desconto"])])
    ax.set_ylim(0, desc_cat["desconto_medio"].max() * 1.2)
    ax.set_title("Média de desconto por categoria")
    ax.set_xlabel("Categoria"); ax.set_ylabel(f"Desconto médio ({MOEDA})")
    plt.xticks(rotation=30, ha="right"); plt.tight_layout()
    plt.savefig(PASTA_GRAFICOS / "3_barras_desconto_por_categoria.png", dpi=150); plt.close()

    # 7. Mapa interativo (treemap) categoria > marca ----------------------
    # Monta a hierarquia Todas > categoria > marca com a média de desconto real de cada nível
    nos = [("Todas", "", df)]
    for cat, g_cat in df.groupby(COL_CATEGORIA):
        nos.append((cat, "Todas", g_cat))
        for marca, g_marca in g_cat.groupby(COL_MARCA):
            nos.append((f"{cat}/{marca}", cat, g_marca))
    fig = go.Figure(go.Treemap(
        ids=[n[0] for n in nos],
        labels=[n[0].split("/")[-1] for n in nos],
        parents=[n[1] for n in nos],
        values=[len(n[2]) for n in nos],
        branchvalues="total",
        customdata=[n[2][COL_DESCONTO].mean() for n in nos],
        marker=dict(colors=[n[2][COL_DESCONTO].mean() for n in nos], colorscale="YlGnBu",
                    showscale=True, colorbar=dict(title=f"Desconto<br>médio ({MOEDA})")),
        texttemplate="<b>%{label}</b><br>Desc. médio: %{customdata:.0f}",
        hovertemplate="<b>%{label}</b><br>Desconto médio: " + MOEDA + " %{customdata:.0f}"
                      "<br>Qtd. de produtos: %{value}<extra></extra>",
    ))
    fig.update_layout(title="Média de desconto por categoria e marca (tamanho = qtd. de produtos) – clique para expandir",
                      margin=dict(t=60, l=10, r=10, b=10))
    fig.write_html(PASTA_GRAFICOS / "4_mapa_desconto_categoria_marca.html")
    fig.write_image(PASTA_GRAFICOS / "4_mapa_desconto_categoria_marca.png", width=1400, height=800)

    print(f"Gráficos salvos em: {PASTA_GRAFICOS.resolve()}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "dados/MODULO7_PROJETOFINAL_BASE_SUPERMERCADO.csv")
