import streamlit as st

import dashboard
from style import apply_style

st.set_page_config(page_title="Dashboard | UniAssist", page_icon="📊", layout="wide")
apply_style()
dashboard.render()
