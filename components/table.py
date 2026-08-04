import streamlit as st
import pandas as pd

def render_table(df: pd.DataFrame, column_config: dict = None, hide_index: bool = True):
    """
    Menampilkan dataframe dengan konfigurasi standard agar tampilan tabel konsisten
    di seluruh halaman aplikasi.
    """
    return st.dataframe(
        df,
        column_config=column_config,
        use_container_width=True,
        hide_index=hide_index
    )
