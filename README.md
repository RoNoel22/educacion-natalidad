Análisis Predictivo: Presión de Cierre en Educación Inicial Argentina

Proyecto de análisis de datos que combina Machine Learning, modelado teórico y SQL para predecir presión estructural en el sistema educativo inicial argentino (2011-2026).

Tabla de Contenidos

Resumen del Proyecto
Problema y Objetivos
Datos
Visualizaciones
Metodología
Resultados
Stack Tecnológico
Estructura del Proyecto
Contribuciones
Contacto

Resumen
Este proyecto analiza la presión de cierre en el sistema de educación inicial argentino mediante:

Análisis histórico de 13 años de datos (2011-2023)
Machine Learning para predecir probabilidad de presión
Proyecciones en 3 escenarios de riesgo (2024-2026)
Modelo teórico de capacidad mínima educativa
Dashboard interactivo en Tableau Public

Hallazgos Principales
MétricaValorPérdida histórica máxima512,020 alumnos (2021)Años con presión (2019-2023)3 de 5 años (60%)Riesgo escenario crítico 202641.5% probabilidadAccuracy modelo ML66.67% (validación temporal)

🎓 Problema y Objetivos
Contexto
Argentina enfrenta una caída sostenida de la natalidad desde 2016, lo que impacta directamente en la matrícula del nivel inicial. Esta reducción de la demanda, combinada con una oferta educativa que no se ajusta al mismo ritmo, genera presión estructural sobre las instituciones.
Objetivo General
Medir y proyectar la presión de cierre en el sistema educativo inicial, entendida como la tensión que surge cuando:

La matrícula (demanda) cae
Pero las unidades educativas (oferta) no se reducen proporcionalmente

Objetivos Específicos

✅ Analizar la evolución histórica de matrícula y unidades (2011-2023)
✅ Desarrollar un modelo predictivo de presión de cierre
✅ Proyectar 3 escenarios futuros (2024-2026) con probabilidades de riesgo
✅ Calcular la capacidad teórica mínima del sistema
✅ Visualizar hallazgos en dashboard interactivo

📊 Datos
Dataset Principal (CORE)
Archivo: evolucion-unidades-de-servicio-y-matricula-2011_2023.csv
CampoDescripciónTipoanioAño (2011-2023)Integermunicipio_nombreNombre del municipioStringunidades_de_servicio_nivel_inicialN° de establecimientosFloatmatricula_nivel_inicialMatrícula totalFloat

Registros: 1,763 (municipio × año)
Período: 2011-2023 (13 años)
Fuente: Ministerio de Educación Argentina

Datasets Generados

resumen_anual.csv (Archivo maestro)

13 registros (agregado anual)
Incluye deltas y presión de cierre

predicciones_modelo.csv

Predicciones del modelo ML
Probabilidades por año

escenarios_futuros.csv

9 registros (3 escenarios × 3 años)
Proyecciones 2024-2026

📊 Visualizaciones

Dashboard Interactivo (Tableau Public)

Vista Principal: Evolución y Proyecciones (2011-2026)
- Línea de tiempo histórica 2011-2023
- Proyección de 3 escenarios 2024-2026
- Identificación de años con presión de cierre

![Ver Dashboard Interactivo principal](image.png) 
 [Ver Dashboard Interactivo] ttps://public.tableau.com/views/Anlisisdepresindecierreenelnivelinicial/Dashboard1?:language=es-ES&:sid=&:redirect=auth&:display_count=n&:origin=viz_share_link

 Análisis de Riesgo: Probabilidades por Escenario
- Comparación visual de riesgo (Normal, Malo, Crítico)
- Probabilidades cuantificadas del modelo ML
- Niveles de riesgo por color

![Ver Dashboard Interactivo, análisis de Riesgo: Probabilidades por Escenario](image-1.png) 
 [Ver Dashboard Interactivo] https://public.tableau.com/views/Evolucindematrcula20112023/Probabilidaddepresinporescenario?:language=es-ES&:sid=&:redirect=auth&:display_count=n&:origin=viz_share_link

🔬 Metodología

1. Feature Engineering
Calcule variaciones interanuales (deltas):
pythondelta_unidades = unidades(t) - unidades(t-1)
delta_matricula = matricula(t) - matricula(t-1)

2. Definición de Presión de Cierre (Proxy)
Condición:
pythonpresion_cierre = 1 if (delta_matricula < 0 AND delta_unidades >= 0) else 0
Interpretación: Hay presión cuando la demanda cae pero la oferta no se ajusta.

3. Machine Learning
Algoritmo: Regresión Logística (clasificación binaria)

Variables:
Features (X): delta_unidades, delta_matricula
Target (y): presion_cierre (0 o 1)

Validación Temporal:
Train: 2012-2020 (9 años)
Test: 2021-2023 (3 años)

Métricas:
Train Accuracy: 100%
Test Accuracy: 66.67%

Coeficientes:
delta_matricula: -0.005535  (factor dominante)
delta_unidades:  -0.000007  (impacto mínimo)

Conclusión: La caída de matrícula es el factor para predecir presión.

4. Escenarios Futuros
Proyectamos 3 escenarios basados en percentiles históricos:
EscenarioPercentilInterpretaciónNormalp50Comportamiento mediano/típicoMalop25Peor que 75% de años históricosCríticop10Peor que 90% de años históricos
Para cada año (2024-2026), aplicamos los deltas del percentil correspondiente y predecimos con el modelo ML.

5. Modelo de Capacidad Teórica
Problema detectado: Unidades de servicio ≠ Salas ≠ Capacidad real
Solución: Modelo teórico operativo
Supuestos:

Nivel inicial = 4 edades (2, 3, 4, 5 años)
Establecimiento "sano" = 4 salas mínimas (1 por edad)
Capacidad estándar = 20 alumnos/sala

