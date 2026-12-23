import streamlit as st
import streamlit.components.v1 as components
from supabase import create_client
from streamlit_cookies_controller import CookieController
from datetime import date, datetime, timezone
import pandas as pd
import altair as alt
import smtplib
from email.message import EmailMessage
import uuid
import json

# =====================================================
# KONFIGURASI HALAMAN & COOKIE CONTROLLER
# =====================================================
st.set_page_config(
    page_title="Portal Serikat SPD",
    page_icon="🏢",
    layout="wide",
    initial_sidebar_state="expanded",
)

cookies = CookieController()

SUPABASE_URL = st.secrets["SUPABASE_URL"]
SUPABASE_KEY = st.secrets["SUPABASE_KEY"]
ADMIN_EMAIL = st.secrets.get("ADMIN_EMAIL", "spddankosfarma@gmail.com")

supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

UNION_POSITIONS = [
    "Anggota",
    "Ketua",
    "Wakil Ketua",
    "Sekretaris",
    "Bendahara",
    "Pengurus",
    "Bidang Advokasi",
    "Bidang Hubungan Industrial",
    "Koordinator",
    "Seksi Keorganisasian",
    "Seksi kerohanian",
    "Seksi keamanan",
    "Seksi Olahraga",
    "Seksi Seni & Budaya",
    "Penasehat",
    "humas",
]

USER_ROLES = ["anggota", "pengurus", "bendahara", "sekretaris", "admin"]

