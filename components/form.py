import streamlit as st

def render_form_container(title: str, accent_color: str = "#2E7D32"):
    """
    Menampilkan header form yang rapi menggunakan Streamlit native.
    """
    st.subheader(title)
