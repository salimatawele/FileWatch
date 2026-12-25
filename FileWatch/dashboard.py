import re
from datetime import datetime

import pandas as pd
import plotly.express as px
import streamlit as st

from report import parse_logs, generate_report, REPORT_FILE

st.set_page_config(page_title="FileWatch Dashboard", page_icon="🛡️", layout="wide")

# ---------------------------------------------------------------- Configuration
COLORS = {"ADDED": "#16A36A", "MODIFIED": "#2878B5", "DELETED": "#D9534F"}
LABELS = {"ADDED": "Ajoutés", "MODIFIED": "Modifiés", "DELETED": "Supprimés"}
ICONS = {"ADDED": "🟢", "MODIFIED": "🔵", "DELETED": "🔴"}
PERIODS = {"Tout": None, "Dernière heure": "1h", "24 heures": "24h",
           "7 jours": "7D", "30 jours": "30D"}

# Fichiers considérés comme sensibles : à adapter à votre environnement
SENSITIVE = re.compile(
    r"(^|/)(etc/(passwd|shadow|sudoers|hosts|crontab)|\.ssh/|\.env$|authorized_keys|id_rsa)"
    r"|\.(sh|ps1|bat|exe|dll|php|conf|ini|key|pem)$",
    re.IGNORECASE,
)

st.markdown("""
<style>
    .hero {
        background: linear-gradient(120deg, #0B2545, #176B87);
        border-radius: 16px; padding: 24px 28px; margin-bottom: 18px;
    }
    .hero h1 { color: white; margin: 0; padding: 0; font-size: 2rem; }
    .hero p  { color: #CFE6F3; margin: 6px 0 0 0; }
</style>
<div class="hero">
    <h1>🛡️ FileWatch</h1>
    <p>Surveillance de l'intégrité des fichiers en temps réel</p>
</div>
""", unsafe_allow_html=True)


# ---------------------------------------------------------------- Données
def load_data() -> pd.DataFrame:
    events = parse_logs()
    if not events:
        return pd.DataFrame(columns=["timestamp", "type", "filename", "sensible"])
    df = pd.DataFrame(events)
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    df["filename"] = df["filename"].astype(str)
    paths = df["filename"].str.replace("\\", "/", regex=False)
    df["sensible"] = paths.map(lambda p: bool(SENSITIVE.search(p)))
    return df.sort_values("timestamp", ascending=False)


def safe_csv(df: pd.DataFrame) -> bytes:
    """Empêche Excel d'exécuter un nom de fichier commençant par = + - @."""
    out = df.copy()
    out["filename"] = out["filename"].map(
        lambda f: "'" + f if f.startswith(("=", "+", "-", "@")) else f
    )
    return out.to_csv(index=False).encode("utf-8-sig")


# ---------------------------------------------------------------- Barre latérale
with st.sidebar:
    st.header("🔎 Filtres")
    period = st.selectbox("Période", list(PERIODS))
    types = st.multiselect("Types d'événements", list(COLORS),
                           default=list(COLORS), format_func=LABELS.get)
    search = st.text_input("Rechercher un fichier", placeholder="ex. config, .env")
    only_sensitive = st.toggle("Fichiers sensibles uniquement")
    st.divider()
    auto = st.toggle("Actualisation automatique")
    every = st.slider("Intervalle (secondes)", 5, 60, 10, disabled=not auto)


