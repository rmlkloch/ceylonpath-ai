import streamlit as st

def render_header(title: str, subtitle: str = ""):
    """Reusable header component across Streamlit pages."""
    st.header(title)
    if subtitle:
        st.caption(subtitle)
    st.divider()
