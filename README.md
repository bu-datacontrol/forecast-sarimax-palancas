# Forecast de ventas con SARIMAX y palancas de negocio

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/bu-datacontrol/forecast-sarimax-palancas/blob/main/forecast_sarimax_palancas.ipynb)

Proyecto de forecasting para **planificación comercial**: proyectar 12 meses de ventas explicando qué las mueve (marketing, promociones, precio y actividad económica), para planificar con escenarios, medir la sensibilidad de cada palanca y estimar la probabilidad de cumplir metas.

> **Datos sintéticos con efectos conocidos.** El dataset se generó con efectos definidos (por ejemplo, un mes con promoción suma 60 unidades). Eso permite comprobar si el modelo **recupera los efectos verdaderos**, una validación que con datos reales no es posible. El dataset no se incluye en el repositorio.

![Análisis exploratorio](images/00_exploratorio.png)

## Resultados principales

| | |
|---|---|
| **Modelo** | SARIMAX(0,0,1)(2,1,0,12) con 4 variables exógenas |
| **Error de forecast (backtesting, 24 meses)** | MAPE de **1,9%**, contra 4,5% sin palancas |
| **Efectos de las palancas** | Los 4 efectos verdaderos quedan dentro del IC 95% estimado |
| **Forecast 2025** | ~13.650 unidades (+1,8% sobre 2024); de −2,5% a +3,3% según las palancas |
| **Meta +5% sobre el base** | Probabilidad prácticamente nula; ni el escenario agresivo la alcanza |

## Lo que el modelo responde para el negocio

| Palanca | Efecto estimado | Efecto verdadero |
|---|---:|---:|
| Un mes con promoción | +59,8 u | +60 |
| +1 unidad de inversión en marketing | +0,68 u | +0,60 |
| +1 punto de índice de precio | −7,6 u | −6,0 |
| +1 punto de IMACEC | +7,8 u | +8,0 |

Con estos efectos, la brecha hacia una meta se traduce en costo. Llegar a +5% sobre el base exigiría **+42% de inversión en marketing** o **más de 11 meses adicionales de promoción**. La discusión deja de ser "¿es alcanzable?" y pasa a ser "¿cuánto cuesta y vale la pena?".

![Escenarios de palancas](images/03_escenarios_palancas.png)

## Decisiones clave de modelado

**1. Diferenciación estacional forzada.** AutoARIMA sin restricciones eligió D = 0, pero estimó un AR estacional de 1,003: una raíz unitaria estacional disfrazada. Con D = 1 los coeficientes se estabilizaron y el error fuera de muestra cayó de 13,1% a 1,9%.

**2. Correlación en niveles vs en variaciones.** El IMACEC tiene una correlación de 0,55 con las ventas en niveles, pero de 0,09 en variaciones mensuales: la tendencia común infla la correlación. Promo muestra lo contrario, porque la estacionalidad tapa su efecto en niveles.

![Correlación](images/01_correlacion_niveles_vs_variaciones.png)

**3. Validación honesta.** El backtesting tiene dos orígenes (2023 y 2024, 12 meses cada uno) y se compara contra el mismo modelo sin palancas, contra *naïve* estacional y contra la versión descartada:

| Modelo | MAPE % | RMSE |
|---|---:|---:|
| **SARIMAX con palancas (elegido)** | **1,93** | **24** |
| SARIMAX sin D (AutoARIMA libre, descartado) | 13,13 | 620 |
| SARIMA sin palancas | 4,51 | 59 |
| Naïve estacional | 4,54 | 61 |

![Backtesting](images/02_backtesting.png)

**4. Riesgo con la dinámica del modelo.** El Monte Carlo usa `simulate` del propio SARIMAX, así que un mes malo arrastra a los siguientes. Es más realista que sumar ruido independiente mes a mes.

![Monte Carlo](images/04_monte_carlo_fan_chart.png)

![Curva de riesgo](images/05_curva_riesgo_meta_anual.png)

## Pipeline

| Fase | Contenido |
|---|---|
| 0 | Configuración y arquitectura de variables (controlables vs externas), con una única fuente de verdad |
| 1 | Auditoría estructural, análisis exploratorio y detección de shocks con z-score local |
| 2 | ADF por transformación, descomposición estacional y fuerza estacional |
| 3 | Correlación en niveles vs en variaciones, VIF y rezagos |
| 4 | ACF/PACF y AutoARIMA en dos pasos (libre → D = 1 justificado) |
| 5 | Entrenamiento e interpretación de coeficientes contra los efectos verdaderos |
| 6 | Ljung-Box, Jarque-Bera y ARCH sobre los residuos, descartando el período de arranque |
| 7 | Backtesting con 2 orígenes contra 3 modelos de referencia |
| 8 | Forecast 2025 con supuestos explícitos, escenarios de palancas y sensibilidad |
| 9 | Monte Carlo, percentiles P10/P50/P90, probabilidad de cumplir metas y brecha traducida a palancas |
| 10 | Exportación de escenarios y metadata de gobernanza a CSV para Power BI |

## Limitaciones

- Datos generados con un modelo lineal: es el escenario ideal para SARIMAX. Con datos reales los efectos pueden ser no lineales, retardados o interactuar entre sí.
- El backtesting usa los valores reales de las exógenas. Para el IMACEC eso supone conocer el entorno futuro, así que el error real será mayor.
- El orden del modelo se eligió con toda la muestra, lo que da una pequeña ventaja al backtesting.
- El Monte Carlo no incluye la incertidumbre de las exógenas ni de los coeficientes, así que el riesgo real es mayor que el que muestran las bandas.

## Cómo ejecutarlo

**En Colab:** botón *Open in Colab* → `!pip install pmdarima` → subir el CSV a `data/` (o ajustar `DATA_PATH`) → *Ejecutar todas*.

**En local:**
```bash
pip install -r requirements.txt
jupyter notebook forecast_sarimax_palancas.ipynb
```
El CSV esperado tiene las columnas `Fecha` (fin de mes), `Valor`, `marketing`, `promo`, `precio` e `imacec`.

**Stack:** Python · statsmodels · pmdarima · pandas · NumPy · SciPy · Matplotlib · Seaborn · Plotly