# ---------------------------------------------------------------- Tableau de bord
@st.fragment(run_every=every if auto else None)
def dashboard():
    data = load_data()
    if data.empty:
        st.info("Aucun événement d'intégrité détecté pour le moment.")
        return

    now = pd.Timestamp(datetime.now())
    last_24h = data[data["timestamp"] >= now - pd.Timedelta("24h")]

    # --- État de sécurité (calculé sur toutes les données, sans les filtres)
    alerts = last_24h[last_24h["sensible"] & last_24h["type"].isin(["MODIFIED", "DELETED"])]
    if len(alerts):
        st.error(f"**Alerte** : {len(alerts)} modification(s) ou suppression(s) "
                 "de fichiers sensibles sur les dernières 24 h.", icon="🚨")
    else:
        st.success("Aucun fichier sensible modifié ou supprimé sur les dernières 24 h.",
                   icon="✅")

    # --- Filtres
    df = data[data["type"].isin(types)]
    if PERIODS[period]:
        df = df[df["timestamp"] >= now - pd.Timedelta(PERIODS[period])]
    if search:
        df = df[df["filename"].str.contains(search, case=False, regex=False)]
    if only_sensitive:
        df = df[df["sensible"]]

    # --- Indicateurs
    cols = st.columns(5)
    cols[0].metric("📁 Événements", len(df), border=True,
                   help="Nombre d'événements selon les filtres")
    for col, kind in zip(cols[1:4], COLORS):
        recent = int((last_24h["type"] == kind).sum())
        col.metric(f"{ICONS[kind]} {LABELS[kind]}", int((df["type"] == kind).sum()),
                   delta=f"{recent} en 24 h", delta_color="off", border=True)
    cols[4].metric("⚠️ Sensibles", int(df["sensible"].sum()), border=True)

    if df.empty:
        st.warning("Aucun événement ne correspond aux filtres.")
        return

    tab_view, tab_analysis, tab_events, tab_report = st.tabs(
        ["📊 Vue d'ensemble", "🔬 Analyse", "📋 Événements", "📄 Rapport"]
    )

    # --- Vue d'ensemble
    with tab_view:
        left, right = st.columns([2, 1])

        span = df["timestamp"].max() - df["timestamp"].min()
        if span <= pd.Timedelta("3h"):
            freq = "1min"
        elif span <= pd.Timedelta("3D"):
            freq = "1h"
        else:
            freq = "1D"
        timeline = (df.groupby([df["timestamp"].dt.floor(freq), "type"])
                      .size().reset_index(name="événements"))

        fig = px.bar(timeline, x="timestamp", y="événements", color="type",
                     color_discrete_map=COLORS, title="Chronologie des changements")
        fig.update_layout(legend_title_text="", xaxis_title="")
        left.plotly_chart(fig, width="stretch")

        share = df["type"].value_counts().reset_index()
        share.columns = ["type", "total"]
        donut = px.pie(share, names="type", values="total", hole=0.6, color="type",
                       color_discrete_map=COLORS, title="Répartition")
        donut.update_layout(legend_orientation="h")
        right.plotly_chart(donut, width="stretch")

    # --- Analyse
    with tab_analysis:
        left, right = st.columns(2)

        top = df["filename"].value_counts().head(10).reset_index()
        top.columns = ["fichier", "événements"]
        bar = px.bar(top, x="événements", y="fichier", orientation="h",
                     title="Top 10 des fichiers les plus actifs")
        bar.update_layout(yaxis={"autorange": "reversed"}, yaxis_title="")
        left.plotly_chart(bar, width="stretch")

        days = ["Lun", "Mar", "Mer", "Jeu", "Ven", "Sam", "Dim"]
        heat = (df.groupby([df["timestamp"].dt.dayofweek.rename("jour"),
                            df["timestamp"].dt.hour.rename("heure")])
                  .size().unstack(fill_value=0)
                  .reindex(index=range(7), columns=range(24), fill_value=0))
        heatmap = px.imshow(heat.values, x=list(range(24)), y=days, aspect="auto",
                            color_continuous_scale="Blues",
                            labels={"x": "Heure", "y": "Jour", "color": "Événements"},
                            title="Activité par jour et par heure")
        right.plotly_chart(heatmap, width="stretch")

    # --- Événements
    with tab_events:
        table = df[["timestamp", "type", "filename", "sensible"]]
        view = table.head(500).assign(
            type=lambda t: t["type"].map(lambda k: f"{ICONS.get(k, '')} {LABELS.get(k, k)}")
        )
        st.dataframe(
            view, width="stretch", hide_index=True,
            column_config={
                "timestamp": st.column_config.DatetimeColumn("Date", format="DD/MM/YYYY HH:mm:ss"),
                "type": "Type",
                "filename": st.column_config.TextColumn("Fichier", width="large"),
                "sensible": st.column_config.CheckboxColumn("Sensible"),
            },
        )
        st.caption(f"{len(view)} événement(s) affiché(s) sur {len(df)}")
        st.download_button("⬇️ Exporter en CSV", safe_csv(table),
                           "filewatch_events.csv", "text/csv")

    # --- Rapport
    with tab_report:
        st.write("Le rapport est produit par `generate_report()` (les filtres ne s'y appliquent pas).")
        if st.button("Générer le rapport", type="primary"):
            generate_report()
            st.session_state["report"] = REPORT_FILE.read_text(encoding="utf-8")
        if "report" in st.session_state:
            st.download_button("⬇️ Télécharger le rapport", st.session_state["report"],
                               "integrity_report.md", "text/markdown")
            with st.expander("Aperçu", expanded=True):
                st.code(st.session_state["report"], language="markdown")


dashboard()