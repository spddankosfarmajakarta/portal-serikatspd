import streamlit as st
from supabase import create_client

SUPABASE_URL = st.secrets["SUPABASE_URL"]
SUPABASE_KEY = st.secrets["SUPABASE_KEY"]

supabase = create_client(
    SUPABASE_URL,
    SUPABASE_KEY
)

st.title("🏢 Portal Serikat Pekerja")

tab1, tab2 = st.tabs(["Sign Up", "Sign In"])

# -----------------------
# SIGN UP
# -----------------------

with tab1:

    st.subheader("Daftar Anggota")

    signup_email = st.text_input(
        "Email",
        key="signup_email"
    )

    signup_password = st.text_input(
        "Password",
        type="password",
        key="signup_password"
    )

    if st.button("Daftar"):

        try:

            supabase.auth.sign_up(
                {
                    "email": signup_email,
                    "password": signup_password,
                }
            )

            st.success(
                "Registrasi berhasil. Silakan cek email."
            )

        except Exception as e:

            st.error(str(e))

# -----------------------
# SIGN IN
# -----------------------

with tab2:

    st.subheader("Login")

    login_email = st.text_input(
        "Email Login",
        key="login_email"
    )

    login_password = st.text_input(
        "Password Login",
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

            st.success("Login berhasil")

            st.json(
                {
                    "email":
                    result.user.email
                }
            )

        except Exception as e:

            st.error(str(e))
