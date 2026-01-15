import pandas as pd
import numpy as np
from pathlib import Path
from sklearn.linear_model import LogisticRegression
import warnings
warnings.filterwarnings('ignore')

def generar_escenarios_futuros():
    """
    Genera escenarios futuros (2024-2026) usando percentiles históricos
    y predice probabilidad de presión de cierre con el modelo entrenado
    """
    
    print("=" * 60)
    print("GENERACIÓN DE ESCENARIOS FUTUROS 2024-2026")
    print("=" * 60)
    
    # --- PASO 1: Cargar datos históricos ---
    print("\n[1/6] Cargando datos históricos...")
    ruta_output = Path('output')
    archivo_maestro = ruta_output / 'resumen_anual.csv'
    
    if not archivo_maestro.exists():
        print(f"❌ ERROR: No se encuentra {archivo_maestro}")
        return None
    
    df = pd.read_csv(archivo_maestro)
    print(f"✓ Datos cargados: {len(df)} años ({int(df['anio'].min())}-{int(df['anio'].max())})")
    
    # --- PASO 2: Calcular percentiles históricos ---
    print("\n[2/6] Calculando percentiles históricos de deltas...")
    
    # Eliminar NaN (año 2011)
    df_validos = df.dropna(subset=['delta_unidades', 'delta_matricula'])
    
    # Calcular percentiles de las variaciones históricas
    percentiles = [10, 25, 50]  # Crítico, Malo, Normal
    
    stats_deltas = {}
    for p in percentiles:
        stats_deltas[p] = {
            'delta_unidades': np.percentile(df_validos['delta_unidades'], p),
            'delta_matricula': np.percentile(df_validos['delta_matricula'], p)
        }
    
    print(f"✓ Percentiles calculados:")
    print(f"\n  📊 Distribución histórica de deltas:")
    print(f"\n  delta_unidades:")
    print(f"    p10 (Crítico): {stats_deltas[10]['delta_unidades']:.1f}")
    print(f"    p25 (Malo):    {stats_deltas[25]['delta_unidades']:.1f}")
    print(f"    p50 (Normal):  {stats_deltas[50]['delta_unidades']:.1f}")
    
    print(f"\n  delta_matricula:")
    print(f"    p10 (Crítico): {stats_deltas[10]['delta_matricula']:.1f}")
    print(f"    p25 (Malo):    {stats_deltas[25]['delta_matricula']:.1f}")
    print(f"    p50 (Normal):  {stats_deltas[50]['delta_matricula']:.1f}")
    
    # --- PASO 3: Reentrenar modelo con todos los datos ---
    print("\n[3/6] Reentrenando modelo con datos completos...")
    
    # Preparar datos para el modelo
    df_modelo = df.dropna(subset=['delta_unidades', 'delta_matricula', 'presion_cierre'])
    X = df_modelo[['delta_unidades', 'delta_matricula']].values
    y = df_modelo['presion_cierre'].values
    
    # Entrenar modelo con TODOS los datos (2012-2023)
    modelo = LogisticRegression(random_state=42, max_iter=1000)
    modelo.fit(X, y)
    
    print(f"✓ Modelo reentrenado con {len(X)} observaciones (2012-2023)")
    
    # --- PASO 4: Obtener valores base (último año conocido: 2023) ---
    print("\n[4/6] Obteniendo valores base del año 2023...")
    
    ultimo_año = df[df['anio'] == 2023].iloc[0]
    unidades_base = ultimo_año['unidades']
    matricula_base = ultimo_año['matricula']
    
    print(f"✓ Valores base (2023):")
    print(f"  Unidades: {unidades_base:.0f}")
    print(f"  Matrícula: {matricula_base:.0f}")
    
    # --- PASO 5: Generar escenarios ---
    print("\n[5/6] Generando escenarios futuros...")
    
    años_futuros = [2024, 2025, 2026]
    escenarios_nombres = {
        50: 'Normal (p50)',
        25: 'Malo (p25)',
        10: 'Crítico (p10)'
    }
    
    resultados = []
    
    for percentil in [50, 25, 10]:
        print(f"\n  📈 Escenario: {escenarios_nombres[percentil]}")
        
        # Valores iniciales
        unidades_actual = unidades_base
        matricula_actual = matricula_base
        
        for año in años_futuros:
            # Aplicar deltas del percentil
            delta_u = stats_deltas[percentil]['delta_unidades']
            delta_m = stats_deltas[percentil]['delta_matricula']
            
            # Calcular nuevos valores
            unidades_nueva = unidades_actual + delta_u
            matricula_nueva = matricula_actual + delta_m
            
            # Predecir probabilidad de presión
            X_pred = np.array([[delta_u, delta_m]])
            prob_presion = modelo.predict_proba(X_pred)[0][1]
            pred_presion = modelo.predict(X_pred)[0]
            
            # Guardar resultado
            resultados.append({
                'escenario': escenarios_nombres[percentil],
                'percentil': percentil,
                'anio': año,
                'unidades': unidades_nueva,
                'matricula': matricula_nueva,
                'delta_unidades': delta_u,
                'delta_matricula': delta_m,
                'probabilidad_presion': prob_presion,
                'presion_cierre_pred': int(pred_presion)
            })
            
            print(f"    {año}: Prob. presión = {prob_presion:.2%}, Unidades = {unidades_nueva:.0f}, Matrícula = {matricula_nueva:.0f}")
            
            # Actualizar para siguiente año
            unidades_actual = unidades_nueva
            matricula_actual = matricula_nueva
    
    # --- PASO 6: Guardar resultados ---
    print("\n[6/6] Guardando escenarios...")
    
    df_escenarios = pd.DataFrame(resultados)
    
    archivo_salida = ruta_output / 'escenarios_futuros.csv'
    df_escenarios.to_csv(archivo_salida, index=False)
    
    print(f"\n{'=' * 60}")
    print(f"✅ ESCENARIOS FUTUROS GENERADOS EXITOSAMENTE")
    print(f"{'=' * 60}")
    print(f"📁 Ubicación: {archivo_salida}")
    print(f"📊 Total escenarios: {len(df_escenarios)} registros")
    
    print(f"\n📋 RESUMEN DE ESCENARIOS:")
    print("\n" + df_escenarios.to_string(index=False))
    
    print(f"\n🎯 ANÁLISIS DE RIESGO POR ESCENARIO:")
    for percentil in [50, 25, 10]:
        nombre = escenarios_nombres[percentil]
        df_esc = df_escenarios[df_escenarios['percentil'] == percentil]
        prob_promedio = df_esc['probabilidad_presion'].mean()
        años_con_presion = df_esc['presion_cierre_pred'].sum()
        
        print(f"\n  {nombre}:")
        print(f"    Probabilidad promedio de presión: {prob_promedio:.2%}")
        print(f"    Años con presión predicha: {int(años_con_presion)}/3")
        
        if prob_promedio > 0.7:
            print(f"    ⚠️  RIESGO ALTO")
        elif prob_promedio > 0.4:
            print(f"    ⚠️  RIESGO MEDIO")
        else:
            print(f"    ✓  RIESGO BAJO")
    
    return df_escenarios

if __name__ == "__main__":
    df_escenarios = generar_escenarios_futuros()
    
    if df_escenarios is not None:
        print("\n" + "=" * 60)
        print("✨ ¡ESCENARIOS LISTOS!")
        print("=" * 60)
        print("\n📂 Próximo paso:")
        print("  Cargar datos a PostgreSQL (crear_maestro.csv + escenarios_futuros.csv)")