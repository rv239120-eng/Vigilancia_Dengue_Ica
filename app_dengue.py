#PROYECTO DE VIGILANCIA EPIDEMIOLOGICA (SISTEMAS INFORMATICOS)
# Vigilancia epidemiológica del dengue - Ica (DATOS SIMULADOS con fines educativos)
#Descargamos las librerias necesarias
import base64
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="Vigilancia de Dengue - Ica", page_icon="🦟", layout="wide")

# nombre: (población SIMULADA, latitud aprox., longitud aprox.)
DISTRITOS = {
    "Ica": (130000, -14.068, -75.729), "La Tinguiña": (38000, -14.034, -75.709),
    "Parcona": (58000, -14.047, -75.694), "Subtanjalla": (36000, -14.020, -75.758),
    "Los Aquijes": (21000, -14.097, -75.691), "Santiago": (31000, -14.188, -75.713),
    "Pueblo Nuevo": (6000, -14.127, -75.705), "Salas": (26000, -13.989, -75.771),
    "San Juan Bautista": (16000, -14.010, -75.736), "San José de los Molinos": (7000, -13.930, -75.671),
    "Pachacútec": (7500, -14.151, -75.692), "Tate": (5000, -14.155, -75.708),
    "Ocucaje": (4000, -14.347, -75.671), "Yauca del Rosario": (1500, -14.101, -75.480),
}
GRUPOS_EDAD = ["0-11", "12-17", "18-29", "30-59", "60+"]
SEROTIPOS = ["DENV-1", "DENV-2", "DENV-3"]
COLORES = ["#0F7C8C", "#E0A100", "#C8452D", "#5B6C9D"]


