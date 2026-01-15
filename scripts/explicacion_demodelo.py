import pandas as pd
from sklearn.linear_model import LogisticRegression
import numpy as np

RUTA = "data/raw/evolucion-unidades-de-servicio-y-matricula-2011_2023.csv"
df = pd.read_csv(RUTA)

df = df.dropna(subset=["anio"])
df["anio"] = df["anio"].astype(int)

df["unidades"] = df["unidades_de_servicio_nivel_inicial*"].fillna(0)
df["matricula"] = df["matricula_nivel_inicial"].fillna(0)

resumen = (
    df.groupby("anio", as_index=False)
      .agg(unidades=("unidades", "sum"),
           matricula=("matricula", "sum"))
      .sort_values("anio")
)

resumen["delta_unidades"] = resumen["unidades"].diff()
resumen["delta_matricula"] = resumen["matricula"].diff()

resumen["presion_cierre"] = (
    (resumen["delta_matricula"] < 0) &
    (resumen["delta_unidades"] >= 0)
).astype(int)

resumen = resumen.dropna()

X = resumen[["delta_unidades", "delta_matricula"]]
y = resumen["presion_cierre"]

# ENTRENAR MODELO
model = LogisticRegression()
model.fit(X, y)

# EXPLICABILIDAD
coef = pd.DataFrame({
    "variable": X.columns,
    "coeficiente": model.coef_[0],
})

coef["impacto_abs"] = coef["coeficiente"].abs()
coef = coef.sort_values("impacto_abs", ascending=False)

print("\nIMPORTANCIA DE VARIABLES (modelo logístico):")
print(coef)

print("\nINTERPRETACIÓN:")
for _, r in coef.iterrows():
    sentido = "AUMENTA" if r["coeficiente"] > 0 else "DISMINUYE"
    print(f"- {r['variable']}: {sentido} la probabilidad de presión de cierre")
