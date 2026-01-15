import pandas as pd
import numpy as np
from pathlib import Path
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
import warnings
warnings.filterwarnings('ignore')

def entrenar_modelo():
    """
    Entrena un modelo de regresión logística para predecir presión de cierre
    usando validación temporal correcta
    """
    
    print("=" * 60)
    print("MODELO DE PRESIÓN DE CIERRE - REGRESIÓN LOGÍSTICA")
    print("=" * 60)
    
    # --- Cargar datos ---
    print("\n[1/6] Cargando archivo maestro...")
    ruta_output = Path('output')
    archivo_maestro = ruta_output / 'resumen_anual.csv'
    
    if not archivo_maestro.exists():
        print(f"ERROR: No se encuentra {archivo_maestro}")
        print("Ejecuta primero crear_maestro.py")
        return None
    
    df = pd.read_csv(archivo_maestro)
    print(f"✓ Datos cargados: {len(df)} años ({df['anio'].min()}-{df['anio'].max()})")
    
    # --- Preparar datos ---
    print("\n[2/6] Preparando datos para el modelo...")
    
    # Eliminar el primer año (2011) que tiene NaN en los deltas
    df_modelo = df.dropna(subset=['delta_unidades', 'delta_matricula', 'presion_cierre']).copy()
    
    print(f"✓ Datos válidos: {len(df_modelo)} años (excluido 2011 por falta de deltas)")
    print(f"  Período: {int(df_modelo['anio'].min())}-{int(df_modelo['anio'].max())}")
    
    # Definir features (X) y target (y)
    X = df_modelo[['delta_unidades', 'delta_matricula']].values
    y = df_modelo['presion_cierre'].values
    
    print(f"\n📊 Variables del modelo:")
    print(f"  Features (X): delta_unidades, delta_matricula")
    print(f"  Target (y): presion_cierre")
    print(f"  Total observaciones: {len(X)}")
    
    # --- Split temporal (CORRECTO para series de tiempo) ---
    print("\n[3/6] División temporal de datos...")
    
    # Train: hasta 2020
    # Test: 2021-2023
    train_mask = df_modelo['anio'] <= 2020
    test_mask = df_modelo['anio'] > 2020
    
    X_train = X[train_mask]
    y_train = y[train_mask]
    X_test = X[test_mask]
    y_test = y[test_mask]
    
    años_train = df_modelo[train_mask]['anio'].values
    años_test = df_modelo[test_mask]['anio'].values
    
    print(f"✓ Split temporal realizado:")
    print(f"  Train: {len(X_train)} años ({int(años_train.min())}-{int(años_train.max())})")
    print(f"  Test:  {len(X_test)} años ({int(años_test.min())}-{int(años_test.max())})")
    
    print(f"\n  Distribución de presión de cierre:")
    print(f"    Train - Sin presión: {int((y_train == 0).sum())}, Con presión: {int((y_train == 1).sum())}")
    print(f"    Test  - Sin presión: {int((y_test == 0).sum())}, Con presión: {int((y_test == 1).sum())}")
    
    # --- Entrenar modelo ---
    print("\n[4/6] Entrenando modelo de regresión logística...")
    
    modelo = LogisticRegression(random_state=42, max_iter=1000)
    modelo.fit(X_train, y_train)
    
    print(f"✓ Modelo entrenado exitosamente")
    
    # --- Evaluar modelo ---
    print("\n[5/6] Evaluando modelo...")
    
    # Predicciones
    y_train_pred = modelo.predict(X_train)
    y_test_pred = modelo.predict(X_test)
    
    # Métricas en train
    train_accuracy = accuracy_score(y_train, y_train_pred)
    print(f"\n📈 Métricas en TRAIN (2012-2020):")
    print(f"  Accuracy: {train_accuracy:.2%}")
    
    # Métricas en test
    test_accuracy = accuracy_score(y_test, y_test_pred)
    print(f"\n📈 Métricas en TEST (2021-2023):")
    print(f"  Accuracy: {test_accuracy:.2%}")
    
    print(f"\n  Matriz de confusión (Test):")
    cm = confusion_matrix(y_test, y_test_pred)
    print(f"    {cm}")
    print(f"    [[TN  FP]")
    print(f"     [FN  TP]]")
    
    if len(np.unique(y_test)) > 1:
        print(f"\n  Reporte detallado (Test):")
        print(classification_report(y_test, y_test_pred, 
                                    target_names=['Sin presión', 'Con presión'],
                                    zero_division=0))
    
    # --- Interpretar coeficientes ---
    print("\n[6/6] Interpretación del modelo...")
    
    coef_unidades = modelo.coef_[0][0]
    coef_matricula = modelo.coef_[0][1]
    intercepto = modelo.intercept_[0]
    
    print(f"\n🧠 Coeficientes del modelo:")
    print(f"  Intercepto: {intercepto:.4f}")
    print(f"  delta_unidades: {coef_unidades:.6f}")
    print(f"  delta_matricula: {coef_matricula:.6f}")
    
    print(f"\n💡 Interpretación:")
    if coef_unidades > 0:
        print(f"  ✓ delta_unidades (+): Cuando aumentan las unidades → ↑ probabilidad de presión")
    else:
        print(f"  ✓ delta_unidades (-): Cuando aumentan las unidades → ↓ probabilidad de presión")
    
    if coef_matricula > 0:
        print(f"  ✓ delta_matricula (+): Cuando aumenta matrícula → ↑ probabilidad de presión")
    else:
        print(f"  ✓ delta_matricula (-): Cuando aumenta matrícula → ↓ probabilidad de presión")
    
    print(f"\n Conclusión:")
    print(f"  La presión de cierre ocurre cuando:")
    print(f"    - La matrícula CAE (delta_matricula < 0)")
    print(f"    - Las unidades NO caen o suben (delta_unidades >= 0)")
    print(f"  → Resultado: más oferta pero menos demanda = PRESIÓN DE CIERRE")
    
    print(f"\n💾 Guardando resultados del modelo...")
    
    resultados = {
        'años_train': [int(años_train.min()), int(años_train.max())],
        'años_test': [int(años_test.min()), int(años_test.max())],
        'train_accuracy': train_accuracy,
        'test_accuracy': test_accuracy,
        'coef_unidades': coef_unidades,
        'coef_matricula': coef_matricula,
        'intercepto': intercepto
    }
    
    # Guardar predicciones en un CSV
    df_predicciones = df_modelo.copy()
    df_predicciones['prediccion'] = modelo.predict(X)
    df_predicciones['probabilidad_presion'] = modelo.predict_proba(X)[:, 1]
    
    archivo_pred = ruta_output / 'predicciones_modelo.csv'
    df_predicciones.to_csv(archivo_pred, index=False)
    
    print(f"  ✓ Predicciones guardadas en: {archivo_pred}")
    
    print(f"\n{'=' * 60}")
    print(f"MODELO ENTRENADO Y EVALUADO EXITOSAMENTE")
    print(f"{'=' * 60}")
    
    return modelo, df_modelo, resultados

if __name__ == "__main__":
    modelo, datos, resultados = entrenar_modelo()
    
    if modelo is not None:
        print("\n" + "=" * 60)
        print("¡MODELO LISTO!")
        print("=" * 60)
        print("\n Próximos pasos:")
        print("  1. Revisar output/predicciones_modelo.csv")
        print("  2. Crear escenarios futuros (2024-2026)")
        print("  3. Cargar todo a PostgreSQL")