import streamlit as st
import duckdb
import pandas as pd
import plotly.express as px
from pathlib import Path

DB_PATH = Path("data/gold/jobflow.duckdb")

st.set_page_config(
    page_title="jobflow-monitor",
    page_icon="📊",
    layout="wide"
)

st.title("📊 jobflow-monitor")
st.caption("Job market analytics pipeline — Data Engineering portfolio project")

if not DB_PATH.exists():
    st.error("No se encuentra la base de datos. Ejecuta el pipeline primero.")
    st.stop()

con = duckdb.connect(str(DB_PATH), read_only=True)

total = con.execute("SELECT COUNT(*) FROM ofertas").fetchone()[0]
empresas = con.execute("SELECT COUNT(DISTINCT company) FROM ofertas").fetchone()[0]
con_salario = con.execute("SELECT COUNT(*) FROM ofertas WHERE salary_min IS NOT NULL").fetchone()[0]
salario_medio = con.execute("SELECT ROUND(AVG(salary_min), 0) FROM ofertas WHERE salary_min IS NOT NULL").fetchone()[0]

col1, col2, col3, col4 = st.columns(4)
col1.metric("Total ofertas", total)
col2.metric("Empresas distintas", empresas)
col3.metric("Con salario", con_salario)
col4.metric("Salario medio mín (£)", f"{int(salario_medio):,}" if salario_medio else "N/A")

st.divider()

col_a, col_b = st.columns(2)

with col_a:
    st.subheader("Top ubicaciones")
    df_loc = con.execute("""
        SELECT location, COUNT(*) as ofertas
        FROM ofertas
        GROUP BY location
        ORDER BY ofertas DESC
        LIMIT 15
    """).df()
    fig = px.bar(df_loc, x="ofertas", y="location", orientation="h",
                 color="ofertas", color_continuous_scale="Blues")
    fig.update_layout(showlegend=False, yaxis=dict(autorange="reversed"),
                      margin=dict(l=0, r=0, t=0, b=0))
    st.plotly_chart(fig, use_container_width=True)

with col_b:
    st.subheader("Top empresas")
    df_emp = con.execute("""
        SELECT company, COUNT(*) as ofertas
        FROM ofertas
        GROUP BY company
        ORDER BY ofertas DESC
        LIMIT 15
    """).df()
    fig2 = px.bar(df_emp, x="ofertas", y="company", orientation="h",
                  color="ofertas", color_continuous_scale="Teal")
    fig2.update_layout(showlegend=False, yaxis=dict(autorange="reversed"),
                       margin=dict(l=0, r=0, t=0, b=0))
    st.plotly_chart(fig2, use_container_width=True)

st.subheader("Distribución salarial")
df_sal = con.execute("""
    SELECT salary_min, salary_max, title, company, location
    FROM ofertas
    WHERE salary_min IS NOT NULL AND salary_max IS NOT NULL
    AND salary_min > 0 AND salary_max < 500000
""").df()

if not df_sal.empty:
    fig3 = px.scatter(df_sal, x="salary_min", y="salary_max",
                      hover_data=["title", "company", "location"],
                      labels={"salary_min": "Salario mínimo (£)", "salary_max": "Salario máximo (£)"},
                      color_discrete_sequence=["#1D9E75"])
    st.plotly_chart(fig3, use_container_width=True)
else:
    st.info("No hay suficientes datos salariales para mostrar.")

st.subheader("Todas las ofertas")
df_all = con.execute("""
    SELECT title, company, location, salary_min, salary_max, created
    FROM ofertas
    ORDER BY created DESC
""").df()
st.dataframe(df_all, use_container_width=True)

con.close()