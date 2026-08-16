import streamlit as st
import requests
import pandas as pd

API_BASE_URL = "http://127.0.0.1:8000/api/v1"

st.set_page_config(page_title="Review Submissions", page_icon="📝", layout="wide")

st.title("📝 Review Submissions")
st.markdown("Review and verify crowdsourced hidden gems before they are published.")
st.divider()

def fetch_locations():
    try:
        response = requests.get(f"{API_BASE_URL}/locations/")
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        st.error(f"Error connecting to backend API: {e}")
        return []

def verify_location(location_id):
    try:
        response = requests.patch(f"{API_BASE_URL}/locations/{location_id}/verify")
        response.raise_for_status()
        st.success("Location verified successfully!")
        st.rerun()
    except requests.exceptions.RequestException as e:
        st.error(f"Error verifying location: {e}")

def delete_location(location_id):
    try:
        response = requests.delete(f"{API_BASE_URL}/locations/{location_id}")
        response.raise_for_status()
        st.success("Location rejected and deleted successfully!")
        st.rerun()
    except requests.exceptions.RequestException as e:
        st.error(f"Error deleting location: {e}")

locations = fetch_locations()

pending_approval = [loc for loc in locations if not loc.get("is_verified", False)]
verified_locations = [loc for loc in locations if loc.get("is_verified", False)]

st.subheader(f"Pending Approval ({len(pending_approval)})")

if not pending_approval:
    st.info("No pending locations to review at this time.")
else:
    for loc in pending_approval:
        with st.expander(f"📍 {loc['name']} - {loc['category']}"):
            st.write(f"**Description:** {loc.get('description', 'N/A')}")
            st.write(f"**Coordinates:** {loc['latitude']}, {loc['longitude']}")
            st.write(f"**Sensitivity Level:** {loc.get('sensitivity_level', 'Low')}")
            
            col1, col2 = st.columns([1, 1])
            with col1:
                if st.button("Verify & Approve", key=f"verify_{loc['id']}", type="primary"):
                    verify_location(loc['id'])
            with col2:
                if st.button("Reject", key=f"reject_{loc['id']}"):
                    delete_location(loc['id'])

st.divider()
st.subheader(f"Verified Locations ({len(verified_locations)})")

if not verified_locations:
    st.info("No verified locations yet.")
else:
    df = pd.DataFrame(verified_locations)
    # Reorder or select columns for better display
    display_cols = ['id', 'name', 'category', 'latitude', 'longitude', 'sensitivity_level']
    df_display = df[[c for c in display_cols if c in df.columns]]
    st.dataframe(df_display, use_container_width=True, hide_index=True)
