import streamlit as st
from components.ui import metric_card as ui_metric_card

def render_metric_card(label: str, value: str, icon: str, delta: str = None, delta_type: str = "normal"):
    """
    Delegasi pencetakan metric card konsisten melalui design system UI.
    """
    ui_metric_card(label=label, value=value, icon=icon, delta=delta, delta_type=delta_type)