# =====================================================
# SESSION STATE & PEMULIHAN SESI SAAT REFRESH
# =====================================================
defaults = {
    "logged_in": False,
    "user_email": "",
    "user_id": "",
    "access_token": "",
    "refresh_token": "",
    "user_role": "anggota",
    "union_position": "Anggota",
    "theme_mode": "Putih (Terang)",
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

saved_theme = cookies.get("spd_theme")
if saved_theme in ["Putih (Terang)", "Hitam (Gelap)"]:
    st.session_state.theme_mode = saved_theme

if not st.session_state.logged_in:
    saved_rt = cookies.get("spd_refresh_token")
    if saved_rt:
        try:
            refreshed = supabase.auth.refresh_session(saved_rt)
            if refreshed and refreshed.user and refreshed.session:
                st.session_state.logged_in = True
                st.session_state.user_email = refreshed.user.email or ""
                st.session_state.user_id = str(refreshed.user.id)
                st.session_state.access_token = refreshed.session.access_token
                st.session_state.refresh_token = refreshed.session.refresh_token
                cookies.set(
                    "spd_refresh_token",
                    refreshed.session.refresh_token,
                    max_age=60 * 60 * 24 * 7,
                )
        except Exception:
            cookies.remove("spd_refresh_token")
elif st.session_state.access_token and st.session_state.refresh_token:
    try:
        supabase.auth.set_session(
            st.session_state.access_token,
            st.session_state.refresh_token,
        )
    except Exception:
        st.session_state.logged_in = False


# =====================================================
# TEMA MODIS (HITAM / PUTIH) + ORNAMEN BIRU + KONTRAS TAJAM
# =====================================================
def apply_custom_theme(mode: str):
    is_dark = mode == "Hitam (Gelap)"
    if is_dark:
        bg_main = "#090D16"
        bg_surface = "#111827"
        bg_sidebar = "#0D1322"
        text_primary = "#F8FAFC"
        text_muted = "#CBD5E1"
        border_color = "#334155"
        blue_primary = "#3B82F6"
        blue_secondary = "#1D4ED8"
        blue_soft_bg = "rgba(59, 130, 246, 0.18)"
        blue_badge_text = "#93C5FD"
        input_bg = "#162033"
        hover_bg = "#1E3A8A"
    else:
        bg_main = "#F8FAFC"
        bg_surface = "#FFFFFF"
        bg_sidebar = "#F1F5F9"
        text_primary = "#0F172A"
        text_muted = "#334155"
        border_color = "#CBD5E1"
        blue_primary = "#2563EB"
        blue_secondary = "#1E40AF"
        blue_soft_bg = "rgba(37, 99, 235, 0.12)"
        blue_badge_text = "#1D4ED8"
        input_bg = "#FFFFFF"
        hover_bg = "#DBEAFE"

    st.markdown(
        f"""
        <style>
        .stApp {{
            background-color: {bg_main};
            color: {text_primary};
        }}
        [data-testid="stHeader"] {{
            background: transparent;
        }}
        [data-testid="stSidebar"] {{
            background-color: {bg_sidebar};
            border-right: 1px solid {border_color};
        }}
        [data-testid="stSidebar"] * {{
            color: {text_primary};
        }}
        h1, h2, h3, h4, p, label, span, div {{
            color: {text_primary};
        }}
        .stCaption, small {{
            color: {text_muted} !important;
        }}

        code {{
            background-color: {blue_soft_bg} !important;
            color: {blue_badge_text} !important;
            border: 1px solid {blue_primary};
            border-radius: 6px;
            padding: 2px 6px;
            font-weight: 700;
        }}

        [data-testid="stAlert"] {{
            background-color: {bg_surface} !important;
            color: {text_primary} !important;
            border: 1px solid {border_color} !important;
            border-left: 5px solid {blue_primary} !important;
            border-radius: 10px !important;
        }}
        [data-testid="stAlert"] * {{
            color: {text_primary} !important;
        }}

        .spd-top-accent {{
            height: 6px;
            width: 100%;
            background: linear-gradient(90deg, {blue_secondary}, {blue_primary}, #38BDF8);
            border-radius: 999px;
            margin-bottom: 14px;
            box-shadow: 0 2px 10px {blue_soft_bg};
        }}
        .spd-hero-card {{
            background: {bg_surface};
            border: 1px solid {border_color};
            border-left: 5px solid {blue_primary};
            border-radius: 14px;
            padding: 16px 20px;
            box-shadow: 0 4px 16px {blue_soft_bg};
        }}
        .spd-badge-blue {{
            display: inline-block;
            background: {blue_soft_bg};
            color: {blue_badge_text} !important;
            border: 1px solid {blue_primary};
            font-size: 12px;
            font-weight: 700;
            padding: 3px 10px;
            border-radius: 999px;
            margin-top: 4px;
        }}

        [data-testid="stMetric"] {{
            background-color: {bg_surface};
            border: 1px solid {border_color};
            border-top: 3px solid {blue_primary};
            border-radius: 12px;
            padding: 14px 16px;
            box-shadow: 0 2px 10px {blue_soft_bg};
        }}
        [data-testid="stMetricValue"] {{
            color: {blue_primary} !important;
            font-weight: 700;
        }}
        [data-testid="stVerticalBlockBorderWrapper"] {{
            background-color: {bg_surface};
            border-color: {border_color} !important;
            border-radius: 14px !important;
        }}

        .stButton > button, [data-testid="stFormSubmitButton"] > button, [data-testid="stDownloadButton"] > button {{
            background: linear-gradient(135deg, {blue_primary}, {blue_secondary}) !important;
            color: #FFFFFF !important;
            border: none !important;
            border-radius: 10px !important;
            font-weight: 600 !important;
            padding: 0.5rem 1.1rem !important;
            transition: all 0.2s ease;
            box-shadow: 0 4px 12px {blue_soft_bg};
        }}
        .stButton > button *, [data-testid="stFormSubmitButton"] > button *, [data-testid="stDownloadButton"] > button * {{
            color: #FFFFFF !important;
        }}

        input, textarea, [data-baseweb="select"] > div {{
            background-color: {input_bg} !important;
            color: {text_primary} !important;
            border-color: {border_color} !important;
            border-radius: 10px !important;
        }}
        [data-baseweb="select"] span, [data-baseweb="select"] div {{
            color: {text_primary} !important;
        }}
        [data-baseweb="popover"],
        [data-baseweb="popover"] > div,
        ul[role="listbox"],
        div[role="listbox"] {{
            background-color: {input_bg} !important;
            color: {text_primary} !important;
            border: 1px solid {blue_primary} !important;
            border-radius: 10px !important;
        }}
        li[role="option"],
        div[role="option"] {{
            background-color: {input_bg} !important;
            color: {text_primary} !important;
        }}
        li[role="option"]:hover,
        div[role="option"]:hover,
        li[role="option"][aria-selected="true"],
        div[role="option"][aria-selected="true"] {{
            background-color: {hover_bg} !important;
            color: {text_primary} !important;
            font-weight: 600 !important;
        }}

        button[data-baseweb="tab"][aria-selected="true"] {{
            color: {blue_primary} !important;
            border-bottom-color: {blue_primary} !important;
            font-weight: 700 !important;
        }}

        .member-card {{
            background: {bg_surface};
            border: 1px solid {border_color};
            border-bottom: 3px solid {blue_primary};
            border-radius: 14px;
            padding: 12px;
            text-align: center;
            box-shadow: 0 4px 12px {blue_soft_bg};
            margin-bottom: 12px;
        }}
        .member-avatar {{
            width: 88px;
            height: 88px;
            border-radius: 50%;
            object-fit: cover;
            border: 3px solid {blue_primary};
            margin: 0 auto 8px auto;
            display: block;
        }}
        .member-avatar-placeholder {{
            width: 88px;
            height: 88px;
            border-radius: 50%;
            background: linear-gradient(135deg, {blue_primary}, {blue_secondary});
            color: #FFFFFF !important;
            font-size: 28px;
            font-weight: 700;
            line-height: 88px;
            margin: 0 auto 8px auto;
            text-align: center;
        }}

        .trx-row-card {{
            background: {bg_surface};
            border: 1px solid {border_color};
            border-left: 4px solid {blue_primary};
            border-radius: 12px;
            padding: 12px 16px;
            margin-bottom: 10px;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


apply_custom_theme(st.session_state.theme_mode)


# =====================================================
# FUNGSI BANTUAN: EMAIL ADMIN, STORAGE, PROFIL & ROLE
# =====================================================
def send_pending_signup_email(applicant: dict) -> tuple[bool, str]:
    smtp_host = st.secrets.get("SMTP_HOST", "")
    smtp_port = int(st.secrets.get("SMTP_PORT", 587))
    smtp_user = st.secrets.get("SMTP_USER", "")
    smtp_password = st.secrets.get("SMTP_PASSWORD", "")

    subject = f"[Portal Serikat SPD] Pengajuan Posisi PENDING - {applicant.get('name', '-')}"
    body = (
        "Halo Admin Serikat Pekerja Dankos Farma,\n\n"
        "Terdapat pendaftaran / pengajuan posisi baru dengan status PENDING:\n"
        f"- Nama Lengkap   : {applicant.get('name', '-')}\n"
        f"- NIK            : {applicant.get('nik', '-')}\n"
        f"- Email          : {applicant.get('email', '-')}\n"
        f"- Departemen     : {applicant.get('department', '-')}\n"
        f"- Jenis Kelamin  : {applicant.get('gender', '-')}\n"
        f"- union_position : {applicant.get('union_position', 'Anggota')}\n"
        f"- Status         : PENDING (profile_verified = false)\n\n"
        "Silakan login ke Portal Serikat SPD pada menu '3. Atur Role & Posisi' untuk meninjau dan memverifikasi.\n"
    )

    if not smtp_host or not smtp_user or not smtp_password:
        return False, (
            f"Konfigurasi SMTP belum diisi di secrets. Notifikasi pengajuan untuk **{ADMIN_EMAIL}** "
            f"sudah dicatat pada data `PENDING`."
        )

    try:
        msg = EmailMessage()
        msg["Subject"] = subject
        msg["From"] = smtp_user
        msg["To"] = ADMIN_EMAIL
        msg.set_content(body)

        with smtplib.SMTP(smtp_host, smtp_port, timeout=15) as server:
            server.starttls()
            server.login(smtp_user, smtp_password)
            server.send_message(msg)
        return True, f"Notifikasi pengajuan PENDING telah dikirim ke email admin ({ADMIN_EMAIL})."
    except Exception as e:
        return False, f"Data PENDING tersimpan, namun pengiriman email ke {ADMIN_EMAIL} gagal: {e}"


def upload_file(bucket_name: str, folder: str, uploaded_file) -> str | None:
    if uploaded_file is None:
        return None
    ext = uploaded_file.name.split(".")[-1].lower()
    file_path = f"{folder}/{uuid.uuid4()}.{ext}"
    supabase.storage.from_(bucket_name).upload(
        file=uploaded_file.getvalue(),
        path=file_path,
        file_options={
            "content-type": uploaded_file.type or "application/octet-stream",
            "upsert": "false",
        },
    )
    if bucket_name == "receipts-image":
        signed = supabase.storage.from_(bucket_name).create_signed_url(file_path, 60 * 60 * 24 * 7)
        return signed.get("signedURL") or signed.get("signed_url") or file_path
    return supabase.storage.from_(bucket_name).get_public_url(file_path)


def get_user_role(user_id: str, email: str) -> str:
    if (email or "").strip().lower() == ADMIN_EMAIL.strip().lower():
        return "admin"
    try:
        res = supabase.table("users").select("role").eq("email", email).limit(1).execute()
        if res.data and res.data[0].get("role"):
            return str(res.data[0]["role"]).strip().lower()
    except Exception:
        pass
    return "anggota"


def get_current_member(user_id: str, email: str) -> dict | None:
    try:
        res = supabase.table("members").select("*").eq("auth_user_id", user_id).limit(1).execute()
        if res.data:
            return res.data[0]
        res_e = supabase.table("members").select("*").eq("email", email).limit(1).execute()
        if res_e.data:
            return res_e.data[0]
    except Exception:
        pass
    return None


def fetch_activity_slides() -> list[dict]:
    slides = []
    try:
        res = supabase.table("activities").select("*").order("created_at", desc=True).limit(8).execute()
        for row in (res.data or []):
            img_url = row.get("cover_image_url") or row.get("image_url") or row.get("photo_url")
            if img_url:
                slides.append({
                    "title": row.get("title") or row.get("name") or "Kegiatan Serikat",
                    "subtitle": str(row.get("activity_date") or row.get("event_date") or ""),
                    "url": img_url,
                })
    except Exception:
        pass

    if not slides:
        try:
            files = supabase.storage.from_("activity-images").list()
            for f in (files or []):
                fname = f.get("name")
                if fname and not fname.startswith("."):
                    slides.append({
                        "title": "Dokumentasi Kegiatan",
                        "subtitle": fname,
                        "url": supabase.storage.from_("activity-images").get_public_url(fname),
                    })
        except Exception:
            pass
    return slides


def render_auto_carousel(slides: list[dict]):
    if not slides:
        st.info("Belum ada foto kegiatan di `activities` / `activity-images`.")
        return

    slides_json = json.dumps(slides)
    html_code = f"""
    <div style="position:relative; width:100%; height:175px; border-radius:14px; overflow:hidden; border:2px solid #2563EB; background:#0F172A; box-shadow:0 6px 18px rgba(37,99,235,0.2);">
        <img id="spd-slide-img" src="" alt="Kegiatan" style="width:100%; height:100%; object-fit:cover; display:block;" />
        <div style="position:absolute; bottom:0; left:0; right:0; padding:10px 14px; background:linear-gradient(transparent, rgba(9,13,22,0.88)); color:#fff; font-family:sans-serif;">
            <div id="spd-slide-title" style="font-size:14px; font-weight:700; line-height:1.2; color:#93C5FD;"></div>
            <div id="spd-slide-sub" style="font-size:11px; opacity:0.9; margin-top:2px; color:#F8FAFC;"></div>
        </div>
    </div>
    <script>
        const slides = {slides_json};
        let idx = 0;
        const imgEl = document.getElementById("spd-slide-img");
        const titleEl = document.getElementById("spd-slide-title");
        const subEl = document.getElementById("spd-slide-sub");

        function showSlide(i) {{
            if (!slides || slides.length === 0) return;
            const item = slides[i % slides.length];
            imgEl.src = item.url;
            titleEl.textContent = item.title || "Kegiatan";
            subEl.textContent = item.subtitle || "";
        }}

        showSlide(0);
        if (slides.length > 1) {{
            setInterval(() => {{
                idx = (idx + 1) % slides.length;
                showSlide(idx);
            }}, 3500);
        }}
    </script>
    """
    components.html(html_code, height=190)


def get_departments() -> list[str]:
    try:
        res = supabase.table("departments").select("department_name").order("department_name").execute()
        depts = [r["department_name"] for r in (res.data or []) if r.get("department_name")]
        if depts:
            return depts
    except Exception:
        pass
    return ["Umum"]


def render_member_photo_grid(members: list[dict]):
    if not members:
        st.info("Belum ada data anggota yang terdaftar.")
        return

    cols_per_row = 4
    for i in range(0, len(members), cols_per_row):
        row_items = members[i : i + cols_per_row]
        cols = st.columns(cols_per_row)
        for idx, m in enumerate(row_items):
            with cols[idx]:
                name = m.get("name") or "Anggota"
                pos = m.get("union_position") or "Anggota"
                dept = m.get("department") or "-"
                photo = m.get("photo_url")
                initial = name.strip()[0].upper() if name.strip() else "A"

                if photo:
                    avatar_html = f'<img src="{photo}" class="member-avatar" alt="{name}" />'
                else:
                    avatar_html = f'<div class="member-avatar-placeholder">{initial}</div>'

                st.markdown(
                    f"""
                    <div class="member-card">
                        {avatar_html}
                        <div style="font-weight:700; font-size:14px; margin-bottom:2px;">{name}</div>
                        <div class="spd-badge-blue">{pos}</div>
                        <div style="font-size:12px; opacity:0.8; margin-top:6px;">{dept}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )


def is_image_url(url: str) -> bool:
    clean = (url or "").split("?")[0].lower()
    return clean.endswith((".png", ".jpg", ".jpeg", ".webp", ".gif"))


# =====================================================
# TOP BAR: PILIHAN TEMA HITAM / PUTIH + HEADER
# =====================================================
st.markdown('<div class="spd-top-accent"></div>', unsafe_allow_html=True)

t_col1, t_col2 = st.columns([4, 1.4], vertical_alignment="center")
with t_col2:
    chosen_theme = st.selectbox(
        "Tema Tampilan",
        ["Putih (Terang)", "Hitam (Gelap)"],
        index=0 if st.session_state.theme_mode == "Putih (Terang)" else 1,
        label_visibility="collapsed",
        key="theme_selector",
    )
    if chosen_theme != st.session_state.theme_mode:
        st.session_state.theme_mode = chosen_theme
        cookies.set("spd_theme", chosen_theme, max_age=60 * 60 * 24 * 30)
        st.rerun()

h1, h2, h3 = st.columns([1.1, 2.3, 2.6], vertical_alignment="center")

with h1:
    try:
        st.image("Logo.jpg", width=135)
    except Exception:
        st.info("Logo.jpg")

with h2:
    st.markdown(
        """
        <div class="spd-hero-card">
            <div style="font-size:22px; font-weight:800; letter-spacing:-0.3px;">Portal Serikat SPD</div>
            <div style="font-size:13px; opacity:0.85; margin-top:2px;">Serikat Pekerja Dankos Farma Jakarta</div>
            <span class="spd-badge-blue">Solidaritas • Transparansi • Kesejahteraan</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

with h3:
    render_auto_carousel(fetch_activity_slides())

st.divider()

# =====================================================
# HALAMAN LOGIN & SIGN UP (PENGAJUAN PENDING)
# =====================================================
if not st.session_state.logged_in:
    col_pad_l, col_auth, col_pad_r = st.columns([1, 2.2, 1])
    with col_auth:
        tab_login, tab_signup = st.tabs(["🔐 Sign In", "📝 Sign Up (Pengajuan Pending)"])

        with tab_login:
            st.subheader("Masuk ke Portal")
            with st.form("signin_form"):
                login_email = st.text_input("Email", key="si_email").strip()
                login_password = st.text_input("Password", type="password", key="si_pass")
                masuk_btn = st.form_submit_button("Masuk", use_container_width=True)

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
                            cookies.set(
                                "spd_refresh_token",
                                result.session.refresh_token,
                                max_age=60 * 60 * 24 * 7,
                            )

                        role_val = get_user_role(st.session_state.user_id, st.session_state.user_email)
                        st.session_state.user_role = role_val

                        try:
                            supabase.table("users").update({
                                "last_login": datetime.now(timezone.utc).isoformat()
                            }).eq("email", st.session_state.user_email).execute()
                        except Exception:
                            pass

                        st.rerun()
                    except Exception as e:
                        st.error(f"Login gagal: {e}")

        with tab_signup:
            st.subheader("Pendaftaran Anggota (Status Awal: PENDING)")
            st.caption(
                f"Pengajuan `union_position` akan berstatus **PENDING** dan notifikasinya dikirim ke `{ADMIN_EMAIL}`."
            )
            departments_list = get_departments()

            with st.form("signup_form"):
                su_nama = st.text_input("Nama Lengkap", key="su_nama").strip()
                su_nik = st.text_input("NIK", key="su_nik").strip()
                su_gender = st.selectbox("Jenis Kelamin", ["Laki-laki", "Perempuan"], key="su_gender")
                su_dept = st.selectbox("Departemen", departments_list, key="su_dept")
                su_union_pos = st.selectbox("Pilihan union_position", UNION_POSITIONS, key="su_union_pos")
                su_phone = st.text_input("Nomor HP", key="su_phone").strip()
                su_alamat = st.text_area("Alamat Rumah", key="su_alamat").strip()
                su_foto = st.file_uploader(
                    "Upload Foto Profil (`member-photos`, Opsional)",
                    type=["jpg", "jpeg", "png"],
                    key="su_foto",
                )
                su_email = st.text_input("Email", key="su_email").strip()
                su_password = st.text_input("Password", type="password", key="su_pass")
                su_confirm = st.text_input("Konfirmasi Password", type="password", key="su_conf")
                daftar_btn = st.form_submit_button("Daftar & Ajukan (PENDING)", use_container_width=True)

            if daftar_btn:
                if not su_nama or not su_nik or not su_email:
                    st.error("Nama Lengkap, NIK, dan Email wajib diisi.")
                elif len(su_password) < 8:
                    st.error("Password minimal 8 karakter.")
                elif su_password != su_confirm:
                    st.error("Konfirmasi password tidak sama.")
                else:
                    try:
                        auth_res = supabase.auth.sign_up({
                            "email": su_email,
                            "password": su_password,
                        })
                        new_uid = str(auth_res.user.id) if auth_res and auth_res.user else None

                        photo_url = None
                        photo_warn = ""
                        if su_foto is not None:
                            try:
                                folder_key = new_uid or su_nik
                                photo_url = upload_file("member-photos", folder_key, su_foto)
                            except Exception as photo_err:
                                photo_warn = f"Upload foto profil gagal ({photo_err}), data anggota tetap disimpan."

                        member_payload = {
                            "auth_user_id": new_uid,
                            "email": su_email,
                            "name": su_nama,
                            "nik": su_nik,
                            "gender": su_gender,
                            "department": su_dept,
                            "union_position": su_union_pos,
                            "phone": su_phone,
                            "alamat_rumah": su_alamat,
                            "photo_url": photo_url,
                            "status": "PENDING",
                            "profile_completed": True,
                            "profile_verified": False,
                            "registration_date": str(date.today()),
                        }
                        supabase.table("members").upsert(member_payload, on_conflict="nik").execute()

                        try:
                            supabase.table("users").upsert({
                                "email": su_email,
                                "role": "anggota",
                                "is_active": True,
                            }, on_conflict="email").execute()
                        except Exception:
                            pass

                        ok_mail, info_mail = send_pending_signup_email(member_payload)
                        st.success("Pendaftaran berhasil disimpan dengan status **PENDING**.")
                        if photo_warn:
                            st.warning(photo_warn)
                        if ok_mail:
                            st.info(info_mail)
                        else:
                            st.warning(info_mail)
                    except Exception as e:
                        st.error(f"Registrasi gagal: {e}")

    st.stop()

# =====================================================
# AMBIL PROFIL & ROLE TERKINI SETELAH LOGIN
# =====================================================
current_role = get_user_role(st.session_state.user_id, st.session_state.user_email)
st.session_state.user_role = current_role

current_member = get_current_member(st.session_state.user_id, st.session_state.user_email)
current_union_pos = (current_member.get("union_position") if current_member else None) or "Anggota"
st.session_state.union_position = current_union_pos

is_pengurus = (
    current_role != "anggota"
    or str(current_union_pos).strip().lower() != "anggota"
)

# =====================================================
# SIDEBAR KIRI: PROFIL RINGKAS + NAVIGASI
# =====================================================
with st.sidebar:
    st.markdown("### Profil Pengguna")
    if current_member and current_member.get("photo_url"):
        st.image(current_member["photo_url"], width=90)
    st.markdown(f"**{(current_member.get('name') if current_member else None) or st.session_state.user_email}**")
    st.caption(f"Email: {st.session_state.user_email}")
    st.caption(f"Role: **`{current_role}`** | Posisi: **`{current_union_pos}`**")

    st.divider()
    st.markdown("### Navigasi Menu")
    menu_pilihan = st.radio(
        "Pilih Menu",
        [
            "1. Dashboard",
            "2. Keluhan / Saran",
            "3. Atur Role & Posisi",
            "4. Keuangan",
            "5. Data Anggota & Ubah Info",
            "6. Ubah Profil Sendiri",
            "7. Update Kegiatan"
        ],
        key="sidebar_menu v2",
    )

    st.divider()
    if st.button("Logout", use_container_width=True, key="btn_logout_sidebar"):
        try:
            supabase.auth.sign_out()
        except Exception:
            pass
        cookies.remove("spd_refresh_token")
        for k, v in defaults.items():
            if k != "theme_mode":
                st.session_state[k] = v
        st.rerun()

# Ambil data members sekali
members_data = []
try:
    m_res = supabase.table("members").select("*").order("name").execute()
    members_data = m_res.data or []
except Exception as e:
    st.error(f"Gagal mengambil data `members`: {e}")

df_members = pd.DataFrame(members_data) if members_data else pd.DataFrame()

# =====================================================
# 1. DASHBOARD + PARETO DEPARTEMEN + GENDER + GALERI
# =====================================================
if menu_pilihan == "1. Dashboard":
    st.header("1. Dashboard")

    total_m = len(df_members)
    laki_m = int((df_members["gender"] == "Laki-laki").sum()) if not df_members.empty and "gender" in df_members.columns else 0
    perempuan_m = int((df_members["gender"] == "Perempuan").sum()) if not df_members.empty and "gender" in df_members.columns else 0

    c1, c2, c3 = st.columns(3)
    c1.metric("Total Anggota", total_m)
    c2.metric("Laki-laki", laki_m)
    c3.metric("Perempuan", perempuan_m)

    max_gender_val = max(laki_m, perempuan_m, 1)
    dept_counts_raw = (
        df_members["department"].fillna("Tidak Diketahui").value_counts()
        if not df_members.empty and "department" in df_members.columns
        else pd.Series(dtype=int)
    )
    max_dept_val = int(dept_counts_raw.max()) if not dept_counts_raw.empty else 1
    shared_max_count = max(max_gender_val, max_dept_val, 1)

    g_col1, g_col2 = st.columns(2)

    with g_col1:
        st.subheader("Grafik Pareto Jumlah Anggota per Departemen")
        if not dept_counts_raw.empty:
            pareto_df = dept_counts_raw.reset_index()
            pareto_df.columns = ["Departemen", "Jumlah"]
            pareto_df = pareto_df.sort_values("Jumlah", ascending=False).reset_index(drop=True)
            pareto_df["Kumulatif"] = pareto_df["Jumlah"].cumsum()
            total_dept = pareto_df["Jumlah"].sum()
            pareto_df["Kumulatif_Pct"] = (pareto_df["Kumulatif"] / total_dept * 100) if total_dept > 0 else 0

            bars = (
                alt.Chart(pareto_df)
                .mark_bar(color="#2563EB", cornerRadiusTopLeft=4, cornerRadiusTopRight=4)
                .encode(
                    x=alt.X("Departemen:N", sort="-y", title="Departemen"),
                    y=alt.Y("Jumlah:Q", title="Jumlah Anggota", scale=alt.Scale(domain=[0, shared_max_count])),
                    tooltip=["Departemen", "Jumlah", alt.Tooltip("Kumulatif_Pct:Q", format=".1f", title="Kumulatif (%)")],
                )
            )
            line = (
                alt.Chart(pareto_df)
                .mark_line(color="#F59E0B", strokeWidth=2.5, point=alt.OverlayMarkDef(color="#F59E0B", size=55))
                .encode(
                    x=alt.X("Departemen:N", sort="-y"),
                    y=alt.Y("Kumulatif_Pct:Q", title="Persentase Kumulatif (%)", scale=alt.Scale(domain=[0, 100])),
                    tooltip=["Departemen", alt.Tooltip("Kumulatif_Pct:Q", format=".1f", title="Kumulatif (%)")],
                )
            )
            pareto_chart = alt.layer(bars, line).resolve_scale(y="independent").properties(height=300)
            st.altair_chart(pareto_chart, use_container_width=True)
        else:
            st.info("Belum ada data departemen anggota.")

    with g_col2:
        st.subheader("Jumlah Anggota Berdasarkan Gender")
        if not df_members.empty and "gender" in df_members.columns:
            gender_df = df_members["gender"].fillna("Tidak Diketahui").value_counts().reset_index()
            gender_df.columns = ["Gender", "Jumlah"]

            gender_chart = (
                alt.Chart(gender_df)
                .mark_bar(color="#3B82F6", cornerRadiusTopLeft=4, cornerRadiusTopRight=4)
                .encode(
                    x=alt.X("Gender:N", title="Gender"),
                    y=alt.Y("Jumlah:Q", title="Jumlah Anggota", scale=alt.Scale(domain=[0, shared_max_count])),
                    tooltip=["Gender", "Jumlah"],
                )
                .properties(height=300)
            )
            st.altair_chart(gender_chart, use_container_width=True)
        else:
            st.info("Belum ada data gender anggota.")

    st.divider()
    st.subheader("Struktur Kepengurusan Terverifikasi")
    struktur_verified = [
        m for m in members_data
        if str(m.get("union_position") or "Anggota").strip().lower() != "anggota"
        and bool(m.get("profile_verified")) is True
    ]
    if not struktur_verified:
        st.info("Belum ada pengurus terverifikasi (`profile_verified = true` & `union_position != 'Anggota'`).")
    else:
        render_member_photo_grid(struktur_verified)

    st.divider()
    st.subheader("Daftar Foto Seluruh Anggota")
    filter_dept = st.selectbox(
        "Filter Departemen",
        ["Semua Departemen"] + sorted(list({m.get("department") for m in members_data if m.get("department")})),
        key="dash_filter_dept",
    )
    filtered_members = (
        members_data
        if filter_dept == "Semua Departemen"
        else [m for m in members_data if m.get("department") == filter_dept]
    )
    render_member_photo_grid(filtered_members)

# =====================================================
# 2. KELUHAN / SARAN
# =====================================================
elif menu_pilihan == "2. Keluhan / Saran":
    st.header("2. Keluhan / Saran")

    actor_email = str(st.session_state.get("user_email") or "").strip()
    role_norm = str(current_role or "").strip().lower()
    union_norm = str(current_union_pos or "").strip().lower()

    is_admin = role_norm == "admin"
    is_anggota = (role_norm == "anggota") and (
        union_norm not in ["ketua", "wakil ketua", "sekretaris", "bendahara"]
    )
    can_close_complaint = not is_anggota

    # Resolve member_id (NOT NULL di public.complaints)
    resolved_member_id = st.session_state.get("member_id")
    if not resolved_member_id and "current_member_id" in globals():
        resolved_member_id = current_member_id
    if not resolved_member_id and actor_email:
        try:
            m_res = (
                supabase.table("members")
                .select("id")
                .ilike("email", actor_email)
                .limit(1)
                .execute()
            )
            if m_res.data:
                resolved_member_id = m_res.data[0].get("id")
        except Exception:
            resolved_member_id = None

    with st.form("form_keluhan"):
        kategori = st.selectbox("Kategori", ["Keluhan", "Saran", "Aspirasi"])
        judul = st.text_input("Judul").strip()
        isi = st.text_area("Isi Keluhan / Saran").strip()
        lampiran = st.file_uploader(
            "Lampiran Foto / Bukti (opsional)",
            type=["jpg", "jpeg", "png", "pdf"],
        )
        kirim_anonim = st.checkbox(
            "Kirim sebagai anonim (sembunyikan identitas di tampilan)",
            value=False,
        )
        kirim_btn = st.form_submit_button("Kirim")

    if kirim_btn:
        if not judul or not isi:
            st.error("Judul dan isi wajib diisi.")
        elif resolved_member_id is None:
            st.error("`member_id` tidak ditemukan untuk akun ini. Pastikan email terdaftar di tabel `members`.")
        else:
            try:
                attachment_url = None
                if lampiran is not None:
                    upload_owner = str(st.session_state.get("user_id") or resolved_member_id)
                    for bucket_name in ["complaints-attachments", "receipts-image"]:
                        try:
                            attachment_url = upload_file(bucket_name, upload_owner, lampiran)
                            break
                        except Exception:
                            attachment_url = None
                    if attachment_url is None:
                        st.warning("Lampiran gagal diunggah ke storage; tiket tetap disimpan tanpa lampiran.")

                formatted_message = f"[{kategori}] {isi}"
                payload = {
                    "member_id": int(resolved_member_id),
                    "title": judul,
                    "message": formatted_message,
                    "is_anonymous": bool(kirim_anonim),
                    "status": "OPEN",
                    "attachment_url": attachment_url,
                    "email": None if kirim_anonim else (actor_email or None),
                }
                supabase.table("complaints").insert(payload).execute()
                st.success("Keluhan / saran berhasil dikirim.")
                st.rerun()
            except Exception as e:
                st.error(f"Gagal mengirim keluhan/saran: {e}")

    # Muat data riwayat
    rows = []
    try:
        comp_res = (
            supabase.table("complaints")
            .select("*")
            .order("created_at", desc=True)
            .execute()
        )
        rows = comp_res.data or []
    except Exception as e:
        st.error(f"Gagal memuat data `complaints`: {e}")

    df_comp = pd.DataFrame(rows) if rows else pd.DataFrame()

    # Grafik & Ringkasan Status OPEN vs CLOSED
    st.divider()
    st.subheader("Grafik Status Keluhan / Saran (OPEN vs CLOSED)")

    if not df_comp.empty:
        status_norm = (
            df_comp["status"].fillna("OPEN").astype(str).str.strip().str.upper()
            if "status" in df_comp.columns
            else pd.Series(["OPEN"] * len(df_comp), index=df_comp.index)
        )
        status_norm = status_norm.replace({"CLOSED": "CLOSED", "CLOSE": "CLOSED", "OPEN": "OPEN"})
        total_tiket = len(df_comp)
        open_count = int((status_norm == "OPEN").sum())
        closed_count = int((status_norm == "CLOSED").sum())

        k1, k2, k3 = st.columns(3)
        k1.metric("Total Masuk", f"{total_tiket}")
        k2.metric("OPEN", f"{open_count}")
        k3.metric("CLOSED", f"{closed_count}")

        chart_status_df = pd.DataFrame({
            "Status": ["OPEN", "CLOSED"],
            "Jumlah": [open_count, closed_count],
        })

        bars = (
            alt.Chart(chart_status_df)
            .mark_bar(cornerRadiusTopLeft=6, cornerRadiusTopRight=6, size=72)
            .encode(
                x=alt.X("Status:N", sort=["OPEN", "CLOSED"], title="Status Tiket", axis=alt.Axis(labelAngle=0)),
                y=alt.Y("Jumlah:Q", title="Jumlah Tiket", axis=alt.Axis(tickMinStep=1, format="d")),
                color=alt.Color(
                    "Status:N",
                    scale=alt.Scale(domain=["OPEN", "CLOSED"], range=["#F59E0B", "#16A34A"]),
                    legend=None,
                ),
                tooltip=[
                    alt.Tooltip("Status:N", title="Status"),
                    alt.Tooltip("Jumlah:Q", title="Jumlah", format="d"),
                ],
            )
        )
        labels = (
            alt.Chart(chart_status_df)
            .mark_text(dy=-12, fontSize=14, fontWeight="bold")
            .encode(
                x=alt.X("Status:N", sort=["OPEN", "CLOSED"]),
                y=alt.Y("Jumlah:Q"),
                text=alt.Text("Jumlah:Q", format="d"),
            )
        )
        st.altair_chart((bars + labels).properties(height=280), use_container_width=True)
    else:
        st.info("Belum ada data untuk menampilkan grafik OPEN vs CLOSED.")

    # Panel Close Tiket (semua role kecuali anggota)
    if can_close_complaint and rows:
        open_rows = [
            r for r in rows
            if str(r.get("status") or "OPEN").strip().upper() != "CLOSED"
        ]
        st.divider()
        st.subheader("Tutup (CLOSE) Keluhan / Saran")
        if not open_rows:
            st.info("Semua keluhan/saran sudah berstatus **CLOSED**.")
        else:
            opsi_close = {
                f"#{r.get('id')} | {r.get('title') or '-'} | {(r.get('email') or ('Anonim' if r.get('is_anonymous') else '-'))}": r
                for r in open_rows
            }
            pilih_close = st.selectbox("Pilih Tiket OPEN", list(opsi_close.keys()), key="close_comp_select")
            target_comp = opsi_close[pilih_close]

            if st.button("🔒 Tandai CLOSED", type="primary"):
                try:
                    supabase.table("complaints").update({
                        "status": "CLOSED",
                    }).eq("id", target_comp["id"]).execute()
                    st.success(f"Tiket #{target_comp['id']} berhasil diubah menjadi **CLOSED**.")
                    st.rerun()
                except Exception as e:
                    st.error(f"Gagal menutup tiket: {e}")

    # Riwayat + Lampiran + CSV Khusus Admin
    st.divider()
    st.subheader("Riwayat Keluhan / Saran & Lampiran")
    if not df_comp.empty:
        if is_admin:
            csv_comp = df_comp.to_csv(index=False).encode("utf-8-sig")
            st.download_button(
                label="⬇️ Download Raw Data Keluhan / Saran (CSV)",
                data=csv_comp,
                file_name=f"keluhan_saran_raw_{date.today()}.csv",
                mime="text/csv",
            )

        for row in rows:
            c_info, c_att = st.columns([3.6, 1.3], vertical_alignment="center")
            with c_info:
                is_anon = bool(row.get("is_anonymous"))
                pengirim = "Anonim" if (is_anon and not is_admin) else (row.get("email") or "-")
                if is_anon and is_admin:
                    pengirim = f"Anonim ({row.get('email') or 'tanpa email'})"
                status_val = str(row.get("status") or "OPEN").upper()

                st.markdown(
                    f"""
                    <div class="trx-row-card">
                        <div style="font-weight:700; font-size:15px;">
                            #{row.get("id")} • {row.get("title") or "-"} • [{status_val}]
                        </div>
                        <div style="font-size:13px; margin-top:2px;">
                            <b>Pengirim:</b> {pengirim} | <b>Tanggal:</b> {str(row.get("created_at") or "-")[:19]}
                        </div>
                        <div style="font-size:13px; margin-top:4px;">
                            {row.get("message") or "-"}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            with c_att:
                att_url = row.get("attachment_url")
                if att_url:
                    if is_image_url(att_url):
                        st.image(att_url, caption="Lampiran", width=150)
                    else:
                        st.markdown(f"[📎 Lihat Lampiran]({att_url})")
                else:
                    st.caption("Tidak ada lampiran")
    else:
        st.info("Belum ada keluhan/saran tercatat.")

# =====================================================
# 3. ATUR ROLE & POSISI
# =====================================================
elif menu_pilihan == "3. Atur Role & Posisi":
    st.header("3. Atur Role & Posisi (Verifikasi PENDING)")

    is_privileged = current_role != "anggota"

    pending_rows = [
        m for m in members_data
        if str(m.get("status") or "").upper() == "PENDING" or bool(m.get("profile_verified")) is False
    ]

    st.subheader("Daftar Pengajuan / Belum Terverifikasi")
    if pending_rows:
        st.dataframe(pd.DataFrame(pending_rows), use_container_width=True)
    else:
        st.info("Tidak ada pengajuan berstatus `PENDING`.")

    st.divider()
    if not is_privileged:
        st.warning("Perubahan `users.role`, `union_position`, dan verifikasi `profile_verified` hanya dapat dilakukan oleh akun dengan `users.role` selain `anggota`.")
        st.stop()

    if not members_data:
        st.info("Belum ada data anggota.")
    else:
        opsi_m = {
            f"{m.get('name') or 'Tanpa Nama'} | {m.get('email') or '-'} | Posisi: {m.get('union_position') or 'Anggota'} | Status: {m.get('status') or '-'}": m
            for m in members_data
        }

        with st.form("form_atur_posisi_role"):
            dipilih = st.selectbox("Pilih Anggota", list(opsi_m.keys()))
            target_m = opsi_m[dipilih]

            curr_up = target_m.get("union_position") or "Anggota"
            up_idx = UNION_POSITIONS.index(curr_up) if curr_up in UNION_POSITIONS else 0
            new_up = st.selectbox("union_position", UNION_POSITIONS, index=up_idx)

            curr_u_role = "anggota"
            if target_m.get("email"):
                try:
                    u_chk = supabase.table("users").select("role").eq("email", target_m["email"]).limit(1).execute()
                    if u_chk.data and u_chk.data[0].get("role"):
                        curr_u_role = str(u_chk.data[0]["role"]).strip().lower()
                except Exception:
                    pass

            r_idx = USER_ROLES.index(curr_u_role) if curr_u_role in USER_ROLES else 0
            new_role = st.selectbox("Role Akses (`users.role`)", USER_ROLES, index=r_idx)

            new_status = st.selectbox(
                "Status (`members.status`)",
                ["ACTIVE", "PENDING", "INACTIVE"],
                index=0 if str(target_m.get("status") or "").upper() != "PENDING" else 1,
            )
            new_verified = st.checkbox(
                "Verified (`profile_verified = true`)",
                value=bool(target_m.get("profile_verified")),
            )

            simpan_btn = st.form_submit_button("Simpan Role & Posisi")

        if simpan_btn:
            try:
                q_m = supabase.table("members").update({
                    "union_position": new_up,
                    "status": new_status,
                    "profile_verified": new_verified,
                })
                if target_m.get("id") is not None:
                    q_m = q_m.eq("id", target_m["id"])
                elif target_m.get("nik"):
                    q_m = q_m.eq("nik", target_m["nik"])
                else:
                    q_m = q_m.eq("email", target_m["email"])
                q_m.execute()

                if target_m.get("email"):
                    supabase.table("users").upsert({
                        "email": target_m["email"],
                        "role": new_role,
                        "is_active": new_status != "INACTIVE",
                    }, on_conflict="email").execute()

                st.success(f"Data **{target_m.get('name')}** diperbarui: `union_position = {new_up}`, `role = {new_role}`, `Verified = {new_verified}`.")
                st.rerun()
            except Exception as e:
                st.error(f"Gagal memperbarui role/posisi: {e}")

# =====================================================
# 4. KEUANGAN (GRAFIK + DOWNLOAD CSV + LIST + RECEIPT KANAN + ACC)
# =====================================================
elif menu_pilihan == "4. Keuangan":
    st.header("4. Keuangan")

    role_norm = str(current_role or "").strip().lower()
    union_norm = str(current_union_pos or "").strip().lower()

    # Semua boleh melihat kecuali role anggota
    is_anggota = (role_norm == "anggota") and (
        union_norm not in ["ketua", "wakil ketua", "sekretaris", "bendahara"]
    )
    if is_anggota:
        st.error("Akses ditolak. Menu **Keuangan** tidak dapat diakses oleh role **Anggota**.")
        st.stop()

    # Upload hanya untuk admin, bendahara, dan sekretaris
    can_upload_finance = (role_norm in ["admin", "bendahara", "sekretaris"]) or (
        union_norm in ["bendahara", "sekretaris"]
    )

    # ACC laporan tetap untuk admin dan ketua
    can_approve_finance = (role_norm == "admin") or (union_norm == "ketua")

    actor_email = st.session_state.get("user_email") or "-"

    trx_rows = []
    try:
        t_res = (
            supabase.table("finance_transactions")
            .select("*")
            .order("transaction_date", desc=True)
            .execute()
        )
        trx_rows = t_res.data or []
    except Exception as e:
        st.error(f"Gagal memuat `finance_transactions`: {e}")

    df_trx = pd.DataFrame(trx_rows) if trx_rows else pd.DataFrame()

    total_masuk = 0.0
    total_keluar = 0.0
    total_pending = 0
    type_col = "transaction_type" if (not df_trx.empty and "transaction_type" in df_trx.columns) else "type"

    if not df_trx.empty and type_col in df_trx.columns and "amount" in df_trx.columns:
        df_trx["amount_num"] = pd.to_numeric(df_trx["amount"], errors="coerce").fillna(0.0)
        df_trx["jenis_norm"] = (
            df_trx[type_col]
            .astype(str)
            .str.strip()
            .str.lower()
            .map(lambda x: "Pemasukan" if x in ["pemasukan", "income", "masuk"] else "Pengeluaran")
        )
        if "status" in df_trx.columns:
            status_series = df_trx["status"].fillna("Pending").astype(str).str.strip().str.lower()
            approved_mask = status_series.isin(["approved", "disetujui", "acc", "di-acc"])
            total_pending = int((status_series == "pending").sum())
        else:
            approved_mask = pd.Series([True] * len(df_trx), index=df_trx.index)

        total_masuk = float(
            df_trx[approved_mask & (df_trx["jenis_norm"] == "Pemasukan")]["amount_num"].sum()
        )
        total_keluar = float(
            df_trx[approved_mask & (df_trx["jenis_norm"] == "Pengeluaran")]["amount_num"].sum()
        )

    saldo = total_masuk - total_keluar

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Total Pemasukan (ACC)", f"Rp {total_masuk:,.0f}")
    m2.metric("Total Pengeluaran (ACC)", f"Rp {total_keluar:,.0f}")
    m3.metric("Saldo Kas (ACC)", f"Rp {saldo:,.0f}")
    m4.metric("Menunggu ACC", f"{total_pending} laporan")

    st.divider()
    st.subheader("Rincian Grafik Keuangan")
    if not df_trx.empty and "amount_num" in df_trx.columns:
        c_chart1, c_chart2 = st.columns(2)
        with c_chart1:
            summary_df = pd.DataFrame({
                "Jenis": ["Pemasukan", "Pengeluaran"],
                "Nominal": [total_masuk, total_keluar],
            })
            ch_jenis = (
                alt.Chart(summary_df)
                .mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4)
                .encode(
                    x=alt.X("Jenis:N", title="Jenis Transaksi"),
                    y=alt.Y("Nominal:Q", title="Nominal (Rp)"),
                    color=alt.Color(
                        "Jenis:N",
                        scale=alt.Scale(domain=["Pemasukan", "Pengeluaran"], range=["#16A34A", "#2563EB"]),
                    ),
                    tooltip=["Jenis", alt.Tooltip("Nominal:Q", format=",.0f")],
                )
                .properties(height=270, title="Perbandingan Pemasukan vs Pengeluaran (ACC)")
            )
            st.altair_chart(ch_jenis, use_container_width=True)

        with c_chart2:
            if "category" in df_trx.columns:
                cat_df = (
                    df_trx.groupby("category", as_index=False)["amount_num"]
                    .sum()
                    .sort_values("amount_num", ascending=False)
                )
                ch_cat = (
                    alt.Chart(cat_df)
                    .mark_bar(color="#3B82F6", cornerRadiusTopLeft=4, cornerRadiusTopRight=4)
                    .encode(
                        x=alt.X("category:N", sort="-y", title="Kategori"),
                        y=alt.Y("amount_num:Q", title="Total Nominal (Rp)"),
                        tooltip=["category", alt.Tooltip("amount_num:Q", format=",.0f")],
                    )
                    .properties(height=270, title="Nominal per Kategori")
                )
                st.altair_chart(ch_cat, use_container_width=True)
    else:
        st.info("Belum ada data untuk menampilkan grafik keuangan.")

    st.divider()
    st.subheader("Unduh Raw Data Keuangan (CSV)")
    if not df_trx.empty:
        export_df = df_trx.drop(columns=["amount_num", "jenis_norm"], errors="ignore")
        csv_bytes = export_df.to_csv(index=False).encode("utf-8-sig")
        st.download_button(
            label="⬇️ Download Raw Data Keuangan (CSV)",
            data=csv_bytes,
            file_name=f"keuangan_raw_{date.today()}.csv",
            mime="text/csv",
        )
    else:
        st.info("Belum ada raw data transaksi untuk diunduh.")

    # Form Input: hanya Admin, Bendahara, Sekretaris
    if can_upload_finance:
        st.divider()
        st.subheader("Form Input Transaksi Keuangan")

        with st.form("form_keuangan"):
            jenis_trx = st.selectbox("Jenis Transaksi", ["Pengeluaran", "Pemasukan"])
            tgl_trx = st.date_input("Tanggal Transaksi", value=date.today())
            nominal_trx = st.number_input("Nominal (Rp)", min_value=0.0, step=1000.0)
            kategori_trx = st.text_input("Kategori").strip()
            ket_trx = st.text_area("Keterangan").strip()
            bukti_trx = st.file_uploader("Bukti Struk / Nota (`receipts-image`)", type=["jpg", "jpeg", "png", "pdf"])
            simpan_trx = st.form_submit_button("Simpan Transaksi (Pending)")

        if simpan_trx:
            if nominal_trx <= 0 or not kategori_trx:
                st.error("Nominal harus lebih dari 0 dan kategori wajib diisi.")
            else:
                try:
                    receipt_url = None
                    if bukti_trx is not None:
                        receipt_url = upload_file("receipts-image", st.session_state.user_id, bukti_trx)

                    payload = {
                        "transaction_type": jenis_trx,
                        "transaction_date": str(tgl_trx),
                        "amount": float(nominal_trx),
                        "category": kategori_trx,
                        "description": ket_trx,
                        "receipt_url": receipt_url,
                        "status": "Pending",
                        "created_by_email": st.session_state.get("user_email"),
                    }
                    supabase.table("finance_transactions").insert(payload).execute()
                    st.success(f"Transaksi tersimpan (**Pending**) oleh **{actor_email}**.")
                    st.rerun()
                except Exception as e:
                    st.error(f"Gagal menyimpan transaksi: {e}")
    else:
        st.divider()
        st.caption("Mode lihat saja: upload transaksi hanya untuk Admin, Bendahara, dan Sekretaris.")

    # Panel ACC: Admin & Ketua
    if can_approve_finance and trx_rows:
        pending_rows = [
            r for r in trx_rows
            if str(r.get("status") or "Pending").strip().lower() == "pending"
        ]
        st.divider()
        st.subheader("ACC Laporan Keuangan (Admin & Ketua)")
        if not pending_rows:
            st.info("Tidak ada laporan berstatus **Pending**.")
        else:
            opsi_acc = {
                f"#{r.get('id')} | {r.get('transaction_date')} | {r.get('transaction_type') or r.get('type') or '-'} | {r.get('category')} | Rp {float(pd.to_numeric(r.get('amount'), errors='coerce') or 0.0):,.0f}": r
                for r in pending_rows
            }
            pilih_acc = st.selectbox("Pilih Laporan Pending", list(opsi_acc.keys()), key="acc_trx_select")
            target_trx = opsi_acc[pilih_acc]

            col_acc1, col_acc2 = st.columns(2)
            with col_acc1:
                if st.button("✅ ACC / Setujui Laporan", type="primary"):
                    try:
                        supabase.table("finance_transactions").update({
                            "status": "Approved",
                            "approved_by_email": st.session_state.get("user_email"),
                        }).eq("id", target_trx["id"]).execute()
                        st.success(f"Laporan #{target_trx['id']} di-ACC (**Approved**) oleh **{actor_email}**.")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Gagal ACC laporan: {e}")
            with col_acc2:
                if st.button("❌ Tolak Laporan"):
                    try:
                        supabase.table("finance_transactions").update({
                            "status": "Rejected",
                            "approved_by_email": st.session_state.get("user_email"),
                        }).eq("id", target_trx["id"]).execute()
                        st.warning(f"Laporan #{target_trx['id']} ditolak (**Rejected**) oleh **{actor_email}**.")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Gagal menolak laporan: {e}")

    st.divider()
    st.subheader("Daftar Transaksi Keuangan & Foto Receipt")
    if trx_rows:
        for row in trx_rows:
            r_col_info, r_col_receipt = st.columns([3.5, 1.3], vertical_alignment="center")
            with r_col_info:
                nominal_val = float(pd.to_numeric(row.get("amount"), errors="coerce") or 0.0)
                jenis_val = row.get("transaction_type") or row.get("type") or "-"
                status_val = str(row.get("status") or "Pending")
                status_low = status_val.strip().lower()
                created_label = row.get("created_by_email") or actor_email
                approved_label = (
                    row.get("approved_by_email")
                    or (actor_email if status_low in ["approved", "rejected"] else "-")
                )
                st.markdown(
                    f"""
                    <div class="trx-row-card">
                        <div style="font-weight:700; font-size:15px;">
                            {jenis_val} • Rp {nominal_val:,.0f} • <span style="opacity:0.9;">[{status_val}]</span>
                        </div>
                        <div style="font-size:13px; margin-top:2px;">
                            <b>Tanggal:</b> {row.get("transaction_date") or "-"} | <b>Kategori:</b> {row.get("category") or "-"}
                        </div>
                        <div style="font-size:12px; opacity:0.85; margin-top:4px;">
                            {row.get("description") or "-"} | <b>Input:</b> {created_label} | <b>ACC:</b> {approved_label}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            with r_col_receipt:
                r_url = row.get("receipt_url")
                if r_url:
                    if is_image_url(r_url):
                        st.image(r_url, caption="Receipt", width=150)
                    else:
                        st.markdown(f"[📄 Lihat Receipt]({r_url})")
                else:
                    st.caption("Tidak ada foto receipt")
    else:
        st.info("Belum ada transaksi keuangan.")

# =====================================================
# 5. DATA ANGGOTA & UBAH INFO
# =====================================================
elif menu_pilihan == "5. Data Anggota & Ubah Info":
    st.header("5. Data Anggota & Ubah Info")

    # Cek hak akses edit: Admin, Ketua, Wakil Ketua, Sekretaris
    can_edit_members = (
        str(current_role).strip().lower() in ["admin", "sekretaris"]
        or str(current_union_pos).strip().lower() in ["ketua", "wakil ketua", "sekretaris"]
    )

    if not members_data:
        st.info("Belum ada data di tabel `members`.")
    else:
        st.dataframe(df_members, use_container_width=True)

        st.divider()
        st.subheader("Ubah Informasi Anggota")

        if not can_edit_members:
            st.warning(
                "Akses edit dibatasi. Hanya **Admin, Ketua, Wakil Ketua, dan Sekretaris** "
                "yang dapat mengubah informasi anggota."
            )
        else:
            opsi_edit = {
                f"{m.get('name') or 'Tanpa Nama'} ({m.get('nik') or '-'})": m
                for m in members_data
            }
            pilih_label = st.selectbox("Pilih Anggota", list(opsi_edit.keys()), key="edit_m_select")
            target = opsi_edit[pilih_label]
            depts = get_departments()
            if target.get("department") and target["department"] not in depts:
                depts.append(target["department"])

            with st.form("form_edit_anggota"):
                e_nama = st.text_input("Nama Lengkap", value=target.get("name") or "").strip()
                e_nik = st.text_input("NIK", value=target.get("nik") or "").strip()
                e_gender = st.selectbox(
                    "Jenis Kelamin",
                    ["Laki-laki", "Perempuan"],
                    index=0 if (target.get("gender") or "Laki-laki") == "Laki-laki" else 1,
                )
                e_dept = st.selectbox(
                    "Departemen",
                    depts,
                    index=depts.index(target["department"]) if target.get("department") in depts else 0,
                )
                e_phone = st.text_input("Nomor HP", value=target.get("phone") or "").strip()
                e_alamat = st.text_area("Alamat Rumah", value=target.get("alamat_rumah") or "").strip()
                e_foto = st.file_uploader("Update Foto Profil (`member-photos`)", type=["jpg", "jpeg", "png"])
                simpan_edit = st.form_submit_button("Simpan Perubahan Anggota")

            if simpan_edit:
                if not e_nama or not e_nik:
                    st.error("Nama Lengkap dan NIK wajib diisi.")
                else:
                    try:
                        photo_url = target.get("photo_url")
                        if e_foto is not None:
                            folder_key = str(target.get("auth_user_id") or st.session_state.user_id)
                            photo_url = upload_file("member-photos", folder_key, e_foto)

                        q = supabase.table("members").update({
                            "name": e_nama,
                            "nik": e_nik,
                            "gender": e_gender,
                            "department": e_dept,
                            "phone": e_phone,
                            "alamat_rumah": e_alamat,
                            "photo_url": photo_url,
                            "profile_completed": True,
                        })
                        if target.get("id") is not None:
                            q = q.eq("id", target["id"])
                        else:
                            q = q.eq("nik", target["nik"])
                        q.execute()
                        st.success("Data anggota berhasil diperbarui.")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Gagal memperbarui data anggota: {e}")

# =====================================================
# 6. UBAH PROFIL SENDIRI + GANTI PASSWORD
# =====================================================
elif menu_pilihan == "6. Ubah Profil Sendiri":
    st.header("6. Ubah Profil Sendiri")

    prof = current_member or {}
    if prof.get("photo_url"):
        st.image(prof["photo_url"], caption="Foto Profil Saat Ini", width=160)

    depts = get_departments()
    if prof.get("department") and prof["department"] not in depts:
        depts.append(prof["department"])

    with st.form("form_profil_sendiri"):
        p_nama = st.text_input("Nama Lengkap", value=prof.get("name") or "").strip()
        p_nik = st.text_input("NIK", value=prof.get("nik") or "").strip()
        p_gender = st.selectbox(
            "Jenis Kelamin",
            ["Laki-laki", "Perempuan"],
            index=0 if (prof.get("gender") or "Laki-laki") == "Laki-laki" else 1,
        )
        p_dept = st.selectbox(
            "Departemen",
            depts,
            index=depts.index(prof["department"]) if prof.get("department") in depts else 0,
        )
        p_phone = st.text_input("Nomor HP", value=prof.get("phone") or "").strip()
        p_alamat = st.text_area("Alamat Rumah", value=prof.get("alamat_rumah") or "").strip()
        p_foto = st.file_uploader("Ganti Foto Profil (`member-photos`)", type=["jpg", "jpeg", "png"])
        simpan_prof = st.form_submit_button("Simpan Profil Saya")

    if simpan_prof:
        if not p_nama or not p_nik:
            st.error("Nama Lengkap dan NIK wajib diisi.")
        else:
            try:
                photo_url = prof.get("photo_url")
                if p_foto is not None:
                    photo_url = upload_file("member-photos", st.session_state.user_id, p_foto)

                payload = {
                    "auth_user_id": st.session_state.user_id,
                    "email": st.session_state.user_email,
                    "name": p_nama,
                    "nik": p_nik,
                    "gender": p_gender,
                    "department": p_dept,
                    "phone": p_phone,
                    "alamat_rumah": p_alamat,
                    "photo_url": photo_url,
                    "profile_completed": True,
                }
                if not prof:
                    payload["union_position"] = "Anggota"
                    payload["status"] = "PENDING"
                    payload["profile_verified"] = False
                    payload["registration_date"] = str(date.today())

                supabase.table("members").upsert(payload, on_conflict="nik").execute()
                st.success("Profil Anda berhasil diperbarui.")
                st.rerun()
            except Exception as e:
                st.error(f"Gagal memperbarui profil: {e}")

    st.divider()
    st.subheader("Ganti Password")
    with st.form("form_ganti_password"):
        pw_lama = st.text_input("Password Lama", type="password", key="pw_lama_input")
        pw_baru = st.text_input("Password Baru", type="password", key="pw_baru_input")
        pw_konf = st.text_input("Konfirmasi Password Baru", type="password", key="pw_konf_input")
        btn_pw = st.form_submit_button("Perbarui Password")

    if btn_pw:
        if not pw_lama:
            st.error("Password lama wajib diisi.")
        elif len(pw_baru) < 8:
            st.error("Password baru minimal 8 karakter.")
        elif pw_baru != pw_konf:
            st.error("Konfirmasi password baru tidak sama.")
        elif pw_baru == pw_lama:
            st.error("Password baru harus berbeda dari password lama.")
        else:
            try:
                # 1. Verifikasi password lama dengan login ulang ringan
                verify_res = supabase.auth.sign_in_with_password({
                    "email": st.session_state.user_email,
                    "password": pw_lama,
                })
                if not verify_res or not verify_res.session:
                    st.error("Password lama tidak valid.")
                else:
                    # 2. Pastikan sesi aktif memakai token hasil verifikasi lalu update password
                    supabase.auth.set_session(
                        verify_res.session.access_token,
                        verify_res.session.refresh_token,
                    )
                    upd_res = supabase.auth.update_user({"password": pw_baru})
                    active_session = getattr(upd_res, "session", None) or verify_res.session
                    if active_session:
                        st.session_state.access_token = active_session.access_token
                        st.session_state.refresh_token = active_session.refresh_token
                        cookies.set(
                            "spd_refresh_token",
                            active_session.refresh_token,
                            max_age=60 * 60 * 24 * 7,
                        )
                    st.success("Password berhasil diperbarui.")
            except Exception as e:
                st.error(f"Gagal memperbarui password (cek kembali password lama): {e}")


# =====================================================
# 7. UPDATE KEGIATAN (SLIDER + TERLAKSANA + MENDATANG + RSVP)
# =====================================================
elif menu_pilihan == "7. Update Kegiatan":
    st.header("7. Update Kegiatan")

    activities_rows = []
    try:
        act_res = supabase.table("activities").select("*").order("activity_date", desc=True).execute()
        activities_rows = act_res.data or []
    except Exception:
        try:
            act_res = supabase.table("activities").select("*").order("created_at", desc=True).execute()
            activities_rows = act_res.data or []
        except Exception as e:
            st.error(f"Gagal memuat data `activities`: {e}")

    # 1. Foto kegiatan yang otomatis berganti
    st.subheader("Galeri Foto Kegiatan (Otomatis Berganti)")
    render_auto_carousel(fetch_activity_slides())

    st.divider()

    # Pisahkan kegiatan terlaksana dan mendatang berdasarkan status / tanggal
    today_str = str(date.today())
    terlaksana_list = []
    mendatang_list = []

    for a in activities_rows:
        ev_date = str(a.get("activity_date") or a.get("event_date") or "")
        st_val = str(a.get("status") or "").strip().lower()
        if st_val in ["terlaksana", "selesai", "completed", "done"] or (
            st_val != "mendatang" and ev_date and ev_date < today_str
        ):
            terlaksana_list.append(a)
        else:
            mendatang_list.append(a)

    col_done, col_up = st.columns(2)

    with col_done:
        st.subheader(f"Kegiatan Terlaksana ({len(terlaksana_list)})")
        if terlaksana_list:
            for item in terlaksana_list:
                with st.container(border=True):
                    st.markdown(f"**{item.get('title') or item.get('name') or 'Kegiatan'}**")
                    st.caption(
                        f"Tanggal: {item.get('activity_date') or item.get('event_date') or '-'} | "
                        f"Kategori: {item.get('category') or 'Umum'} | "
                        f"Lokasi: {item.get('location') or '-'}"
                    )
                    if item.get("description"):
                        st.write(item["description"])
                    if item.get("cover_image_url"):
                        st.image(item["cover_image_url"], width=220)
        else:
            st.info("Belum ada kegiatan terlaksana tercatat.")

    with col_up:
        st.subheader(f"Kegiatan Mendatang ({len(mendatang_list)})")
        if mendatang_list:
            for item in mendatang_list:
                with st.container(border=True):
                    st.markdown(f"**{item.get('title') or item.get('name') or 'Agenda Baru'}**")
                    st.caption(
                        f"Tanggal: {item.get('activity_date') or item.get('event_date') or '-'} | "
                        f"Kategori: {item.get('category') or 'Gathering / Meeting'} | "
                        f"Lokasi: {item.get('location') or '-'}"
                    )
                    if item.get("description"):
                        st.write(item["description"])
                    if item.get("cover_image_url"):
                        st.image(item["cover_image_url"], width=220)
        else:
            st.info("Belum ada kegiatan mendatang.")

    st.divider()

    # 2. List input keikutsertaan (RSVP) untuk gathering / meeting / acara mendatang
    st.subheader("Keikutsertaan Gathering / Meeting / Acara Mendatang")
    if mendatang_list:
        opsi_kegiatan = {
            f"{a.get('title') or a.get('name') or 'Kegiatan'} ({a.get('activity_date') or a.get('event_date') or '-'})": a
            for a in mendatang_list
        }
        pilih_keg_label = st.selectbox(
            "Pilih Acara / Gathering / Meeting",
            list(opsi_kegiatan.keys()),
            key="rsvp_keg_select",
        )
        keg_terpilih = opsi_kegiatan[pilih_keg_label]
        keg_id = keg_terpilih.get("id")

        default_nama = (current_member.get("name") if current_member else None) or st.session_state.user_email
        default_dept = (current_member.get("department") if current_member else None) or ""

        with st.form("form_rsvp_kegiatan"):
            r_nama = st.text_input("Nama Peserta", value=default_nama).strip()
            r_dept = st.text_input("Departemen", value=default_dept).strip()
            r_status = st.selectbox("Konfirmasi Keikutsertaan", ["Ikut", "Mungkin", "Tidak Ikut"])
            r_catatan = st.text_input("Catatan (opsional, misal: hadir online / alokasi konsumsi)").strip()
            btn_rsvp = st.form_submit_button("Simpan Keikutsertaan")

        if btn_rsvp:
            if not r_nama:
                st.error("Nama peserta wajib diisi.")
            else:
                try:
                    supabase.table("activity_rsvps").upsert(
                        {
                            "activity_id": keg_id,
                            "auth_user_id": st.session_state.user_id,
                            "member_email": st.session_state.user_email,
                            "member_name": r_nama,
                            "department": r_dept,
                            "attendance_status": r_status,
                            "notes": r_catatan,
                        },
                        on_conflict="activity_id,member_email",
                    ).execute()
                    st.success("Keikutsertaan Anda berhasil dicatat.")
                    st.rerun()
                except Exception as e:
                    st.error(f"Gagal menyimpan keikutsertaan: {e}")

        st.markdown("**Daftar Peserta Terdaftar pada Acara Ini:**")
        try:
            rsvp_res = (
                supabase.table("activity_rsvps")
                .select("member_name, department, attendance_status, notes, created_at")
                .eq("activity_id", keg_id)
                .order("created_at", desc=False)
                .execute()
            )
            if rsvp_res.data:
                st.dataframe(pd.DataFrame(rsvp_res.data), use_container_width=True)
            else:
                st.caption("Belum ada peserta yang mengisi daftar keikutsertaan.")
        except Exception as e:
            st.error(f"Gagal memuat daftar peserta: {e}")
    else:
        st.info("Belum ada kegiatan mendatang yang dibuka untuk pendaftaran keikutsertaan.")

    # 3. Form tambah kegiatan (khusus pengurus / admin)
    if is_pengurus:
        st.divider()
        st.subheader("Tambah Kegiatan / Agenda Baru (Pengurus)")
        with st.form("form_tambah_kegiatan"):
            k_judul = st.text_input("Judul Kegiatan / Gathering / Meeting").strip()
            k_kat = st.selectbox(
                "Jenis Acara",
                ["Gathering", "Meeting", "Rapat Pengurus", "Sosial / Olahraga", "Lainnya"],
            )
            k_tgl = st.date_input("Tanggal Kegiatan", value=date.today())
            k_lokasi = st.text_input("Lokasi / Link Meeting").strip()
            k_status = st.selectbox("Status Kegiatan", ["Mendatang", "Terlaksana"])
            k_desk = st.text_area("Deskripsi Kegiatan").strip()
            k_foto = st.file_uploader("Upload Foto Kegiatan (`activity-images`)", type=["jpg", "jpeg", "png"])
            btn_simpan_keg = st.form_submit_button("Simpan Kegiatan")

        if btn_simpan_keg:
            if not k_judul:
                st.error("Judul kegiatan wajib diisi.")
            else:
                try:
                    img_url = None
                    if k_foto is not None:
                        img_url = upload_file("activity-images", "events", k_foto)

                    supabase.table("activities").insert({
                        "title": k_judul,
                        "category": k_kat,
                        "activity_date": str(k_tgl),
                        "event_date": str(k_tgl),
                        "location": k_lokasi or "-",
                        "status": k_status,
                        "description": k_desk,
                        "cover_image_url": img_url,
                        "created_by_email": st.session_state.user_email,
                    }).execute()
                    st.success("Kegiatan berhasil ditambahkan.")
                    st.rerun()
                except Exception as e:
                    st.error(f"Gagal menambahkan kegiatan: {e}")
