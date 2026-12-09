import streamlit as st

st.set_page_config(
    page_title="Portal Serikat Pekerja",
    page_icon="🏢",
    layout="wide"
)

st.title("🏢 Portal Serikat Pekerja")

st.markdown("---")

st.subheader("Menu")

col1, col2, col3 = st.columns(3)

with col1:
    st.button("Daftar Anggota")

with col2:
    st.button("Login")

with col3:
    st.button("Tentang")
