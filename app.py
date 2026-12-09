import streamlit as st
from supabase import create_client

SUPABASE_URL = st.secrets["SUPABASE_URL"]
SUPABASE_KEY = st.secrets["SUPABASE_KEY"]

supabase = create_client(
    SUPABASE_URL,
    SUPABASE_KEY
)

st.title("🏢 Portal Serikat Pekerja")

email = st.text_input("Email")

password = st.text_input(
    "Password",
    type="password"
)

if st.button("Daftar"):

    try:

        result = supabase.auth.sign_up(
            {
                "email": email,
                "password": password,
            }
        )

        st.success(
            "Registrasi berhasil. Silakan cek email untuk verifikasi."
        )

    except Exception as e:

        st.error(str(e))
