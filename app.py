import streamlit as st
from supabase import create_client
from datetime import date

# =====================================================
# CONFIG
# =====================================================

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

# =====================================================
# SESSION
# =====================================================

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "user_email" not in st.session_state:
    st.session_state.user_email = ""

if "user_id" not in st.session_state:
    st.session_state.user_id = ""

# =====================================================
# HEADER
# =====================================================

st.image("Logo.jpg", width=250)

st.title("Portal Serikat SPD")

st.caption(
    "Serikat Pekerja Dankos Farma Jakarta"
)

st.divider()

# =====================================================
# HALAMAN SETELAH LOGIN
# =====================================================

if st.session_state.logged_in:

    st.success(
        f"Selamat datang, {st.session_state.user_email}"
    )

    if st.button("Logout"):

        st.session_state.logged_in = False
        st.session_state.user_email = ""
        st.session_state.user_id = ""

        st.rerun()

    st.divider()

    st.subheader(
        "Lengkapi Biodata Anggota"
    )

    nama = st.text_input(
        "Nama Lengkap"
    )

    nik = st.text_input(
        "NIK"
    )

    gender = st.selectbox(
        "Jenis Kelamin",
        [
            "Laki-laki",
            "Perempuan"
        ]
    )

    # =========================
    # DEPARTMENT DROPDOWN
    # =========================

    departments = []

    try:

        dept_response = (
            supabase
            .table("departements")
            .select("departement_name")
            .order("departement_name")
            .execute()
        )

        departments = [
            row["department_name"]
            for row in dept_response.data
        ]

    except Exception as e:

        st.error(
            f"Gagal mengambil daftar departemen: {e}"
        )

    if not departments:

        departments = [
            "Belum Ada Department"
        ]

    department = st.selectbox(
        "Departemen",
        departments
    )

    join_date = st.date_input(
        "Tanggal Bergabung"
    )

    phone = st.text_input(
        "Nomor HP"
    )

    alamat = st.text_area(
        "Alamat Rumah"
    )

    if st.button("Simpan Biodata"):

        try:

            supabase.table(
                "members"
            ).insert(
                {
                    "auth_user_id":
                        st.session_state.user_id,

                    "email":
                        st.session_state.user_email,

                    "name":
                        nama,

                    "nik":
                        nik,

                    "gender":
                        gender,

                    "department":
                        department,

                    "join_date":
                        str(join_date),

                    "phone":
                        phone,

                    "alamat_rumah":
                        alamat,

                    "status":
                        "PENDING",

                    "profile_completed":
                        True,

                    "profile_verified":
                        False,

                    "registration_date":
                        str(date.today())
                }
            ).execute()

            st.success(
                "Biodata berhasil disimpan"
            )

        except Exception as e:

            st.error(str(e))

# =====================================================
# LOGIN DAN REGISTER
# =====================================================

else:

    tab1, tab2 = st.tabs(
        [
            "📝 Sign Up",
            "🔐 Sign In"
        ]
    )

    # =========================
    # SIGN UP
    # =========================

    with tab1:

        st.subheader(
            "Pendaftaran Anggota"
        )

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

                st.error(
                    "Email wajib diisi"
                )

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

                    supabase.auth.sign_up(
                        {
                            "email":
                                signup_email,

                            "password":
                                signup_password
                        }
                    )

                    st.success(
                        "Registrasi berhasil. Silakan cek email verifikasi."
                    )

                except Exception as e:

                    st.error(
                        str(e)
                    )

    # =========================
    # SIGN IN
    # =========================

    with tab2:

        st.subheader(
            "Login Anggota"
        )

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
                        "email":
                            login_email,

                        "password":
                            login_password
                    }
                )

                st.session_state.logged_in = True

                st.session_state.user_email = (
                    result.user.email
                )

                st.session_state.user_id = (
                    result.user.id
                )

                st.rerun()

            except Exception as e:

                st.error(
                    str(e)
                )
