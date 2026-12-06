"""Dashboard interactivo: esperanza de vida en el mundo (OMS, 2000-2015).

Tarea 4 - Programación para el análisis de datos (UNAD).
Es la versión interactiva y para público no técnico del EDA de la Tarea 3.
"""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
import streamlit as st
from scipy import stats

st.set_page_config(page_title="Esperanza de vida en el mundo", page_icon="📈", layout="wide")

ARCHIVO = "life_expectancy.csv"
ESTADOS = {"Developed": "Desarrollado", "Developing": "En desarrollo"}
COLORES = {"Desarrollado": "#0072B2", "En desarrollo": "#D55E00"}
ETIQUETAS_VIDA = ["Baja (< 60)", "Media (60-69,9)", "Alta (70-74,9)", "Muy alta (≥ 75)"]
COLORES_VIDA = ["#D55E00", "#E69F00", "#56B4E9", "#0072B2"]
sns.set_theme(style="whitegrid", rc={"axes.grid.axis": "y"})


# ----------------------------------------------------------------------------
# Datos
# ----------------------------------------------------------------------------
@st.cache_data
def cargar_datos() -> pd.DataFrame:
    """Lee el CSV y limpia los nombres de columna igual que en la Tarea 3."""
    df = pd.read_csv(ARCHIVO)
    df.columns = df.columns.str.strip().str.replace(r"\s+", " ", regex=True)
    df = df.rename(columns={
        "Country": "pais", "Year": "anio", "Status": "estado",
        "Life expectancy": "vida", "Adult Mortality": "mortalidad",
        "Schooling": "escolaridad", "GDP": "pib",
    })
    df["estado"] = df["estado"].map(ESTADOS)
    df = df.dropna(subset=["vida"]).copy()  # 10 registros sin esperanza de vida
    df["categoria_vida"] = pd.cut(df["vida"], bins=[0, 60, 70, 75, 200], labels=ETIQUETAS_VIDA, right=False)
    return df[["pais", "anio", "estado", "vida", "mortalidad", "escolaridad", "pib", "categoria_vida"]]


@st.cache_data
def prueba_entre_grupos(df: pd.DataFrame) -> dict:
    """Prueba t de Welch de la Tarea 3 (Parte 1) sobre todos los datos."""
    a = df.loc[df["estado"] == "Desarrollado", "vida"]
    b = df.loc[df["estado"] == "En desarrollo", "vida"]
    t, p = stats.ttest_ind(a, b, equal_var=False)
    sp = np.sqrt(((len(a) - 1) * a.var() + (len(b) - 1) * b.var()) / (len(a) + len(b) - 2))
    return {"media_a": a.mean(), "media_b": b.mean(), "dif": a.mean() - b.mean(),
            "t": t, "p": p, "d": (a.mean() - b.mean()) / sp, "n_a": len(a), "n_b": len(b)}


@st.cache_data
def cifras_narrativa(df: pd.DataFrame) -> dict:
    """Cifras que se citan en los Hallazgos, calculadas de los datos para que nunca queden desactualizadas."""
    por_anio = df.groupby(["anio", "estado"])["vida"].mean().unstack()
    primero, ultimo = por_anio.index.min(), por_anio.index.max()
    con_estudios = df[df["escolaridad"] > 0]  # un 0 en escolaridad es un dato faltante, no un país sin escuela
    return {
        "des": df.loc[df["estado"] == "Desarrollado", "vida"].mean(),
        "dev": df.loc[df["estado"] == "En desarrollo", "vida"].mean(),
        "sube_des": por_anio.loc[ultimo, "Desarrollado"] - por_anio.loc[primero, "Desarrollado"],
        "sube_dev": por_anio.loc[ultimo, "En desarrollo"] - por_anio.loc[primero, "En desarrollo"],
        "brecha_final": por_anio.loc[ultimo, "Desarrollado"] - por_anio.loc[ultimo, "En desarrollo"],
        "vida_pocos_estudios": con_estudios.loc[con_estudios["escolaridad"] < 6, "vida"].mean(),
        "vida_muchos_estudios": con_estudios.loc[con_estudios["escolaridad"] >= 15, "vida"].mean(),
        "serie": por_anio.stack().rename("vida").reset_index(),
    }


def fmt(x: float, dec: int = 1) -> str:
    """Formato con coma decimal."""
    return f"{x:,.{dec}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def mostrar(fig) -> None:
    """Muestra un gráfico en dos tercios del ancho para que no quede desproporcionado."""
    izquierda, _ = st.columns([3, 2])
    izquierda.pyplot(fig)
    plt.close(fig)


df = cargar_datos()

