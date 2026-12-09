import streamlit as st

st.set_page_config(
    page_title="Portal Serikat Pekerja",
    page_icon="🏢",
    layout="centered"
)

st.title("🏢 Portal Serikat Pekerja")

tab1, tab2 = st.tabs(["Daftar", "Login"])

with tab1:
    st.header("Daftar Anggota")

    email = st.text_input("Email", key="reg_email")
    password = st.text_input(
        "Password",
        type="password",
        key="reg_password"
    )

    confirm_password = st.text_input(
        "Konfirmasi Password",
        type="password",
        key="reg_confirm"
    )

    if st.button("Daftar"):

        if not email:
            st.error("Email wajib diisi")

        elif len(password) < 8:
            st.error("Password minimal 8 karakter")

        elif password != confirm_password:
            st.error("Konfirmasi password tidak sama")

        else:
            st.success("Validasi berhasil")

with tab2:
    st.header("Login")

    st.text_input("Email", key="login_email")

    st.text_input(
        "Password",
        type="password",
        key="login_password"
    )

    st.button("Masuk")
