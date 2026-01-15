DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "dbname": "postgres",
    "user": "postgres",
    "password": "postgres123"
}
print("🔥 ARRANQUÉ cargar_postgres.py")

from pathlib import Path
import pandas as pd
import psycopg2

print("🔥 ARRANQUÉ cargar_postgres.py")

DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "dbname": "postgres",        # si tu DB se llama distinto, cámbialo
    "user": "postgres",
    "password": "postgres123"
}

BASE_DIR = Path(__file__).resolve().parents[2]
OUT_DIR = BASE_DIR / "output"

PATH_RESUMEN = OUT_DIR / "resumen_anual.csv"
PATH_ESCENARIOS = OUT_DIR / "escenarios_futuros.csv"

print("📂 Leyendo CSVs desde:", OUT_DIR)
print(" -", PATH_RESUMEN)
print(" -", PATH_ESCENARIOS)

df_resumen = pd.read_csv(PATH_RESUMEN)
df_esc = pd.read_csv(PATH_ESCENARIOS)

print("✅ CSV resumen_anual filas:", len(df_resumen))
print("✅ CSV escenarios_futuros filas:", len(df_esc))

print("🔌 Conectando a PostgreSQL...")
conn = psycopg2.connect(**DB_CONFIG)
cur = conn.cursor()
print("✅ Conectado.")

cur.execute("TRUNCATE TABLE public.resumen_anual;")
cur.execute("TRUNCATE TABLE public.escenarios_futuros;")
print("🧹 Tablas truncadas.")

for _, row in df_resumen.iterrows():
    cur.execute(
        """
        INSERT INTO public.resumen_anual
        (anio, unidades, matricula, delta_unidades, delta_matricula, presion_cierre)
        VALUES (%s, %s, %s, %s, %s, %s)
        """,
        (
            int(row["anio"]),
            int(row["unidades"]),
            int(row["matricula"]),
            None if pd.isna(row["delta_unidades"]) else int(row["delta_unidades"]),
            None if pd.isna(row["delta_matricula"]) else int(row["delta_matricula"]),
            bool(row["presion_cierre"]) if not pd.isna(row["presion_cierre"]) else None,
        )
    )

print("✅ resumen_anual cargado.")

for _, row in df_esc.iterrows():
    cur.execute(
        """
        INSERT INTO public.escenarios_futuros
        (anio, escenario, prob_presion_cierre)
        VALUES (%s, %s, %s)
        """,
        (
            int(row["anio"]),
            str(row["escenario"]),
            float(row["prob_presion_cierre"]),
        )
    )

print("✅ escenarios_futuros cargado.")

conn.commit()
cur.close()
conn.close()

print("🎉 CARGA COMPLETA.")

DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "dbname": "educacion_natalidad",  # 👈 SIN espacio
    "user": "postgres",
    "password": "postgres123"
}