# ----------------------------------------------------------------------------
# Encabezado y filtros
# ----------------------------------------------------------------------------
st.title("📈 ¿Cuánto viven las personas en el mundo y de qué depende?")
st.caption("Esperanza de vida al nacer en 183 países, 2000-2015. Datos: Life Expectancy (WHO), "
           "Observatorio Global de Salud de la OMS y Naciones Unidas. "
           "Tarea 4 – Programación para el análisis de datos – UNAD.")
st.write("Use los filtros de la barra lateral: las métricas, la tabla y los gráficos se actualizan solos.")

with st.sidebar:
    st.header("Filtros")
    estados = st.multiselect("Tipo de país", list(COLORES), default=list(COLORES),
                             help="Clasificación de la OMS: países desarrollados o en desarrollo.")
    anio_min, anio_max = st.slider("Años", int(df["anio"].min()), int(df["anio"].max()),
                                   (int(df["anio"].min()), int(df["anio"].max())))
    limite_inf, limite_sup = int(np.floor(df["vida"].min())), int(np.ceil(df["vida"].max()))
    vida_min, vida_max = st.slider("Esperanza de vida (años)", limite_inf, limite_sup,
                                   (limite_inf, limite_sup), format="%d")
    st.caption("Cada fila de los datos es un país en un año. "
               "Se excluyen 10 registros que no tienen esperanza de vida.")

filtrado = df[df["estado"].isin(estados) & df["anio"].between(anio_min, anio_max)
              & df["vida"].between(vida_min, vida_max)]

if filtrado.empty:
    st.warning("Con estos filtros no hay datos. Amplíe el rango de años o de esperanza de vida, "
               "o elija al menos un tipo de país.")
    st.stop()

# ----------------------------------------------------------------------------
# Exploración de datos
# ----------------------------------------------------------------------------
st.header("Exploración de datos")
c1, c2, c3, c4 = st.columns(4)
c1.metric("Registros (país-año)", f"{len(filtrado):,}".replace(",", "."))
c2.metric("Esperanza de vida promedio", f"{fmt(filtrado['vida'].mean())} años")
desv = filtrado["vida"].std()
c3.metric("Variación (desviación estándar)", "—" if pd.isna(desv) else f"{fmt(desv)} años",
          help="Qué tanto se alejan, en promedio, los países de la esperanza de vida promedio.")
c4.metric("Países incluidos", filtrado["pais"].nunique())

st.dataframe(
    filtrado.drop(columns="categoria_vida").sort_values(["pais", "anio"]),
    width="stretch", hide_index=True, height=280,
    column_config={
        "pais": "País", "anio": st.column_config.NumberColumn("Año", format="%d"),
        "estado": "Tipo de país",
        "vida": st.column_config.NumberColumn("Esperanza de vida (años)", format="%.1f"),
        "mortalidad": st.column_config.NumberColumn("Mortalidad adulta (por 1.000)", format="%.0f"),
        "escolaridad": st.column_config.NumberColumn("Escolaridad (años)", format="%.1f"),
        "pib": st.column_config.NumberColumn("PIB por habitante (USD)", format="%.0f"),
    },
)

# ----------------------------------------------------------------------------
# Visualizaciones
# ----------------------------------------------------------------------------
st.header("Visualizaciones")
pestanas = st.tabs(["Grupos de esperanza de vida", "Mortalidad adulta", "Escolaridad",
                    "Evolución en el tiempo", "Riqueza"])

with pestanas[0]:
    frec = filtrado["categoria_vida"].value_counts().reindex(ETIQUETAS_VIDA).fillna(0)
    fig, ax = plt.subplots(figsize=(8, 4.2))
    barras = ax.bar(frec.index.astype(str), frec.values, color=COLORES_VIDA, edgecolor="black")
    for b, v in zip(barras, frec.values):
        ax.text(b.get_x() + b.get_width() / 2, v, f"{int(v)}\n({100 * v / frec.sum():.0f} %)", ha="center", va="bottom", fontsize=9)
    ax.set_ylim(0, max(frec.max(), 1) * 1.22)
    ax.set_title("¿Cuántos países-año hay en cada grupo de esperanza de vida?")
    ax.set_xlabel("Grupo de esperanza de vida (años)"); ax.set_ylabel("Número de países-año")
    mostrar(fig)

with pestanas[1]:
    d = filtrado.dropna(subset=["mortalidad"])
    fig, ax = plt.subplots(figsize=(8, 4.4))
    orden = [e for e in COLORES if e in d["estado"].unique()]
    sns.boxplot(data=d, x="estado", y="mortalidad", order=orden, palette=COLORES, hue="estado",
                hue_order=orden, legend=False, flierprops=dict(markersize=3, alpha=.5), ax=ax)
    ax.set_title("Mortalidad adulta según el tipo de país")
    ax.set_xlabel("Tipo de país"); ax.set_ylabel("Muertes por cada 1.000 adultos (15 a 60 años)")
    mostrar(fig)
    st.caption("La caja muestra dónde está la mitad central de los países-año; los puntos son casos extremos. "
               "Algunos valores muy bajos (por ejemplo 3 o 7 por 1.000) parecen errores de captura de los datos originales.")

