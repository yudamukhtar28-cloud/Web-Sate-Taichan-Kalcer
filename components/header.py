import streamlit as st
from components.ui import header as ui_header

def render_header(title: str, subtitle: str = ""):
    """
    Delegasi pencetakan header konsisten melalui design system UI.
    """
    ui_header(title=title, subtitle=subtitle)
