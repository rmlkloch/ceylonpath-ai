import streamlit as st

st.set_page_config(
    page_title="CeylonPath Admin",
    page_icon="🗺️",
    layout="wide"
)

st.sidebar.title("Navigation")
st.sidebar.info("Select a page above to navigate the admin dashboard.")

st.title("🗺️ CeylonPath Admin - Control Center")
st.markdown("---")
st.markdown(
    """
    Welcome to the **CeylonPath AI** Control Center. 
    
    This dashboard is designed to help you verify and manage crowdsourced hidden gems submitted by users. 
    Navigate to the **Review Submissions** page from the sidebar to approve or reject pending locations before they are published to the main routing engine.
    """
)

col1, col2, col3 = st.columns(3)
with col1:
    st.metric(label="Backend API Status", value="Online", delta="8000 PORT")
with col2:
    st.metric(label="System Status", value="Operational")
with col3:
    st.metric(label="Active RAG Index", value="Ready", delta="SQLite / Vectors")