with pestanas[2]:
    d = filtrado.dropna(subset=["escolaridad"])
    fig, ax = plt.subplots(figsize=(8, 4.6))
    sns.scatterplot(data=d, x="escolaridad", y="vida", hue="estado", palette=COLORES, alpha=.55, s=26, ax=ax)
    if len(d) > 2 and d["escolaridad"].nunique() > 1:
        m, b0 = np.polyfit(d["escolaridad"], d["vida"], 1)
        xs = np.linspace(d["escolaridad"].min(), d["escolaridad"].max(), 50)
        ax.plot(xs, m * xs + b0, color="black", ls="--", lw=1.5, label="Tendencia general")
    ax.set_title("Más años de escolaridad, mayor esperanza de vida")
    ax.set_xlabel("Años de escolaridad esperados"); ax.set_ylabel("Esperanza de vida (años)")
    ax.legend(title="Tipo de país", fontsize=8)
    mostrar(fig)
    st.caption("Cada punto es un país en un año. Los países con más escolaridad suelen tener más esperanza de vida, "
               "pero esto no demuestra que una cosa cause la otra.")

with pestanas[3]:
    tendencia = filtrado.groupby(["anio", "estado"])["vida"].mean().reset_index()
    fig, ax = plt.subplots(figsize=(8, 4.4))
    sns.lineplot(data=tendencia, x="anio", y="vida", hue="estado", palette=COLORES, marker="o", ax=ax)
    ax.set_title("Esperanza de vida promedio por año")
    ax.set_xlabel("Año"); ax.set_ylabel("Esperanza de vida promedio (años)")
    if tendencia["anio"].nunique() > 1: ax.xaxis.set_major_locator(plt.MaxNLocator(integer=True))
    ax.legend(title="Tipo de país", fontsize=8)
    mostrar(fig)

with pestanas[4]:
    ultimo = filtrado["anio"].max()
    d = filtrado[(filtrado["anio"] == ultimo)].dropna(subset=["pib"])
    d = d[d["pib"] > 0]
    fig, ax = plt.subplots(figsize=(8, 4.6))
    sns.scatterplot(data=d, x="pib", y="vida", hue="estado", palette=COLORES, s=50, edgecolor="black", linewidth=.4, ax=ax)
    ax.set_xscale("log")
    ax.set_title(f"Riqueza del país y esperanza de vida ({ultimo})")
    ax.set_xlabel("PIB por habitante (USD, escala logarítmica)"); ax.set_ylabel("Esperanza de vida (años)")
    ax.legend(title="Tipo de país", fontsize=8)
    mostrar(fig)
    st.caption(f"Muestra el último año del filtro ({ultimo}); solo aparecen los países con dato de PIB. "
               "En la escala logarítmica cada marca vale diez veces la anterior.")

# ----------------------------------------------------------------------------
# Validación estadística
# ----------------------------------------------------------------------------
st.header("Validación estadística")
r = prueba_entre_grupos(df)
st.write(
    f"**¿La diferencia entre países desarrollados y en desarrollo es real o casualidad?** "
    f"Los países desarrollados viven en promedio **{fmt(r['media_a'])} años** y los países en desarrollo "
    f"**{fmt(r['media_b'])} años**: una diferencia de **{fmt(r['dif'])} años**. Se comprobó con una prueba "
    f"estadística, y el resultado es que **esta diferencia no se debe al azar**: es muy grande y aparece de forma "
    f"consistente en todo el periodo."
)
st.info("Esta prueba usa todos los datos (2000-2015) y no cambia con los filtros. "
        "Muestra que existe una diferencia, pero no explica por qué: los países desarrollados también tienen "
        "más ingresos, más escolaridad y mejores servicios de salud.")
with st.expander("Ver el detalle técnico de la prueba"):
    st.write(
        f"Prueba t de Welch para dos grupos independientes (Tarea 3, Parte 1): t = {fmt(r['t'], 2)}, "
        f"p < 0,001 (el programa lo calcula como 0 por el límite de precisión), tamaño del efecto d de Cohen = {fmt(r['d'], 2)}. "
        f"Grupos: {r['n_a']} registros de países desarrollados y {r['n_b']} de países en desarrollo. "
        "Como cada país aparece 16 veces, los registros no son totalmente independientes; con una diferencia de este tamaño "
        "la conclusión no cambia."
    )

