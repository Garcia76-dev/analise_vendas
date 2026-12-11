"""Gera uma base FICTÍCIA só para testar o código (não use na entrega)."""
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
catalogo = {
    "Eletrônicos": (["Samsung", "LG", "Sony", "Philips"], 1500, 900),
    "Informática": (["Dell", "Lenovo", "HP", "Acer"], 2500, 1200),
    "Moda": (["Nike", "Adidas", "Puma", "Hering"], 180, 60),
    "Casa": (["Tramontina", "Electrolux", "Arno", "Mondial"], 300, 150),
    "Beleza": (["Natura", "O Boticário", "Avon", "Eudora"], 90, 35),
    "Esportes": (["Nike", "Adidas", "Mizuno", "Asics"], 250, 110),
}
linhas = []
for cat, (marcas, media, dp) in catalogo.items():
    n = rng.integers(80, 150)
    precos = np.abs(rng.lognormal(np.log(media), dp / media, n)).round(2)
    for p in precos:
        linhas.append({"categoria": cat, "marca": rng.choice(marcas), "preco_normal": p,
                       "desconto": round(float(rng.uniform(0, 40)), 1)})
pd.DataFrame(linhas).to_csv("dados/vendas_exemplo.csv", index=False)
print("dados/vendas_exemplo.csv gerado")
