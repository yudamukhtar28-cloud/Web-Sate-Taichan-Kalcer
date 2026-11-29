import streamlit as st
import plotly.express as px
import pandas as pd

def render_bar_chart(df: pd.DataFrame, x: str, y: str, color: str = None, title: str = None, barmode: str = "group", color_map: dict = None):
    """
    Menampilkan Bar Chart menggunakan Plotly dengan styling kustom yang rapi.
    """
    fig = px.bar(
        df,
        x=x,
        y=y,
        color=color,
        barmode=barmode,
        color_discrete_map=color_map,
        title=title
    )
    
    fig.update_layout(
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font_family='Plus Jakarta Sans',
        margin=dict(l=0, r=0, t=30, b=0),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        ),
        xaxis=dict(
            showgrid=False,
            title=None,
            tickangle=-25
        ),
        yaxis=dict(
            gridcolor='#E2E7DF',
            title=None
        )
    )
    
    st.plotly_chart(fig, use_container_width=True)

def render_line_chart(df: pd.DataFrame, x: str, y: str, color: str = None, title: str = None, color_map: dict = None):
    """
    Menampilkan Line Chart menggunakan Plotly dengan styling kustom.
    """
    fig = px.line(
        df,
        x=x,
        y=y,
        color=color,
        color_discrete_map=color_map,
        title=title
    )
    
    fig.update_layout(
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font_family='Plus Jakarta Sans',
        margin=dict(l=0, r=0, t=30, b=0),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        ),
        xaxis=dict(
            showgrid=False,
            title=None
        ),
        yaxis=dict(
            gridcolor='#E2E7DF',
            title=None
        )
    )
    
    st.plotly_chart(fig, use_container_width=True)