# ----------------------------------------------------------------------------
# Hallazgos (narrativa para público no técnico)
# ----------------------------------------------------------------------------
st.header("Hallazgos: lo que dicen los datos")

st.subheader("1. ¿Qué analicé?")
st.write(
    "Analicé cuántos años se espera que viva una persona al nacer en 183 países entre los años 2000 y 2015, "
    "con datos de la Organización Mundial de la Salud y de las Naciones Unidas. Además de la esperanza de vida, "
    "los datos incluyen cuántos adultos mueren, cuántos años de estudio tiene la población y cuánta riqueza produce "
    "cada país por habitante. Quise saber qué se relaciona con vivir más y si la diferencia entre países ricos y "
    "pobres se está cerrando."
)

cf = cifras_narrativa(df)
st.subheader("2. ¿Qué encontré?")
st.markdown(
    f"- Las personas en países desarrollados viven en promedio **{fmt(cf['des'] - cf['dev'], 0)} años más** que en los "
    f"países en desarrollo ({fmt(cf['des'], 0)} frente a {fmt(cf['dev'], 0)} años).\n"
    f"- Los países donde la gente estudia más años también viven más: donde se estudia menos de 6 años, la gente vive en "
    f"promedio unos **{fmt(cf['vida_pocos_estudios'], 0)} años**; donde se estudian 15 años o más, unos "
    f"**{fmt(cf['vida_muchos_estudios'], 0)} años**. Esto no significa que estudiar más alargue la vida por sí solo: "
    f"esos países también suelen tener más ingresos y mejores hospitales.\n"
    f"- Entre 2000 y 2015 la esperanza de vida subió en todo el mundo, y subió **más en los países en desarrollo** "
    f"(unos {fmt(cf['sube_dev'], 0)} años) que en los desarrollados (unos {fmt(cf['sube_des'], 0)})."
)

serie = cf["serie"]
g1, g2 = st.columns(2)
with g1:
    fig, ax = plt.subplots(figsize=(6, 4))
    sns.lineplot(data=serie, x="anio", y="vida", hue="estado", palette=COLORES, marker="o", ax=ax)
    ax.set_title("Se vive más que hace 15 años, y la brecha se achica")
    ax.set_xlabel("Año"); ax.set_ylabel("Años que se espera vivir al nacer"); ax.legend(title="Tipo de país", fontsize=8)
    st.pyplot(fig); plt.close(fig)
with g2:
    d = df[df["escolaridad"] > 0].copy()
    d["grupo"] = pd.cut(d["escolaridad"], [0, 8, 12, 16, 30], labels=["Hasta 8", "9 a 12", "13 a 16", "Más de 16"])
    prom = d.groupby("grupo", observed=True)["vida"].mean()
    fig, ax = plt.subplots(figsize=(6, 4))
    barras = ax.bar(prom.index.astype(str), prom.values, color="#0072B2", edgecolor="black")
    for b, v in zip(barras, prom.values):
        ax.text(b.get_x() + b.get_width() / 2, v + .6, f"{v:.0f}", ha="center", fontsize=10)
    ax.set_ylim(0, 95)
    ax.set_title("Donde se estudia más, se vive más")
    ax.set_xlabel("Años de escolaridad esperados"); ax.set_ylabel("Años que se espera vivir al nacer")
    st.pyplot(fig); plt.close(fig)

st.subheader("3. ¿Qué significa?")
st.write(
    "La salud de un país va de la mano con su nivel de educación y de desarrollo. Que la brecha se reduzca es una "
    "buena noticia, pero sigue siendo grande: una persona que nace en un país en desarrollo puede esperar vivir "
    f"unos {fmt(cf['brecha_final'], 0)} años menos que otra nacida en un país desarrollado. Los datos muestran que la "
    "educación y una vida más larga ocurren juntas, pero **no prueban que una cause la otra**."
)

st.subheader("4. ¿Qué se recomendaría?")
st.markdown(
    "- **Priorizar a los países con menor esperanza de vida**, donde cada año de mejora tiene más efecto, "
    "y revisar qué hacen los que más avanzaron entre 2000 y 2015.\n"
    "- **Mirar la educación y la salud de los adultos como parte de una misma estrategia**, ya que ambas se "
    "asocian con una vida más larga; antes de invertir conviene confirmar con un estudio específico si el efecto es "
    "realmente causal.\n"
    "- **Mejorar la calidad de los datos**: faltan datos de población y de PIB en muchos países y hay valores que "
    "parecen errores de captura. Hasta corregirlos, las cifras sirven para ver tendencias generales, no para decidir "
    "sobre un país en particular."
)

st.divider()
st.caption("Kevin Santiago Castro – Grupo 2 – Programación para el análisis de datos (203238834) – "
           "Universidad Nacional Abierta y a Distancia (UNAD) – 2026.")
