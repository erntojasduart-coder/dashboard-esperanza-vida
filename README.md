# ¿Cuánto viven las personas en el mundo y de qué depende?

Dashboard interactivo en Streamlit sobre la esperanza de vida en 183 países entre 2000 y 2015.
Proyecto de la **Tarea 4 – Comunicación de resultados mediante dashboard interactivo** del curso
*Programación para el análisis de datos* (UNAD).

**Dashboard publicado:** https://esperanza-vida-dashboard-t4.streamlit.app/

## Descripción del proyecto

Este proyecto convierte el análisis exploratorio de datos (EDA) de la Tarea 3 en una aplicación web que cualquier
persona, sin conocimientos de estadística, puede explorar. El análisis busca responder qué variables se relacionan
con la esperanza de vida de un país y si la diferencia entre países desarrollados y en desarrollo se está cerrando.

Se usó el conjunto de datos *Life Expectancy (WHO)*, publicado en Kaggle con información del Observatorio Global de
Salud de la OMS y de las Naciones Unidas. Contiene 2.938 registros país-año con 22 variables de mortalidad,
vacunación, gasto en salud, educación e ingreso. Se eligió porque mezcla variables numéricas y categóricas, tiene
evolución en el tiempo y presenta datos faltantes reales.

El dashboard permite filtrar por tipo de país, años y esperanza de vida; muestra métricas y una tabla de datos, cinco
visualizaciones, el resultado de la prueba estadística de la Tarea 3 explicado en lenguaje claro y una narrativa
de hallazgos para público no técnico.

![Dashboard](imagenes/dashboard.png)

## Hallazgos principales

1. Los países desarrollados tienen una esperanza de vida promedio de 79 años y los países en desarrollo de 67: unos 12 años de diferencia, que la prueba estadística confirma que no se debe al azar.
2. Donde la población estudia más años, la esperanza de vida es mayor (cerca de 79 años con 15 años o más de estudio, frente a unos 55 con menos de 6). Es una relación, no una prueba de causa y efecto.
3. Entre 2000 y 2015 la esperanza de vida subió en todo el mundo, más en los países en desarrollo (unos 5 años) que en los desarrollados (unos 4), y la brecha se redujo de 12,2 a 11,0 años.
4. Los datos tienen faltantes y valores sospechosos (población, PIB y mortalidad adulta), por lo que sirven para ver tendencias generales y no para decidir sobre un país en particular.

## Instalación y ejecución local

1. Instale Python 3.10 o superior.
2. Clone el repositorio y entre a la carpeta:
   ```bash
   git clone https://github.com/erntojasduart-coder/dashboard-esperanza-vida.git
   cd dashboard-esperanza-vida
   ```
3. (Opcional) Cree un entorno virtual y actívelo:
   ```bash
   python -m venv .venv
   .venv\Scripts\activate        # Windows
   source .venv/bin/activate     # macOS / Linux
   ```
4. Instale las dependencias:
   ```bash
   pip install -r requirements.txt
   ```
5. Ejecute la aplicación:
   ```bash
   streamlit run app.py
   ```
6. Abra <http://localhost:8501> en el navegador.

## Archivos

- `app.py`: código del dashboard.
- `life_expectancy.csv`: datos (Life Expectancy, WHO).
- `requirements.txt`: librerías necesarias.
- `.streamlit/config.toml`: tema claro de la aplicación.

## Autor

Kevin Santiago Castro – Grupo 2 – Programación para el análisis de datos (203238834) –
Universidad Nacional Abierta y a Distancia (UNAD) – 6 de diciembre de 2026.
