import pandas as pd
import numpy as np
from pathlib import Path

def crear_resumen_anual():
    """
    Crea el archivo maestro resumen_anual.csv a partir del dataset core
    de evolución de unidades de servicio y matrícula
    """
    
    print("=" * 60)
    print("CREANDO ARCHIVO MAESTRO: resumen_anual.csv")
    print("=" * 60)
    
    # --- PASO 1: Leer el archivo core ---
    print("\n[1/6] Leyendo archivo core...")
    ruta_data = Path('data/raw')
    archivo_core = ruta_data / 'evolucion-unidades-de-servicio-y-matricula-2011_2023.csv'
    
    if not archivo_core.exists():
        print(f"❌ ERROR: No se encuentra el archivo {archivo_core}")
        return None
    
    # Leer el CSV
    df = pd.read_csv(archivo_core)
    
    # Limpiar nombres de columnas (quitar espacios)
    df.columns = df.columns.str.strip()
    
    print(f"✓ Archivo leído: {len(df)} filas")
    print(f"✓ Columnas encontradas: {list(df.columns)}")
    
    # --- PASO 2: Verificar y seleccionar columnas ---
    print("\n[2/6] Seleccionando columnas necesarias...")
    
    # Buscar las columnas (pueden tener variaciones de nombre)
    col_anio = None
    col_unidades = None
    col_matricula = None
    
    for col in df.columns:
        col_lower = col.lower()
        if 'anio' in col_lower or 'año' in col_lower:
            col_anio = col
        elif 'unidades_de_servicio_nivel_inicial' in col_lower:
            col_unidades = col
        elif 'matricula_nivel_inicial' in col_lower:
            col_matricula = col
    
    # Verificar que encontramos todas las columnas
    if not col_anio:
        print("❌ ERROR: No se encuentra columna de año")
        return None
    if not col_unidades:
        print("❌ ERROR: No se encuentra columna de unidades")
        return None
    if not col_matricula:
        print("❌ ERROR: No se encuentra columna de matrícula")
        return None
    
    print(f"✓ Columna año: '{col_anio}'")
    print(f"✓ Columna unidades: '{col_unidades}'")
    print(f"✓ Columna matrícula: '{col_matricula}'")
    
    # Crear dataframe con solo las columnas necesarias
    df_filtrado = df[[col_anio, col_unidades, col_matricula]].copy()
    
    # Renombrar a nombres estándar
    df_filtrado.columns = ['anio', 'unidades', 'matricula']
    
    # --- PASO 3: Agrupar por año ---
    print("\n[3/6] Agrupando datos por año...")
    
    df_agrupado = df_filtrado.groupby('anio').agg({
        'unidades': 'sum',
        'matricula': 'sum'
    }).reset_index()
    
    print(f"✓ Datos agrupados: {len(df_agrupado)} años")
    print(f"  Período: {int(df_agrupado['anio'].min())} - {int(df_agrupado['anio'].max())}")
    
    # --- PASO 4: Calcular deltas ---
    print("\n[4/6] Calculando variaciones interanuales...")
    
    # Ordenar por año
    df_agrupado = df_agrupado.sort_values('anio').reset_index(drop=True)
    
    # Calcular deltas
    df_agrupado['delta_unidades'] = df_agrupado['unidades'].diff()
    df_agrupado['delta_matricula'] = df_agrupado['matricula'].diff()
    
    print(f"✓ Deltas calculados")
    
    # --- PASO 5: Definir presión de cierre ---
    print("\n[5/6] Definiendo presión de cierre...")
    
    def calcular_presion_cierre(row):
        if pd.isna(row['delta_matricula']) or pd.isna(row['delta_unidades']):
            return np.nan
        
        # Matrícula cae Y unidades no caen
        if row['delta_matricula'] < 0 and row['delta_unidades'] >= 0:
            return 1
        else:
            return 0
    
    df_agrupado['presion_cierre'] = df_agrupado.apply(calcular_presion_cierre, axis=1)
    
    casos_presion = df_agrupado['presion_cierre'].sum()
    print(f"✓ Presión de cierre calculada")
    print(f"  Años con presión: {int(casos_presion) if not pd.isna(casos_presion) else 0}")
    
    # --- PASO 6: Guardar ---
    print("\n[6/6] Guardando archivo maestro...")
    
    # Crear carpeta output
    ruta_output = Path('output')
    ruta_output.mkdir(exist_ok=True)
    
    # Guardar
    archivo_salida = ruta_output / 'resumen_anual.csv'
    df_agrupado.to_csv(archivo_salida, index=False)
    
    print(f"\n{'=' * 60}")
    print(f"✅ ARCHIVO MAESTRO CREADO EXITOSAMENTE")
    print(f"{'=' * 60}")
    print(f"📁 Ubicación: {archivo_salida}")
    print(f"📊 Registros: {len(df_agrupado)}")
    print(f"📅 Período: {int(df_agrupado['anio'].min())} - {int(df_agrupado['anio'].max())}")
    
    print(f"\n📋 CONTENIDO COMPLETO DEL ARCHIVO MAESTRO:")
    print(df_agrupado.to_string(index=False))
    
    print(f"\n📈 RESUMEN ESTADÍSTICO:")
    print(df_agrupado[['unidades', 'matricula']].describe())
    
    return df_agrupado

if __name__ == "__main__":
    try:
        df_resultado = crear_resumen_anual()
        
        if df_resultado is not None:
            print("\n" + "=" * 60)
            print("✨ ¡LISTO! Ya tienes tu archivo maestro.")
            print("=" * 60)
            print("\n📂 Próximos pasos:")
            print("  1. Revisar output/resumen_anual.csv")
            print("  2. Usar para entrenar modelo ML")
            print("  3. Generar escenarios futuros")
            print("  4. Cargar a PostgreSQL")
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()