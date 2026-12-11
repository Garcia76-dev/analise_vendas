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


def moeda(valor: float) -> str:
    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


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
    return df.dropna(subset=[COL_CATEGORIA, COL_PRECO])


def main(caminho: str) -> None:
    # 1. Carregar ---------------------------------------------------------
    df = carregar_base(caminho)
    print(f"Base carregada: {len(df)} linhas, {df[COL_CATEGORIA].nunique()} categorias\n")

    # 2. Média e mediana por categoria ------------------------------------
    estat = (df.groupby(COL_CATEGORIA)[COL_PRECO]
               .agg(media="mean", mediana="median", desvio_padrao="std", qtd="count")
               .sort_values("media", ascending=False))

    # Referência: mediana geral do preco_normal (todas as vendas)
    mediana_geral = df[COL_PRECO].median()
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
    estat[["media", "mediana"]].plot(kind="bar", ax=ax, color=["#4C72B0", "#DD8452"])
    ax.axhline(mediana_geral, color="red", ls="--", label=f"Mediana geral ({moeda(mediana_geral)})")
    ax.set_title("Média e mediana de preço normal por categoria")
    ax.set_xlabel("Categoria"); ax.set_ylabel("Preço normal (R$)")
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
    dados_cat = df.loc[df[COL_CATEGORIA] == cat_maior_dp, COL_PRECO]
    q1, q3 = dados_cat.quantile([0.25, 0.75])
    iqr = q3 - q1
    lim_inf, lim_sup = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    outliers = df[(df[COL_CATEGORIA] == cat_maior_dp)
                  & ((df[COL_PRECO] < lim_inf) | (df[COL_PRECO] > lim_sup))]

    print(f"Boxplot de {cat_maior_dp}: Q1 = {moeda(q1)}, Q3 = {moeda(q3)}, IQR = {moeda(iqr)}")
    print(f"  Limites (1,5 x IQR): inferior = {moeda(lim_inf)}, superior = {moeda(lim_sup)}")
    print(f"  Outliers encontrados: {len(outliers)}")
    if len(outliers):
        cols = [c for c in (COL_MARCA, COL_PRECO, COL_DESCONTO) if c in df.columns]
        print(outliers[cols].sort_values(COL_PRECO, ascending=False).to_string(), "\n")
        outliers.to_csv(PASTA_GRAFICOS / "outliers.csv", index=False)

    fig, ax = plt.subplots(figsize=(10, 6))
    sns.boxplot(x=dados_cat, ax=ax, color="#8FB3D9", width=0.4,
                flierprops=dict(marker="o", markerfacecolor="red", markersize=7))
    if len(outliers):
        lista = outliers.sort_values(COL_PRECO, ascending=False).head(15)
        texto = "Outliers:\n" + "\n".join(
            f"{moeda(r[COL_PRECO])}" + (f"  ({r[COL_MARCA]})" if COL_MARCA in df.columns else "")
            for _, r in lista.iterrows())
        if len(outliers) > 15:
            texto += f"\n... e mais {len(outliers) - 15}"
        ax.text(0.99, 0.97, texto, transform=ax.transAxes, ha="right", va="top", fontsize=8,
                color="darkred", bbox=dict(boxstyle="round", fc="white", ec="darkred", alpha=0.9))
    ax.axvline(linha.media, color="green", ls="--", label=f"Média ({moeda(linha.media)})")
    ax.axvline(linha.mediana, color="black", ls="-", label=f"Mediana ({moeda(linha.mediana)})")
    faixa = (f"acima de {moeda(lim_sup)}" if lim_inf < dados_cat.min()
             else f"fora de {moeda(lim_inf)} a {moeda(lim_sup)}")
    ax.set_title(f"Distribuição de preço normal – {cat_maior_dp} (maior desvio padrão)\n"
                 f"{len(outliers)} outlier(s) {faixa} (em vermelho)")
    ax.set_xlabel("Preço normal (R$)"); ax.legend(loc="lower left")
    plt.tight_layout(); plt.savefig(PASTA_GRAFICOS / "2_boxplot_maior_desvio.png", dpi=150); plt.close()

    # 6. Barras: média de desconto por categoria --------------------------
    desc_cat = df.groupby(COL_CATEGORIA)[COL_DESCONTO].mean().sort_values(ascending=False)
    print("Média de desconto por categoria:")
    print(desc_cat.round(2).to_string(), "\n")

    fig, ax = plt.subplots(figsize=(11, 6))
    barras = ax.bar(desc_cat.index, desc_cat.values, color=sns.color_palette("viridis", len(desc_cat)))
    ax.bar_label(barras, fmt="%.1f", padding=3)
    ax.set_title("Média de desconto por categoria")
    ax.set_xlabel("Categoria"); ax.set_ylabel("Desconto médio")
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
        marker=dict(colors=[n[2][COL_DESCONTO].mean() for n in nos], colorscale="RdYlGn",
                    showscale=True, colorbar=dict(title="Desconto<br>médio")),
        texttemplate="<b>%{label}</b><br>Desconto médio: %{customdata:.1f}",
        hovertemplate="<b>%{label}</b><br>Desconto médio: %{customdata:.2f}"
                      "<br>Qtd. de vendas: %{value}<extra></extra>",
    ))
    fig.update_layout(title="Média de desconto por categoria e marca (tamanho = qtd. de vendas)",
                      margin=dict(t=60, l=10, r=10, b=10))
    fig.write_html(PASTA_GRAFICOS / "4_mapa_desconto_categoria_marca.html")
    fig.write_image(PASTA_GRAFICOS / "4_mapa_desconto_categoria_marca.png", width=1400, height=800)

    print(f"Gráficos salvos em: {PASTA_GRAFICOS.resolve()}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "dados/vendas.csv")
