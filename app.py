import streamlit as st
from supabase import create_client
from datetime import date

# =====================================================
# CONFIG
# =====================================================
SUPABASE_URL = st.secrets["SUPABASE_URL"]
SUPABASE_KEY = st.secrets["SUPABASE_KEY"]

supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

st.set_page_config(
    page_title="Portal Serikat SPD",
    page_icon="🏢",
    layout="centered"
)

# =====================================================
# SESSION STATE
# =====================================================
for key, default in {
    "logged_in": False,
    "user_email": "",
    "user_id": "",
    "access_token": "",
    "refresh_token": "",
}.items():
    if key not in st.session_state:
        st.session_state[key] = default

# Restore session ke Supabase client agar request membawa role 'authenticated'
if st.session_state.logged_in and st.session_state.access_token and st.session_state.refresh_token:
    try:
        supabase.auth.set_session(
            st.session_state.access_token,
            st.session_state.refresh_token
        )
    except Exception:
        st.session_state.logged_in = False

# =====================================================
# HEADER
# =====================================================
try:
    st.image("Logo.jpg", width=250)
except Exception:
    st.warning("File Logo.jpg belum ditemukan di root repository.")

st.title("Portal Serikat SPD")
st.caption("Serikat Pekerja Dankos Farma Jakarta")
st.divider()

# =====================================================
# HALAMAN SETELAH LOGIN
# =====================================================
if st.session_state.logged_in:
    col1, col2 = st.columns([3, 1])
    with col1:
        st.success(f"Selamat datang, {st.session_state.user_email}")
    with col2:
        if st.button("Logout", use_container_width=True):
            try:
                supabase.auth.sign_out()
            except Exception:
                pass
            for key in ["logged_in", "user_email", "user_id", "access_token", "refresh_token"]:
                st.session_state[key] = False if key == "logged_in" else ""
            st.rerun()

    st.divider()
    st.subheader("Lengkapi Biodata Anggota")

    # Ambil daftar departemen aktif
    departments = []
    try:
        dept_response = (
            supabase.table("departments")
            .select("department_name")
            .order("department_name")
            .execute()
        )
        departments = [row["department_name"] for row in (dept_response.data or []) if row.get("department_name")]
    except Exception as e:
        st.error(f"Gagal mengambil daftar departemen: {e}")

    if not departments:
        departments = ["Belum Ada Department"]

    with st.form("biodata_form"):
        nama = st.text_input("Nama Lengkap").strip()
        nik = st.text_input("NIK").strip()
        gender = st.selectbox("Jenis Kelamin", ["Laki-laki", "Perempuan"])
        department = st.selectbox("Departemen", departments)
        join_date = st.date_input(
            "Tanggal Bergabung",
            min_value=date(1980, 1, 1),
            max_value=date.today()
        )
        phone = st.text_input("Nomor HP").strip()
        alamat = st.text_area("Alamat Rumah").strip()
        foto = st.file_uploader(
            "Foto Profil (JPG/PNG)",
            type=["jpg", "jpeg", "png"]
        )
        phone = st.text_input("Nomor HP").strip()
        alamat = st.text_area("Alamat Rumah").strip()

        submitted = st.form_submit_button("Simpan Biodata")

    if submitted:
        if not nama or not nik or not phone or not alamat:
            st.error("Nama Lengkap, NIK, Nomor HP, dan Alamat Rumah wajib diisi.")
        elif department == "Belum Ada Department":
            st.error("Daftar departemen belum tersedia. Hubungi pengurus/admin.")
        else:
            payload = {
                "auth_user_id": st.session_state.user_id,
                "email": st.session_state.user_email,
                "name": nama,
                "nik": nik,
                "gender": gender,
                "department": department,
                "join_date": str(join_date),
                "phone": phone,
                "alamat_rumah": alamat,
                "status": "PENDING",
                "profile_completed": True,
                "profile_verified": False,
                "registration_date": str(date.today()),
            }
            try:
                # Upsert berdasarkan 'nik' agar tidak gagal jika data NIK sudah ada
                supabase.table("members").upsert(payload, on_conflict="nik").execute()
                st.success("Biodata berhasil disimpan.")
            except Exception as e:
                st.error(f"Gagal menyimpan biodata: {e}")

# =====================================================
# LOGIN DAN REGISTER
# =====================================================
else:
    tab1, tab2 = st.tabs(["📝 Sign Up", "🔐 Sign In"])

    with tab1:
        st.subheader("Pendaftaran Anggota")
        with st.form("signup_form"):
            signup_email = st.text_input("Email").strip()
            signup_password = st.text_input("Password", type="password")
            signup_confirm = st.text_input("Konfirmasi Password", type="password")
            daftar_btn = st.form_submit_button("Daftar")

        if daftar_btn:
            if not signup_email:
                st.error("Email wajib diisi")
            elif len(signup_password) < 8:
                st.error("Password minimal 8 karakter")
            elif signup_password != signup_confirm:
                st.error("Konfirmasi password tidak sama")
            else:
                try:
                    supabase.auth.sign_up({
                        "email": signup_email,
                        "password": signup_password,
                    })
                    st.success("Registrasi berhasil. Silakan cek email verifikasi.")
                except Exception as e:
                    st.error(f"Registrasi gagal: {e}")

    with tab2:
        st.subheader("Login Anggota")
        with st.form("signin_form"):
            login_email = st.text_input("Email").strip()
            login_password = st.text_input("Password", type="password")
            masuk_btn = st.form_submit_button("Masuk")

        if masuk_btn:
            if not login_email or not login_password:
                st.error("Email dan password wajib diisi.")
            else:
                try:
                    result = supabase.auth.sign_in_with_password({
                        "email": login_email,
                        "password": login_password,
                    })
                    st.session_state.logged_in = True
                    st.session_state.user_email = result.user.email or ""
                    st.session_state.user_id = str(result.user.id)
                    if result.session:
                        st.session_state.access_token = result.session.access_token
                        st.session_state.refresh_token = result.session.refresh_token
                    st.rerun()
                except Exception as e:
                    st.error(f"Login gagal: {e}")