Fórmula:
Capacidad teórica = N° establecimientos × 4 salas × 20 alumnos

📈 Resultados
Evolución Histórica (2011-2023)

Tendencia general:

2011-2018: Crecimiento sostenido (+110k alumnos/año promedio)
2019: Primera caída significativa (-23k)
2020-2021: Caídas fuertes (posible impacto COVID-19)
2021: Peor año histórico (-512k alumnos, -7.5%)
2022: Rebote parcial (+52k)
2023: Vuelve a caer (-247k)

Presión de cierre:

3 de los últimos 5 años presentaron presión (2019, 2020, 2023)
Matrícula cayó pero unidades siguieron subiendo
Sistema no se ajustó a la demanda

Proyecciones de Matrícula (2024–2026)
Escenario	Probabilidad de presión	Nivel de riesgo	Matrícula estimada 2026
Normal (p50)	10.31%	🟢 Bajo	679,644
Malo (p25)	17.89%	🟡 Medio	638,007
Crítico (p10)	41.46%	🔴 Alto	586,475

Conclusión:
Incluso bajo el escenario normal (p50), la matrícula continúa cayendo hasta 2026, sin evidenciar una recuperación estructural.

Análisis de Capacidad del Sistema (2026)
Escenario	Matrícula	Capacidad teórica	Diferencia	Situación
Crítico (p10)	586,475	559,220	−27,255	Déficit
Malo (p25)	638,007	560,975	−77,032	Déficit
Normal (p50)	679,644	564,350	−115,294	Déficit

Hallazgo:
Todos los escenarios proyectados presentan déficit estructural de capacidad, incluso bajo supuestos moderados

Interpretación:

El problema no aparece solo en el escenario más negativo: incluso en escenarios moderados, la cantidad de chicos sigue siendo menor a la capacidad disponible.

Hoy el sistema de nivel inicial tiene más oferta que demanda, y eso no se corrige solo con el paso del tiempo.

Esto indica que la presión de cierre no es un hecho puntual, sino un efecto sostenido de la baja natalidad y los cambios demográficos.

Stack Tecnológico

Lenguaje principal

Python
Utilizado para el procesamiento de datos históricos, generación de escenarios futuros y análisis del comportamiento de la matrícula en el nivel inicial.

Librerías de análisis y Machine Learning

pandas: Manipulación y análisis de datos
numpy: Cálculos numéricos
scikit-learn: Machine Learning (Regresión Logística)
pathlib: Gestión de archivos

Base de Datos 

SQL (PostgreSQL)
Almacenamiento de datos históricos y proyecciones
Consultas SQL analíticas
Construcción de vistas calculadas, incluyendo capacidad teórica del sistema

Visualización de datos

Tableau Public
Visualización de la evolución histórica de la matrícula (2011–2023)
Análisis de presión de cierre histórica
Proyección de escenarios futuros (2024–2026)
Dashboard final integrando contexto demográfico y resultados analíticos

📁 Estructura del Proyecto
educacion_natalidad/
│
├── data/
│   └── raw/
│       ├── evolucion-unidades-de-servicio-y-matricula-2011_2023.csv
│       ├── AEECBA-004-EAH-TasaAsistePob3y+SexoZonaComuna.xlsx
│       └── AEECBA-007-EAH-TasaAsiste3a5SexoZona.xlsx
│
├── output/
│   ├── resumen_anual.csv              # Archivo maestro generado
│   ├── predicciones_modelo.csv        # Predicciones ML
│   └── escenarios_futuros.csv         # Proyecciones 2024-2026
│
├── sql/
│   ├── schema.sql                     # Esquema de base de datos
│   └── queries_analiticas.sql         # Queries SQL documentadas
│
├── images/
│   ├── dashboard_principal.png        # Capturas del dashboard
│   └── evolucion_historica.png
│
├── crear_maestro.py                   # Script 1: Genera archivo maestro
├── modelo_presion_cierre.py           # Script 2: Entrena modelo ML
├── escenarios_futuros.py              # Script 3: Genera proyecciones
│
├── README.md                          # Este archivo
├── METHODOLOGY.md                     # Metodología detallada
├── requirements.txt                   # Dependencias Python
└── .gitignore

La estructura del proyecto refleja el flujo completo de análisis:
datos crudos → procesamiento → modelado → escenarios → visualización.


🎓 Aprendizajes y Desafíos

Problema detectado: Unidades ≠ Salas ≠ Capacidad

Solución: Crear modelo teórico operativo con supuestos claros

Validación temporal: No usar split aleatorio en series de tiempo

Solución: Train/test por corte temporal (2020 como división)

Datos limitados: Solo 13 años de historia

Solución: Usar percentiles históricos para escenarios

Habilidades Desarrolladas
✅ Análisis de series temporales
✅ Feature engineering (deltas interanuales)
✅ Machine Learning con validación temporal
✅ Modelado teórico en análisis de datos
✅ Diseño de base de datos SQL
✅ Visualización de datos (Tableau)
✅ Documentación técnica

👤 Contacto
Rocío Noelia Herrera
Programadora / Analista de datos 
📍 Argentina

🔗 LinkedIn: https://www.linkedin.com/in/roc%C3%ADo-noel/  
🔗 Portfolio: https://portafoliorocionoel.netlify.app/

🙏 Agradecimientos

Ministerio de Educación de la Nación Argentina por la disponibilidad de datos
públicos que hicieron posible este análisis


📚 Referencias y Documentación Adicional

Metodología Detallada
Diccionario de Datos
Queries SQL Analíticas
Insights y Hallazgos

<div align="center">
Proyecto desarrollado con foco en análisis, criterio metodológico
y visualización clara de datos.
</div>