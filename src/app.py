import streamlit as st

st.set_page_config(
    page_title="Ola Ride Insights",
    layout="wide"
)

home = st.Page(
    "Ola_Ride_Home.py",
    title="Home",
    icon="🏠",
    default=True
)

filter_page = st.Page(
    "pages/Ola_Ride_Filter.py",
    title="Ride Insights",
    icon="📊"
)

pg = st.navigation(
    [home, filter_page],
    position="sidebar"
)

pg.run()