# ---------------------------------------------------------------- ESTILO
def marca_de_agua():
    """Dibuja un Aedes aegypti en SVG (patas anilladas y 'lira' blanca en el tórax)."""
    patas = ["M375 330 L270 250 L190 110", "M425 330 L530 250 L610 110",
             "M370 370 L240 380 L110 470", "M430 370 L560 380 L690 470",
             "M380 405 L290 520 L250 700", "M420 405 L510 520 L550 700"]
    p = "".join(f'<path d="{d}" stroke="#12343B" stroke-width="11"/>'
                f'<path d="{d}" stroke="#fff" stroke-width="11" stroke-dasharray="14 52"/>'
                for d in patas)
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 760" fill="none">{p}
<g fill="#7FB8C0" fill-opacity=".45" stroke="#12343B" stroke-width="4">
<ellipse cx="300" cy="470" rx="55" ry="185" transform="rotate(38 300 470)"/>
<ellipse cx="500" cy="470" rx="55" ry="185" transform="rotate(-38 500 470)"/></g>
<g fill="#12343B"><ellipse cx="400" cy="500" rx="48" ry="150"/><ellipse cx="400" cy="340" rx="62" ry="78"/>
<circle cx="400" cy="235" r="42"/></g>
<path d="M360 435h80M354 480h92M355 525h90M362 570h76" stroke="#fff" stroke-width="13"/>
<path d="M378 285q-30 50 8 115M422 285q30 50-8 115" stroke="#fff" stroke-width="9"/>
<path d="M400 195V50M385 205Q330 130 290 120M415 205Q470 130 510 120" stroke="#12343B" stroke-width="9"/></svg>'''
    return base64.b64encode(svg.encode()).decode()


def aplicar_estilo():
    mosquito = base64.b64decode(marca_de_agua()).decode()
    fondo = base64.b64encode(mosquito.replace('fill="none"', 'fill="none" opacity="0.09"').encode()).decode()
    st.markdown(f"""<style>
@import url('https://fonts.googleapis.com/css2?family=Source+Serif+4:wght@700&family=Source+Sans+3:wght@400;600&display=swap');
.stApp {{background: url("data:image/svg+xml;base64,{fondo}") no-repeat right -60px center / min(70vw, 820px) fixed, #F4F8F8; color:#12343B;}}
.stApp p, .stApp label {{font-family:'Source Sans 3', sans-serif;}}
h1, h2, h3 {{font-family:'Source Serif 4', Georgia, serif !important; color:#12343B;}}
header[data-testid="stHeader"] {{background:transparent;}}
section[data-testid="stSidebar"] {{background:#FFFFFF; border-right:4px solid #0F7C8C;}}
div[data-testid="stMetric"] {{background:rgba(255,255,255,.9); border-top:4px solid #0F7C8C; border-radius:8px;}}
.portada {{background:#12343B; border-radius:14px; padding:24px 30px; margin-bottom:18px; border-bottom:6px solid #E0A100;}}
.portada h1 {{color:#fff; margin:0; padding:0; font-size:2.2rem;}}
.portada p {{color:#CDE6E9; margin:6px 0 0;}}
</style>""", unsafe_allow_html=True)


def mostrar(fig, donde=st, alto=420):
    fig.update_layout(template="plotly_white", height=alto, paper_bgcolor="rgba(255,255,255,0.82)",
                      plot_bgcolor="rgba(0,0,0,0)", font=dict(color="#12343B"),
                      margin=dict(l=20, r=20, t=60, b=20))
    donde.plotly_chart(fig, width="stretch", theme=None)


# ---------------------------------------------------------------- DATOS
@st.cache_data
def generar_datos(semilla=42):
    """Casos semanales simulados: dependen de la temperatura de 4 semanas antes."""
    rng = np.random.default_rng(semilla)
    fechas = pd.date_range("2021-01-04", "2026-12-07", freq="W-MON")
    n = len(fechas)
    onda = np.cos((fechas.dayofyear.to_numpy() - 45) / 365 * 2 * np.pi)
    temp = 22.5 + 4.5 * onda + rng.normal(0, 0.7, n)
    humedad = 68 - 6 * onda + rng.normal(0, 3, n)
    aptitud = np.exp(0.27 * (pd.Series(temp).shift(4).bfill().to_numpy() - 23))
    brote = np.ones(n)
    for anio, fuerza in {2023: 4.0, 2025: 2.2}.items():
        brote[(fechas.year == anio) & (fechas.month >= 3) & (fechas.month <= 6)] = fuerza

    tablas = []
    for dist, (pob, _, _) in DISTRITOS.items():
        factor = rng.uniform(0.6, 1.4)
        casos = rng.poisson(pob / 100000 * 7 * factor * aptitud * brote)
        graves = rng.binomial(casos, 0.007)
        alarma = rng.binomial(casos - graves, 0.12)
        sero = np.array([rng.multinomial(c, [0.35, 0.55, 0.10]) for c in casos])
        tablas.append(pd.DataFrame({
            "Fecha": fechas, "Distrito": dist, "Poblacion": pob, "Casos": casos,
            "Sin signos": casos - graves - alarma, "Con signos de alarma": alarma, "Grave": graves,
            "Hospitalizados": graves + rng.binomial(alarma, 0.7), "Fallecidos": rng.binomial(graves, 0.05),
            "DENV-1": sero[:, 0], "DENV-2": sero[:, 1], "DENV-3": sero[:, 2],
            "Temperatura": temp.round(1), "Humedad": humedad.round(1),
            "Indice aedico": np.clip(2.2 * aptitud * factor + rng.normal(0, 0.4, n), 0, 20).round(2),
        }))
    return pd.concat(tablas, ignore_index=True)


@st.cache_data
def generar_perfil(df_casos, semilla=7):
    """Reparte los casos por edad y sexo (simulado)."""
    rng = np.random.default_rng(semilla)
    filas = []
    for (anio, dist), g in df_casos.groupby(["Año", "Distrito"]):
        cuentas = rng.multinomial(int(g["Casos"].sum()), [0.12, 0.10, 0.28, 0.38, 0.12])
        for edad, n in zip(GRUPOS_EDAD, cuentas):
            h = rng.binomial(n, 0.48)
            filas += [(anio, dist, edad, "Hombre", h), (anio, dist, edad, "Mujer", n - h)]
    return pd.DataFrame(filas, columns=["Año", "Distrito", "Edad", "Sexo", "Casos"])


# ---------------------------------------------------------------- ENTRADA
aplicar_estilo()
st.sidebar.title("🦟 Filtros")
archivo = st.sidebar.file_uploader("Cargar tus datos (CSV: Fecha, Distrito, Poblacion, Casos)", type="csv")
if archivo is not None:
    base = pd.read_csv(archivo, parse_dates=["Fecha"])
    faltan = {"Fecha", "Distrito", "Poblacion", "Casos"} - set(base.columns)
    if faltan:
        st.error(f"Al CSV le faltan estas columnas: {', '.join(sorted(faltan))}")
        st.stop()
else:
    base = generar_datos()
iso = base["Fecha"].dt.isocalendar()
base["Año"], base["Semana"] = iso["year"].astype(int), iso["week"].astype(int)

anios = sorted(base["Año"].unique())
anio = st.sidebar.selectbox("Año", anios, index=len(anios) - 1)
todos = sorted(base["Distrito"].unique())
distritos = st.sidebar.multiselect("Distritos", todos, default=todos)
umbral = st.sidebar.slider("Umbral de alerta (casos por semana)", 5, 500, 60, step=5)

hist = base[base["Distrito"].isin(distritos)]
df = hist[hist["Año"] == anio]
if df.empty:
    st.warning("Selecciona al menos un distrito con datos.")
    st.stop()


def hay(*cols):
    return all(c in base.columns for c in cols)


# ---------------------------------------------------------------- CÁLCULOS
poblacion = df.drop_duplicates("Distrito")["Poblacion"].sum()
total = int(df["Casos"].sum())
incidencia = total / poblacion * 100000
semanal = df.groupby(["Semana", "Fecha"], as_index=False)["Casos"].sum().sort_values("Fecha")
semanal["Media móvil"] = semanal["Casos"].rolling(4, min_periods=1).mean()
ultima = int(semanal["Casos"].iloc[-1])
previa = int(semanal["Casos"].iloc[-2]) if len(semanal) > 1 else ultima
nivel = "🔴 Alerta" if ultima >= umbral else "🟡 Precaución" if ultima >= 0.6 * umbral else "🟢 Normal"

dist = df.groupby(["Distrito", "Poblacion"], as_index=False)["Casos"].sum()
dist["Incidencia"] = (dist["Casos"] / dist["Poblacion"] * 100000).round(1)
dist = dist.sort_values("Incidencia", ascending=False)

# ---------------------------------------------------------------- INTERFAZ
origen = "Datos cargados por el usuario" if archivo else "Datos simulados con fines educativos, no son estadísticas oficiales"
st.markdown(f'<div class="portada"><h1>Vigilancia epidemiológica del dengue en Ica</h1>'
            f'<p>Año {anio}. {origen}.</p></div>', unsafe_allow_html=True)

k = st.columns(3)
k[0].metric("Casos acumulados", f"{total:,}", border=True)
k[1].metric("Incidencia por 100 mil hab.", f"{incidencia:,.1f}", border=True)
k[2].metric("Casos última semana", ultima, f"{ultima - previa:+d} vs. anterior",
            delta_color="inverse", border=True)
k = st.columns(3)
hosp = f"{int(df['Hospitalizados'].sum()):,}" if hay("Hospitalizados") else "Sin dato"
letal = f"{df['Fallecidos'].sum() / max(total, 1) * 100:.2f} %" if hay("Fallecidos") else "Sin dato"
k[0].metric("Hospitalizados", hosp, border=True)
k[1].metric("Letalidad", letal, border=True)
k[2].metric("Nivel de alerta", nivel, border=True)

tabs = st.tabs(["📈 Tendencia", "🚦 Canal endémico", "🗺️ Mapa", "👥 Perfil clínico",
                "🌡️ Clima y vector", "📋 Datos"])

with tabs[0]:
    fig = go.Figure()
    fig.add_bar(x=semanal["Fecha"], y=semanal["Casos"], name="Casos semanales", marker_color="#9FCBD1")
    fig.add_scatter(x=semanal["Fecha"], y=semanal["Media móvil"], name="Media móvil 4 sem.",
                    line=dict(color="#12343B", width=3))
    fig.add_hline(y=umbral, line_dash="dash", line_color="#C8452D", annotation_text="Umbral")
    fig.update_layout(title="Casos por semana", legend=dict(orientation="h"))
    mostrar(fig)
    comp = hist.groupby(["Año", "Semana"], as_index=False)["Casos"].sum()
    mostrar(px.line(comp, x="Semana", y="Casos", color=comp["Año"].astype(str),
                    title="Comparación entre años", labels={"color": "Año"}))

with tabs[1]:
    previos = hist[hist["Año"] < anio].groupby(["Año", "Semana"])["Casos"].sum()
    if previos.index.get_level_values("Año").nunique() < 2:
        st.info("Elige un año con al menos dos años anteriores de datos para construir el canal.")
    else:
        q = previos.groupby("Semana").quantile([0.25, 0.5, 0.75]).unstack()
        q = q[q.index <= 52]
        tope = max(q[0.75].max(), semanal["Casos"].max()) * 1.1
        fig = go.Figure()
        zonas = [("Éxito (< P25)", q[0.25], "rgba(76,160,110,.35)"),
                 ("Seguridad (P25-P50)", q[0.5], "rgba(240,205,70,.40)"),
                 ("Alarma (P50-P75)", q[0.75], "rgba(235,140,50,.40)"),
                 ("Epidemia (> P75)", pd.Series(tope, index=q.index), "rgba(200,69,45,.25)")]
        for i, (nombre, y, color) in enumerate(zonas):
            fig.add_scatter(x=q.index, y=y, name=nombre, mode="lines", line=dict(width=0),
                            fill="tozeroy" if i == 0 else "tonexty", fillcolor=color)
        fig.add_scatter(x=semanal["Semana"], y=semanal["Casos"], name=f"Casos {anio}",
                        mode="lines+markers", line=dict(color="#12343B", width=3))
        fig.update_layout(title="Canal endémico (cuartiles de los años anteriores)",
                          xaxis_title="Semana epidemiológica", legend=dict(orientation="h", y=-0.2))
        mostrar(fig, alto=520)

with tabs[2]:
    m = dist[dist["Distrito"].isin(DISTRITOS)].copy()
    if not m.empty:
        m["lat"] = [DISTRITOS[d][1] for d in m["Distrito"]]
        m["lon"] = [DISTRITOS[d][2] for d in m["Distrito"]]
        fig = px.scatter_map(m, lat="lat", lon="lon", size="Casos", color="Incidencia",
                             hover_name="Distrito", size_max=45, zoom=10,
                             center=dict(lat=-14.08, lon=-75.71), map_style="carto-positron",
                             color_continuous_scale="YlOrRd", title="Casos e incidencia por distrito")
        mostrar(fig, alto=520)
    a, b = st.columns(2)
    fig = px.bar(dist, x="Incidencia", y="Distrito", orientation="h", color="Incidencia",
                 color_continuous_scale="YlOrRd", title="Incidencia por 100 mil hab.")
    fig.update_layout(yaxis=dict(autorange="reversed"), coloraxis_showscale=False)
    mostrar(fig, a, 480)
    calor = df.pivot_table(index="Distrito", columns="Semana", values="Casos", aggfunc="sum")
    mostrar(px.imshow(calor, aspect="auto", color_continuous_scale="YlOrRd",
                      title="Casos por distrito y semana"), b, 480)

with tabs[3]:
    perfil = generar_perfil(base)
    p = perfil[(perfil["Año"] == anio) & perfil["Distrito"].isin(distritos)]
    if archivo:
        st.caption("La distribución por edad y sexo es simulada, no proviene de tu CSV.")
    e = p.pivot_table(index="Edad", columns="Sexo", values="Casos", aggfunc="sum").reindex(GRUPOS_EDAD)
    fig = go.Figure()
    fig.add_bar(y=e.index, x=-e["Hombre"], name="Hombre", orientation="h", marker_color=COLORES[0],
                customdata=e["Hombre"], hovertemplate="%{customdata} casos")
    fig.add_bar(y=e.index, x=e["Mujer"], name="Mujer", orientation="h", marker_color=COLORES[1])
    fig.update_layout(title="Pirámide por edad y sexo (hombres a la izquierda)", barmode="relative")
    mostrar(fig)
    a, b = st.columns(2)
    for cols, titulo, donde in [(["Sin signos", "Con signos de alarma", "Grave"], "Forma clínica", a),
                                (SEROTIPOS, "Serotipo circulante", b)]:
        if hay(*cols):
            mostrar(px.pie(names=cols, values=df[cols].sum().values, hole=0.55, title=titulo,
                           color_discrete_sequence=COLORES), donde)

with tabs[4]:
    if not hay("Temperatura", "Humedad", "Indice aedico"):
        st.info("Agrega las columnas Temperatura, Humedad e Indice aedico a tu CSV para ver esta sección.")
    else:
        clima = hist.groupby("Fecha").agg(Casos=("Casos", "sum"), Temperatura=("Temperatura", "mean"),
                                          Humedad=("Humedad", "mean"), Aedico=("Indice aedico", "mean"))
        c = clima[clima.index.isin(df["Fecha"])]
        fig = go.Figure()
        fig.add_bar(x=c.index, y=c["Casos"], name="Casos", marker_color="#9FCBD1")
        fig.add_scatter(x=c.index, y=c["Temperatura"], name="Temperatura (°C)", yaxis="y2",
                        line=dict(color="#C8452D", width=3))
        fig.update_layout(title="Casos y temperatura", yaxis2=dict(overlaying="y", side="right"),
                          legend=dict(orientation="h"))
        mostrar(fig)
        a, b = st.columns(2)
        rezago = [clima["Casos"].corr(clima["Temperatura"].shift(i)) for i in range(11)]
        mostrar(px.bar(x=list(range(11)), y=rezago, title="Correlación temperatura-casos según rezago",
                       labels={"x": "Semanas de rezago", "y": "r de Pearson"},
                       color_discrete_sequence=COLORES), a)
        mostrar(px.line(c, y="Aedico", title="Índice aédico promedio (%)",
                        color_discrete_sequence=COLORES), b)

with tabs[5]:
    tabla = df.drop(columns=["Año"])
    st.dataframe(tabla, width="stretch", hide_index=True)
    st.download_button("Descargar datos filtrados (CSV)", tabla.to_csv(index=False).encode("utf-8-sig"),
                       file_name=f"dengue_ica_{anio}.csv", mime="text/csv")

st.divider()
pico = semanal.loc[semanal["Casos"].idxmax()]
st.info(f"**Interpretación:** en {anio} se registran {total:,} casos (incidencia {incidencia:,.1f} por 100 mil hab.). "
        f"El pico fue en la semana {int(pico['Semana'])} con {int(pico['Casos'])} casos y el distrito con mayor "
        f"incidencia es {dist.iloc[0]['Distrito']}. La última semana tuvo {ultima} casos: {nivel}.")