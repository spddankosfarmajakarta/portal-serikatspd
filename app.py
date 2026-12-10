import streamlit as st
from supabase import create_client

# =========================
# CONFIG
# =========================

SUPABASE_URL = st.secrets["SUPABASE_URL"]
SUPABASE_KEY = st.secrets["SUPABASE_KEY"]

supabase = create_client(
    SUPABASE_URL,
    SUPABASE_KEY
)

st.set_page_config(
    page_title="Portal Serikat SPD",
    page_icon="🏢",
    layout="centered"
)

# =========================
# HEADER
# =========================

st.image(
    "Logo.png",
    width=250
)

st.title("Portal Serikat SPD")

st.caption(
    "Serikat Pekerja Dankos Farma Jakarta"
)

st.divider()

# =========================
# MENU
# =========================

tab1, tab2 = st.tabs(
    ["📝 Sign Up", "🔐 Sign In"]
)

# =========================
# SIGN UP
# =========================

with tab1:

    st.subheader("Pendaftaran Anggota")

    signup_email = st.text_input(
        "Email",
        key="signup_email"
    )

    signup_password = st.text_input(
        "Password",
        type="password",
        key="signup_password"
    )

    signup_confirm = st.text_input(
        "Konfirmasi Password",
        type="password",
        key="signup_confirm"
    )

    if st.button("Daftar"):

        if not signup_email:

            st.error("Email wajib diisi")

        elif len(signup_password) < 8:

            st.error(
                "Password minimal 8 karakter"
            )

        elif signup_password != signup_confirm:

            st.error(
                "Konfirmasi password tidak sama"
            )

        else:

            try:

                result = supabase.auth.sign_up(
                    {
                        "email": signup_email,
                        "password": signup_password
                    }
                )

                st.success(
                    "Registrasi berhasil. Silakan cek email untuk verifikasi akun."
                )

            except Exception as e:

                st.error(str(e))

# =========================
# SIGN IN
# =========================

with tab2:

    st.subheader("Login Anggota")

    login_email = st.text_input(
        "Email",
        key="login_email"
    )

    login_password = st.text_input(
        "Password",
        type="password",
        key="login_password"
    )

    if st.button("Masuk"):

        try:

            result = supabase.auth.sign_in_with_password(
                {
                    "email": login_email,
                    "password": login_password,
                }
            )

            st.success(
                "Login berhasil"
            )

            st.write(
                f"Selamat datang, {result.user.email}"
            )

            st.write(
                f"User ID: {result.user.id}"
            )

        except Exception as e:

            st.error(str(e))
