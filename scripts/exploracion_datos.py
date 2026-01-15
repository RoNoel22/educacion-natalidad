import pandas as pd

RUTA_ARCHIVO = "data/raw/evolucion-unidades-de-servicio-y-matricula-2011_2023.csv"

df = pd.read_csv(RUTA_ARCHIVO)

print("\n==============================")
print("INFORMACIÓN GENERAL")
print("==============================")

print("Cantidad de filas y columnas:")
print(df.shape)

print("\nNombres de las columnas:")
print(list(df.columns))

print("\nTipos de datos:")
print(df.dtypes)

print("\nPrimeras 5 filas:")
print(df.head())
